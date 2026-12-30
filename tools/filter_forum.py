from pathlib import Path
import json,re,collections
base=Path(__file__).resolve().parents[1]/'data/forum'
rows=list(map(json.loads,(base/'posts.jsonl').read_text(encoding='utf8').splitlines()))
comments=list(map(json.loads,(base/'comments.jsonl').read_text(encoding='utf8').splitlines()))
print(collections.Counter(r['channel'] for r in rows),collections.Counter(r.get('keyword','栏目') for r in rows))
seen=set()
selected=[]
for r in rows:
    x=re.sub(r'\s+','',r['content'])
    if x in seen:continue
    seen.add(x)
    if re.search('收书|出书|收.*真题|收.*资料|卖|有偿|带价|出.*指南|出售|蹲.*群|收.*教材',x): continue
    if not re.search('选课|选修|选哪|选什么|选啥|公选|跨选|给分|绩点|推荐.*课|老师|刷分|考核|选体育|课.*推荐|避雷|水课|抢课|退课|补选|通识|重修|选上|课表',x):continue
    r['intent']='询问或求助' if re.search('求|问|吗|怎么|哪|咋|有没有|有无|蹲|？|[?]',x) else '其他讨论（待核实）'
    selected.append(r)
print(len(seen),len(selected),collections.Counter(r['intent'] for r in selected),sum(r['truncated'] for r in rows))
(base/'candidates.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in selected),encoding='utf8')
