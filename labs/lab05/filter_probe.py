from copy import deepcopy
import json
from coursekit.intelligence import load_index,search
from coursekit.common import OUT,write_json
i=load_index();res={'index_version':i['index_version'],'method':'bm25','cases':[]}
for label in ['normal','partner','missing']:
 bad=deepcopy(i)
 for c in bad['chunks']:
  if c['doc_id']=='maintenance':
   if label=='partner':c['visibility']='partner'
   if label=='missing':c.pop('visibility',None)
 for role in ['public','internal']:
  try:
   hits=search('内部维护窗口',role=role,k=20,method='bm25',index=bad)
   row={'case':label,'role':role,'count':len(hits),'ids':[h['doc_id'] for h in hits],'maintenance_present':any(h['doc_id']=='maintenance' for h in hits),'error':None}
  except Exception as e:row={'case':label,'role':role,'error':type(e).__name__+': '+str(e)}
  res['cases'].append(row);print(json.dumps(row,ensure_ascii=False))
print('positive_public_cache=',search('缓存键',role='public',k=1,method='bm25',index=i)[0]['doc_id'])
write_json(OUT/'lab05/filter_probe.json',res)
