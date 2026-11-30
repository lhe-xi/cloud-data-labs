from pathlib import Path
import json
from coursekit.intelligence import SOURCE,build_index,validate_index
from coursekit.common import OUT,write_json
folder=OUT/'lab05/stale-index-probe';folder.mkdir(parents=True,exist_ok=True)
source=folder/'documents.jsonl';target=folder/'knowledge.json'
source.write_bytes(SOURCE.read_bytes());old=build_index(source,target)
write_json(OUT/'lab05/fault_before.json',{'index_version':old['index_version'],'source_sha256':old['source_sha256']})
source.write_bytes(source.read_bytes()+b'\n')
print('temporary_source=',source,'old_version=',old['index_version'],flush=True)
validate_index(source,target)
