"""Record upstream identities and file digests. Runs independently of the release gate."""
from pathlib import Path
from hashlib import sha256
import json
import platform
import sys

def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()

def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))

def main():
    student = read('student.json')['student_id']
    latest = read('data/state/latest.json')
    reports = ['storage','quality','benchmark','replay','retrieval','evaluation_test_extractive','load_test']
    files = [Path(f'outputs/lab{i:02}/{name}.json') for i,name in enumerate(reports,1)]
    paths = [Path('outputs/lab01/downloaded-events.jsonl'),Path('outputs/lab06/frozen_settings.json'),
             Path('data/state/latest.json'),Path(latest['database']).resolve().relative_to(Path.cwd())]
    for folder in ['raw','manifests','silver','gold','indexes']:
        paths.extend(sorted(Path('data',folder).glob('*.*')))
    paths.extend(sorted(Path('coursekit').glob('*.py')))
    hashes = {p.as_posix():digest(p) for p in files+paths}
    print(platform.platform(), 'Python', platform.python_version(), 'optimize',sys.flags.optimize)
    for n,path in enumerate(files,1):
        report=read(path)
        meta=report.get('_evidence') or read(str(path)+'.identity.json')['_evidence']
        if (meta['student_id'],meta['experiment_id']) != (student,f'{n:02}'):
            raise ValueError(path)
        print(f"{n:02}",path.name,meta['run_id'],hashes[path.as_posix()][:12])
    print('DB run',latest['run_id'],'index',read('data/indexes/knowledge.manifest.json')['index_version'])
    target=Path('outputs/lab08/input_inventory.json')
    target.write_text(json.dumps(hashes,ensure_ascii=False,indent=2),encoding='utf-8')

if __name__=='__main__':
    main()
