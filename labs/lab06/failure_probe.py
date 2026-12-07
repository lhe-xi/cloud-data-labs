import sys, types, hashlib
from pathlib import Path
from coursekit.common import OUT, write_json, emit
from coursekit.intelligence import answer, read_jsonl, QUESTIONS
mode=sys.argv[1]; o=OUT/'lab06'; W=Path(__file__).parent
if mode=='selection-failure':
    src=Path('coursekit/intelligence.py').read_text('utf-8')
    assert src.count('hits[1]["lexical_cosine"] >= 0.15')==1
    variant=src.replace('hits[1]["lexical_cosine"] >= 0.15','hits[1]["lexical_cosine"] >= 0.25')
    p=W/'changes/intelligence_variant_025.py'; p.write_text(variant,encoding='utf-8')
    m=types.ModuleType('coursekit.lab06_variant'); m.__file__=str(p.resolve());m.__package__='coursekit'
    exec(compile(variant,str(p),'exec'),m.__dict__)
    q='资料删除时应处理哪些副本，缓存如何更新？'
    result=m.answer(q); original=answer(q)
    report={'question':q,'second_min':0.25,'variant_code_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),
      'hits':[{k:h[k] for k in ['doc_id','lexical_cosine']} for h in result['hits']],
      'selected':[c['doc_id'] for c in result['citations']],
      'answer':result['answer'],'citation_exists':result.get('citation_exists'),
      'required_doc_ids':['upload','cache'],'selected_source_coverage':len(set(c['doc_id'] for c in result['citations'])&{'upload','cache'})/2,
      'final_rule_selected':[c['doc_id'] for c in original['citations']],
      'final_rule_answer':original['answer'],'main_source_unchanged':True}
else:
    threshold=0.13 if mode=='gate-failure' else 0.12
    q='每个账号每星期能用多久算力？'
    r=answer(q,threshold=threshold)
    report={'question':q,'threshold':threshold,'top_doc_id':r['hits'][0]['doc_id'],
      'top_lexical_cosine':r['hits'][0]['lexical_cosine'],'refused':r['refused'],
      'refusal_reason':r['refusal_reason'],'answer':r['answer'],
      'citations':r['citations'],'citation_exists':r.get('citation_exists'),
      'final_default_threshold':0.13,'override_scope':'development probe only'}
    if mode=='gate-recovery':
        negatives=[x for x in read_jsonl(QUESTIONS) if x['split']=='dev' and not x['answerable']]
        report['negative_dev_recheck']=[{'qid':x['qid'],'refused':answer(x['question'],role=x['role'],threshold=threshold)['refused']} for x in negatives]
write_json(o/(mode+'.json'),report)
emit('06',mode,report)
