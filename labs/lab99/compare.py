"""Compare identical HTTP streams with the acceptance policy off/on."""
import argparse
from contextlib import closing
from hashlib import sha256
from http.client import HTTPConnection
import json
from pathlib import Path
import platform
import sqlite3
from tempfile import TemporaryDirectory

from generate import generate
from service import serve


def check(test, label):
    if not test:
        raise ValueError(label)


def oracle(rows):
    # Independent batch computation. Never calls the online policy.
    db = sqlite3.connect(":memory:")
    try:
        db.execute("CREATE TABLE log(service TEXT, tokens INTEGER)")
        db.executemany("INSERT INTO log VALUES (?, ?)",
                       ((r["service"], r["input_tokens"]) for r in rows))
        return {s: [n, t] for s, n, t in db.execute(
            "SELECT service, COUNT(*), SUM(tokens) FROM log GROUP BY service")}
    finally:
        db.close()


def request(port, rows=None):
    with closing(HTTPConnection("127.0.0.1", port, timeout=10)) as conn:
        if rows is None:
            conn.request("GET", "/usage")
        else:
            conn.request("POST", "/events", json.dumps(rows),
                         {"Content-Type": "application/json"})
        resp = conn.getresponse()
        check(resp.status == 200, f"HTTP {resp.status}")
        return json.load(resp)


def measure(rows, dedup, batch):
    with serve(dedup) as port:
        counts = [request(port, rows[i:i+batch])["kept"]
                  for i in range(0, len(rows), batch)]
        result = request(port)
    check(sum(counts) == sum(v[0] for v in result["services"].values()), "ack")
    return dict(result, accepted_per_batch=counts)


def total(data):
    return [sum(group) for group in zip(*data.values())]


def compare(folder):
    paths = [folder / name for name in ("normal.jsonl", "replay.jsonl")]
    normal, replay = [[json.loads(line) for line in path.read_bytes().splitlines()]
                      for path in paths]
    original = {row["event_id"]: row for row in normal}
    tail = replay[len(normal):]
    check(len(original) == len(normal) == 20000, "normal IDs")
    check(normal == replay[:len(normal)], "different prefix")
    check(len(tail) == len({r["event_id"] for r in tail}) == 100, "tail size")
    check(all(original.get(r["event_id"]) == r for r in tail), "changed payload")
    reference, extra = oracle(normal), oracle(tail)
    report = {"environment": [platform.platform(), platform.python_version(),
                              sqlite3.sqlite_version],
              "sha256": {p.name: sha256(p.read_bytes()).hexdigest() for p in paths},
              "normal_sql": reference, "tail_sql": extra, "batch": 500, "runs": {}}
    print("HTTP POST /events + GET /usage | batch=500 | rows / input_tokens")
    for name, rows in [("normal", normal), ("replay", replay)]:
        for enabled in [False, True]:
            label = name + ("-on" if enabled else "-off")
            result = measure(rows, enabled, report["batch"])
            check(result["services"] == (reference if enabled else oracle(rows)), label)
            check(result["keys"] == (len(normal) if enabled else 0), "keys")
            report["runs"][label] = result
            print(label, *total(result["services"]), "keys", result["keys"])
    raw = report["runs"]["replay-off"]["services"]
    fixed = report["runs"]["replay-on"]["services"]
    for service in sorted(reference):
        delta = [x-y for x, y in zip(raw[service], fixed[service])]
        check(delta == extra.get(service, [0, 0]), "retry delta")
        print(service, "extra", *delta)
    print("SQL per service OK | extra", *total(extra))
    a, b = normal[:2]
    test = measure([a, a, b, a], True, 2)
    check(test["accepted_per_batch"] == [1, 1] and
          test["services"] == oracle([a, b]), "within/across batches")
    check(measure([], True, 2)["services"] == {}, "empty")
    report["boundary"] = test
    print("empty OK | [A,A],[B,A] kept 1+1 | last replay batch kept",
          report["runs"]["replay-on"]["accepted_per_batch"][-1])
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--inputs", type=Path, help="Existing default sample logs")
    parser.add_argument("--out", type=Path, default=Path("comparison.json"))
    args = parser.parse_args()
    with TemporaryDirectory() as temp:
        folder = args.inputs or Path(temp)
        if not args.inputs:
            generate(folder, 20000, 100, 99)
        report = compare(folder)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("x", encoding="utf-8") as target:
        json.dump(report, target, indent=2, sort_keys=True)
