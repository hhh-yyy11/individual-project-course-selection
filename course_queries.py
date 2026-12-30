import re, json
from pathlib import Path
from statistics import median
from collections import defaultdict
from forum_evidence import ANNOTATIONS
from subject_catalog import SUBJECTS
ALL_LINKS=ANNOTATIONS+SUBJECTS

DATA=Path(__file__).resolve().parent/'data'
def read(name):
    path=DATA/name
    return [json.loads(s) for s in path.read_text(encoding='utf-8-sig').splitlines() if s.strip()] if path.exists() else []

PIN=dict(pair.split(':') for pair in """王明璐:wang-ming-lu 杜艳:du-yan 金祖本:jin-zu-ben 王征:wang-zheng 王璐:wang-lu 王鹏:wang-peng 卢冲:lu-chong 秦路:qin-lu 田海龙:tian-hai-long 李丁:li-ding 叶胥:ye-xu 江舟:jiang-zhou 刘婵:liu-chan 谭亚莉:tan-ya-li 王梦潇:wang-meng-xiao 王翔宇:wang-xiang-yu 申宇:shen-yu 魏嘉莹:wei-jia-ying 盛大林:sheng-da-lin 刘洋:liu-yang 贾子欢:jia-zi-huan 杨亮:yang-liang 聂开迪:nie-kai-di 张园园:zhang-yuan-yuan 刘洪仁:liu-hong-ren 倪诗蓓:ni-shi-bei""".split())

for _,teachers,spellings,*_ in ALL_LINKS:
    for teacher,spelling in zip(teachers.split('/'),spellings.split('/')):
        PIN[teacher]=spelling

FACULTY=read('faculty_courses.jsonl')
for profile in FACULTY:
    PIN[profile['teacher']]=profile['pinyin']
# Similar spellings in the same sport are search hints only. Never reassign a review.
DISPUTED={a:b for a,b in [('李春辉','李春晖'),('周正洪','周正宏'),('闫明辉','闫铭辉')] if b in PIN}
for spelling in DISPUTED:
    PIN.pop(spelling,None)

def norm(s):
    return re.sub(r'老师|教授|[\s.·_-]', '',s.lower().replace('ü','v'))

def initials(n):
    return ''.join(w[0] for w in PIN[n].split('-'))

def names(q):
    q=norm(q)
    q=DISPUTED.get(q,q)
    if not q:return []
    if q in PIN:return [q]
    return [n for n,p in PIN.items() if q in n or q==initials(n) or norm(p).startswith(q) or q==n[0]+initials(n)[1:]]

def forum_records(posts,comments):
    by_id=defaultdict(set)
    for r in comments:by_id[r['post_id']].add(r['content'])
    for c,t,_,pid,post,quotes,tags,task,kind,note in ALL_LINKS:
        if t in DISPUTED:continue
        p=posts.get(pid)
        if not p or p['content']!=post or not set(quotes)<=by_id[pid]:continue
        channel='小财论坛' if p['channel']=='iloveswufe' else '校园论坛'
        confirmed='。'.join(part for part in task.split('。') if '待定' not in part)
        yield dict(course=c,teacher=t,reported_score=None,assessment=task,
            assessment_tags=[x for x in ('论文','报告','展示','开卷','闭卷') if x in confirmed]+(['实践'] if '实践' in tags else []),
            course_type=kind,source_id=pid,source_title=channel+' · 打开原帖',source_url=p['source_url'],
            features=tags,lead_only=not tags and task=='未说明',note=note,excerpt='主帖　'+post+'\n'+'\n'.join('评论　'+q for q in quotes))

def load_records():
    records=read('course_evidence.jsonl')
    notes={n['note_id'][:8]:n for n in read('xhs/jsonl/search_contents_2026-12-21.jsonl')}
    for prefix,c,t,score,a,tags in [
        ('66ddbb43','行为金融学','张园园',94,'两次作业、小组展示、期末论文',['论文','展示']),
        ('66dd7da9','网络信息检索','王征',95,'检查笔记、期末论文',['论文']),
        ('66dd7da9','三国演义导读','刘洪仁',97,'个人展示、两次作业、期末论文',['展示','论文']),
        ('66dd7da9','全球健康概论','倪诗蓓',96,'小组讨论、报告、期末论文',['报告','论文'])]:
        n=notes.get(prefix)
        if not n:continue
        m=re.search(f'《{c}》{score}\\s*{t}老师[^\\n]+',n['desc'])
        if not m:continue
        records.append(dict(course=c,teacher=t,reported_score=score,assessment=a,assessment_tags=tags,
            course_type='待确认' if prefix=='66ddbb43' else '公选课',workload='未明确',
            source_id=n['note_id'],source_title=n['title'],source_url='https://www.xiaohongshu.com/explore/'+n['note_id'],excerpt=m[0]))
    records.extend(forum_records({p['post_id']:p for p in read('forum/posts.jsonl')},read('forum/comments.jsonl')))
    return records

def catalog():
    pairs=defaultdict(list)
    for r in load_records():
        if r['teacher']:pairs[(r['course'],r['teacher'])].append(r)
    return pairs

def summary(rows):
    grades=[r['reported_score'] for r in rows if r['reported_score'] is not None]
    tasks=' / '.join(dict.fromkeys(r['assessment'] for r in rows if r['assessment']!='未说明')) or '未说明'
    tags=set().union(*(r.get('features',[]) for r in rows))
    forum=len({r['source_id'] for r in rows if 'features' in r})
    return dict(lead=all(r.get('lead_only') for r in rows),grades='、'.join(map(str,sorted(grades))) if grades else '未提供',
        forum=forum,tags=tags,feedback=len({r['source_id'] for r in rows if '给分' in r.get('features',[])}),
        support=len({r['source_id'] for r in rows if r.get('features')}),
        score=median(grades) if grades else 0,tasks=tasks,n=len(set(r['source_id'] for r in rows)),
        light='轻松' in tags or any('无平时作业' in r['assessment'] or '没有平时作业' in r['excerpt'] or '灵活轻松' in r['excerpt'] for r in rows if 'features' not in r),
        practical='实践' in tags or any(re.search('实用|实践|实证|操作|实验|技能|表演|设计',r['excerpt']) for r in rows if 'features' not in r))

def ranked(pairs,goal,public=False,tag='',avoid=False):
    result=[]
    for pair,rows in pairs.items():
        if all(r.get('lead_only') for r in rows):continue
        if public and not any(r['course_type']=='公选课' for r in rows):continue
        s=summary(rows)
        if tag and not any(tag in r['assessment_tags'] for r in rows):continue
        if avoid and re.search('展示|pre|汇报|表演',s['tasks'],re.I):continue
        value={'成绩优先':s['score'],'减轻负担':s['light'],'实践技能':s['practical'],'来源较多':s['n'],
               '给分反馈':s['feedback'],'论坛口碑':s['support']}[goal]
        if public and not value:continue
        tie=len(s['tags']) if goal=='论坛口碑' else 0 if goal=='给分反馈' else s['n']
        result.append(((value,tie),pair))
    return sorted(result,key=lambda v:v[0],reverse=True)
