"""Run the submitted gate against one disposable, byte-modified Parquet copy, then restore it."""
from pathlib import Path
import shutil,tempfile
from coursekit import governance as gate
from coursekit.common import sha256,DATA
with tempfile.TemporaryDirectory(prefix='lab08-silver-') as temp:
    root=Path(temp)
    for name in ('manifests/silver.json','state/latest.json','silver/events.parquet'):
        (root/name).parent.mkdir(exist_ok=True)
        shutil.copyfile(DATA/name,root/name)
    file=root/'silver/events.parquet'
    gate.DATA=root
    try:
        before=sha256(file)
        print('Original:',before)
        with file.open('ab') as f:
            f.write(b'\n')
        print('Changed:',sha256(file))
        try:
            gate.silver_lineage()
        except ValueError as exc:
            print('EXPECTED_FAILURE:',exc)
        else:
            raise RuntimeError('Unexpected acceptance of changed bytes')
        shutil.copyfile(DATA/'silver/events.parquet',file)
        print('RECOVERED:',gate.silver_lineage())
        assert sha256(DATA/'silver/events.parquet')==before
    finally:
        gate.DATA=DATA
