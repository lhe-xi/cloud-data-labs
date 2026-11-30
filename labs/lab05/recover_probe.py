from coursekit.intelligence import build_index,validate_index
from coursekit.common import OUT,read_json,write_json
folder=OUT/'lab05/stale-index-probe';old=read_json(OUT/'lab05/fault_before.json')
new=build_index(folder/'documents.jsonl',folder/'knowledge.json');validate_index(folder/'documents.jsonl',folder/'knowledge.json')
r={'old_version':old['index_version'],'new_version':new['index_version'],'version_changed':old['index_version']!=new['index_version'],'validation_passed':True,'source_sha256':new['source_sha256']}
write_json(OUT/'lab05/fault_recovery.json',r);print(r)
