from pathlib import Path
import httpx,json,sys
R=Path(__file__).resolve().parents[2]; W=Path(__file__).parent; Q=W/'工作记录'; O=R/'outputs/lab07'
Q.mkdir(parents=True,exist_ok=True)
mode=sys.argv[1] if len(sys.argv)>1 else 'baseline'
records=[]
def req(label,route,body=None,status=200):
 r=httpx.get('http://127.0.0.1:8000'+route,timeout=30,trust_env=False) if body is None else httpx.post('http://127.0.0.1:8000'+route,json=body,timeout=30,trust_env=False)
 b=r.json(); records.append(dict(label=label,status=r.status_code,response=b)); assert r.status_code==status,(label,r.text); return b
def ask(label,q,role='public'): return req(label,'/ask',dict(question=q,role=role))
if mode=='baseline':
 h=req('health','/health'); s=req('stats','/stats'); t=ask('stats_tool','查询实时服务统计')
 disk=json.loads((R/'data/gold/realtime_service.json').read_text('utf-8-sig')); assert s['rows']==t['rows']==disk
 a=ask('quota_cold','模拟服务的用户每周CPU推理配额是多少分钟？'); b=ask('quota_warm','模拟服务的用户每周CPU推理配额是多少分钟？'); assert not a['cache_hit'] and b['cache_hit']
 a=ask('internal_cold','内部维护窗口是什么时间？','internal'); b=ask('internal_warm','内部维护窗口是什么时间？','internal'); c=ask('public_after_internal','内部维护窗口是什么时间？'); assert not c['cache_hit'] and c['refused'] and not a['refused']
 before=req('metrics_before_failure','/metrics'); req('invalid_role','/ask',dict(question='学生配额是多少？',role='administrator'),422)
 ask('recovered','模拟服务的用户每周CPU推理配额是多少分钟？'); after=req('metrics_after_recovery','/metrics'); assert after['errors']==before['errors']+1
elif mode=='capacity':
 qs=['模拟服务的用户每周CPU推理配额是多少分钟？','查询实时服务统计','各服务有多少请求','模拟服务的用户每周CPU推理配额是多少分钟？']
 for label,q in zip(['A1','B','C','A2'],qs):
  b=ask(label,q); assert not b['refused'] and not b['cache_hit']
elif mode=='extension':
 s=req('stats','/stats'); p=ask('positive','查看平台请求统计'); n=ask('negative','导出平台全部用户明细')
 assert p.get('tool')=='service_stats' and p['rows']==s['rows'] and n.get('tool')!='service_stats'
(Q/(mode+'-responses.json')).write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(records,ensure_ascii=False,indent=2))

