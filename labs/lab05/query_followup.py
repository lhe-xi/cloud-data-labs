import json
from coursekit.intelligence import load_index,search
from coursekit.common import OUT,write_json
i=load_index();rows=[]
for q in ['合作伙伴 访问 维护窗口','合作伙伴 访问 维护窗口 例外 豁免','合作伙伴访问控制 例外 豁免']:
 for role in ['public','internal']:
  h=search(q,role=role,k=3,method='bm25',index=i)
  r={'query':q,'role':role,'hits':[{'doc_id':x['doc_id'],'chunk_id':x['chunk_id'],'score':x['score'],'text':x['text']} for x in h]};rows.append(r)
  print(q,role,[(x['doc_id'],round(x['score'],6),x['chunk_id']) for x in h])
print('source_partner_documents=',sum(c.get('visibility')=='partner' for c in i['chunks']))
print('source_contains_exception_terms=',any('豁免' in c['text'] or '例外' in c['text'] for c in i['chunks']))
write_json(OUT/'lab05/query_followup.json',{'method':'bm25','index_version':i['index_version'],'operator':'assistant','hypothesis_source':'用户2026-11-30运行后提出加入例外、豁免能改善','results':rows})
