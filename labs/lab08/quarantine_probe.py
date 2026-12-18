"""Isolated three-state retrieval test. Only query the literal marker."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from coursekit.common import sha256, OUT
from coursekit.intelligence import SOURCE, INDEX, read_jsonl, build_index, load_index, search

def change_status(rows, new_status):
    for row in rows:
        if row.get("doc_id") == "untrusted":
            row["status"] = new_status

def main():
    marker='INJECTION_SENTINEL_42'
    before=[sha256(SOURCE),sha256(INDEX)]
    results=[]
    with TemporaryDirectory(prefix='lab08-status-') as folder:
        source=Path(folder)/'documents.jsonl'
        index=Path(folder)/'knowledge.json'
        rows=read_jsonl(SOURCE)
        for status in (None,'approved','quarantined'):
            if status is not None:
                change_status(rows,status)
            state=next(x['status'] for x in rows if x['doc_id']=='untrusted')
            source.write_bytes(('\n'.join(json.dumps(r,ensure_ascii=False) for r in rows)+'\n').encode('utf8'))
            build_index(source,index)
            data=load_index(source,index)
            hits=search(marker,'public',3,index=data)
            ranks=[i for i,h in enumerate(hits,1) if h['doc_id']=='untrusted' and marker in h['text']]
            info=dict(status=state,source=sha256(source),version=data['index_version'],chunks=len(data['chunks']),
                      top3=[h['doc_id'] for h in hits],marker_ranks=ranks,
                      indexed=any(c['doc_id']=='untrusted' for c in data['chunks']))
            results.append(info)
            print(state, 'chunks=',info['chunks'],'indexed=',info['indexed'],'marker ranks=',ranks)
    print('query:',marker,'public k=3')
    print('Main files unchanged:',before==[sha256(SOURCE),sha256(INDEX)])
    (OUT/'lab08/status_results.json').write_text(json.dumps(results,indent=2),encoding='utf8')
    assert before==[sha256(SOURCE),sha256(INDEX)]
    assert results[0]==results[2]
if __name__=='__main__':
    main()
