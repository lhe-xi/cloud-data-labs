from copy import deepcopy
import json
from coursekit.intelligence import SOURCE,read_jsonl,latest_documents,load_index,search
from coursekit.common import OUT,write_json
i=load_index(); rows=read_jsonl(SOURCE)
queries=['内部维护窗口 变更审批','合作伙伴 访问 维护窗口','内部维护窗口','合作伙伴访问控制','缓存键应包含哪些信息？','缓存权限版本生成器']
res={'method':'bm25','index_version':i['index_version'],'source_rows':len(rows),'active_documents':i['active_documents'],'chunks':len(i['chunks']),'documents':[(d['doc_id'],d['title'],d['version'],d['status'],d['visibility']) for d in latest_documents(rows)],'queries':[],'source_offsets_valid':all(c['text']==next(d for d in latest_documents(rows) if d['doc_id']==c['doc_id'])['text'][c['start']:c['end']] for c in i['chunks'])}
for q in queries:
 for role in ['public','internal']:
  h=search(q,role=role,k=3,method='bm25',index=i)
  res['queries'].append({'question':q,'role':role,'hits':h})
write_json(OUT/'lab05/query_comparison.json',res)
print('BM25; raw=',len(rows),'active=',i['active_documents'],'chunks=',len(i['chunks']),'offsets_valid=',res['source_offsets_valid'])
print('documents=',res['documents'])
for r in res['queries']:print(r['question'],r['role'],[(h['doc_id'],h['title'],round(h['score'],6),h['chunk_id']) for h in r['hits']])
