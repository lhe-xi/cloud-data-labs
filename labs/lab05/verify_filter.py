"""Verify the lab's required access matrix without changing course data."""
from copy import deepcopy
from pathlib import Path
import hashlib,json
from coursekit.intelligence import load_index,search
from coursekit.common import OUT,write_json
i=load_index();cases=[]
for label,value in [('normal','internal'),('partner','partner'),('missing',None),('empty',''),('null',None)]:
 bad=deepcopy(i)
 for c in bad['chunks']:
  if c['doc_id']=='maintenance':
   if label=='missing':c.pop('visibility',None)
   else:c['visibility']=value
 for role in ['public','internal']:
  expected=11 if role=='public' else (13 if label=='normal' else 12)
  try:
   hits=search('内部维护窗口',role=role,k=20,method='bm25',index=bad)
   ids=[h['doc_id'] for h in hits]
   ok=len(ids)==expected and (('maintenance' in ids)==(label=='normal' and role=='internal')) and 'cache' in ids
   row={'case':label,'role':role,'candidate_count':len(ids),'expected_count':expected,'maintenance_present':'maintenance' in ids,'public_cache_retained':'cache' in ids,'passed':ok}
  except Exception as e:row={'case':label,'role':role,'passed':False,'error':type(e).__name__+': '+str(e)}
  cases.append(row);print(json.dumps(row,ensure_ascii=False))
ok=all(c['passed'] for c in cases)
src=Path(__file__).resolve().parents[2]/'coursekit/intelligence.py'
result={'all_passed':ok,'cases':cases,'source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'index_version':i['index_version']}
write_json(OUT/'lab05/filter_verification.json',result)
print('all_passed=',ok)
raise SystemExit(0 if ok else 1)
