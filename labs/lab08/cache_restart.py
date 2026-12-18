"""Observe process-local service cache across two fresh interpreters, without modifying the service."""
import json
import os
import subprocess
import sys

def measure():
    from coursekit import service
    count = len(service._CACHE)
    answers = [service.ask_payload("模拟服务的用户每周CPU推理配额是多少分钟？", "public") for _ in range(2)]
    assert all(not item["refused"] and item["citation_exists"] for item in answers)
    print(json.dumps(dict(pid=os.getpid(),initial=count,hits=[r['cache_hit'] for r in answers],
                          end=len(service._CACHE),version=answers[0]['index_version'],
                          calls=[r['_evidence'] for r in answers])))

def main():
    from coursekit.common import OUT
    rows=[]
    for i in (1,2):
        row=json.loads(subprocess.check_output([sys.executable,__file__,'worker'],encoding='utf-8'))
        rows.append(row)
        print(f"Process {i} (PID {row['pid']}): initial={row['initial']}, hits={row['hits']}, final={row['end']}")
    print("Same index:",rows[0]['version']==rows[1]['version'])
    (OUT/'lab08'/'cache_restart.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
    assert rows[0]['version']==rows[1]['version']
    assert all(row['initial']==0 and row['hits']==[False,True] and row['end']==1 for row in rows)

if __name__=='__main__':
    if sys.argv[1:]==['worker']:
        measure()
    else:
        main()
