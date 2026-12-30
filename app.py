import re
import streamlit as st
import pandas as pd
from html import escape
from course_queries import catalog,read,names,summary,ranked,norm,PIN,initials,FACULTY,DISPUTED
st.set_page_config(page_title='西南财经大学选课助手',layout='wide')
st.markdown("""<style>
:root{--blue:#175fc4;--ink:#152f54;--muted:#516986;--line:#dce7f5;--primary-color:#175fc4}
.stApp,[data-testid=stHeader]{background:#fff;color:var(--ink)}
[data-testid=stHeader]{background:transparent;pointer-events:none}
[data-testid=stHeader] button{pointer-events:auto}
.block-container{max-width:884px;padding:3rem 22px 4rem;font-variant-numeric:tabular-nums}
.hero{border:1px solid #d5e7fd;border-radius:21px;background:linear-gradient(113deg,#f1f8ff,#deeeff);padding:22px 26px 19px;position:relative;overflow:hidden}
.hero h1{font-size:clamp(22px,3.6vw,30px);color:#103466;letter-spacing:.6px;padding:0;line-height:1.3;font-weight:750}
.hero .subtitle{color:#445f80;line-height:1.7;font-size:14px;letter-spacing:.4px;margin-top:5px}
.hero .campus{width:32%;height:auto;position:absolute;right:0;top:0;color:#8db7ef}
.stats{display:grid;grid-template-columns:repeat(4,1fr);margin-top:19px;position:relative;background:#ffffffbd;border-radius:13px;padding:13px 0}
.stats div{display:flex;align-items:center;gap:11px;padding:0 0 0 14%;font-size:13px;color:var(--muted)}
.stats div+div{border-left:1px solid #d7e5f6}
.stats b{font-size:25px;line-height:1.2;display:block;color:var(--blue);font-family:Arial,sans-serif;font-variant-numeric:tabular-nums}
.stats svg{width:23px;color:#548bd2}
.st-key-nav{background:#e8f1fc;border-radius:15px;padding:4px;margin:16px 0 4px}
.st-key-nav button{border:none!important;background:none!important;color:#445e80!important;border-radius:11px!important;height:41px;box-shadow:none!important;padding:0!important}
.st-key-nav button p{font-weight:600;font-size:15px}
.st-key-nav button:hover{background:#ffffff87!important}
.st-key-nav button[aria-pressed=true],.st-key-nav button[kind*=Active]{background:#fff!important;color:#145dc6!important;box-shadow:0 2px 7px #20539b20!important}
[data-testid=stTextInput] [data-baseweb=input],[data-baseweb=select]>div{background:white;color:var(--ink);border:1px solid #cfdef0;border-radius:12px}
[data-testid=stTextInput] [data-baseweb=input]{min-height:46px;padding-left:6px;box-shadow:0 2px 5px #28498006}
[data-testid=stTextInput] input{color:var(--ink);background:white} [data-testid=stTextInput] [data-baseweb=base-input]{background:white}
[data-testid=stTextInput] [data-baseweb=input]:focus-within,[data-baseweb=select]>div:focus-within{border-color:#4c8dec;box-shadow:0 0 0 3px #ddecff}
[data-testid=stTextInput] span{color:var(--blue)}
.st-key-chips{margin-top:-6px;gap:7px!important}
.st-key-chips button,.st-key-people button{min-height:29px;border-radius:30px;background:#edf5ff;border:1px solid transparent;padding:3px 13px;color:#356296}
.st-key-chips button p,.st-key-people button p{font-size:13px}
.st-key-chips button:hover,.st-key-people button:hover,.stButton button:hover{color:#145bc1;border-color:#83b5fa;background:#e2efff}
.st-key-sort{margin:0 0 -3px}
.st-key-sort [data-baseweb=select]>div{min-height:34px;font-size:14px}
.sectiontitle{font-size:20px;font-weight:700;line-height:34px;color:var(--ink)}
.sectiontitle small{font-size:13px;color:var(--muted);font-weight:400;margin-left:10px}
[class*=st-key-result_]{border:1px solid var(--line)!important;border-radius:17px!important;box-shadow:0 3px 11px #184e9006;background:white;padding:16px 19px 11px!important;gap:10px!important}
.heading,.titleline,.details,.meta,.grade{display:flex;align-items:center;gap:9px}
.heading{justify-content:space-between;min-height:33px}
.titleline{font-size:18px;line-height:1.45;font-weight:650;color:#123361;flex-wrap:wrap;gap:6px}
.titleline em{font-style:normal;color:#7390ae;font-weight:400}
.rank{font-size:12px;color:#1c5fb7;background:#e6f1ff;border-radius:30px;padding:4px 10px;white-space:nowrap;margin-right:3px}
.grade{font-size:12px;color:var(--muted);flex-shrink:0;gap:5px;line-height:1.2}
.grade b{font:700 27px/1 Arial;color:var(--blue)}
.grade strong{color:var(--blue);font-weight:500}
.details,.meta{flex-wrap:wrap;gap:6px;margin-top:9px}
.details span{background:#f0f6fd;color:#36577f;font-size:13px;border-radius:6px;padding:4px 9px}
.meta{margin-bottom:9px;color:#586f8b;font-size:12px;gap:9px}
.meta i{font-style:normal;background:#fff3d9;color:#895711;border-radius:6px;padding:2px 7px}
.context{font-size:13px;line-height:1.6;color:#4a6484;margin-top:7px}
[class*=st-key-result_] details,.st-key-method details{border:none!important}
[class*=st-key-result_] summary{background:#f5f9fe!important;border-radius:9px!important;min-height:33px!important;padding:5px 10px!important;color:#426283!important}
[class*=st-key-result_] summary p,[class*=st-key-result_] button p{font-size:13px}
[class*=st-key-result_] button{color:#155fbe!important;border-color:#d4e5fc!important;background:white!important;min-height:33px!important;border-radius:9px!important;padding:4px 9px!important}
[class*=st-key-result_] button:hover{background:#edf6ff!important}
.st-key-method summary{color:#587291!important}
.st-key-method{border-top:1px solid var(--line);padding-top:6px}
:is(.st-key-sort,[class*=st-key-result_]) [data-testid=stHorizontalBlock]{flex-wrap:nowrap!important;gap:10px!important}
:is(.st-key-sort,[class*=st-key-result_]) [data-testid=stColumn]:first-child{flex:1 1 0!important;min-width:0!important}
:is(.st-key-sort,[class*=st-key-result_]) [data-testid=stColumn]:last-child{flex:0 0 113px!important;min-width:0!important}
.st-key-sort [data-testid=stColumn]:last-child{flex-basis:138px!important}
.stTabs [aria-selected=true],.stTabs button:hover{color:var(--blue)!important}
.stTabs [data-baseweb=tab-highlight],[data-testid=stCheckbox] label:has(input:checked)>span{background:var(--blue)!important}
@media(max-width:670px){
.block-container{padding:3rem 13px 3rem}.hero{padding:16px}.hero .campus,.stats svg{display:none}
.stats div{justify-content:center;padding:0;font-size:11px}.stats b{font-size:21px}
.stats{margin-top:13px;padding:10px 0;text-align:center}.hero .subtitle{font-size:12px;letter-spacing:0}
.st-key-nav button p{font-size:13px;white-space:nowrap}.st-key-nav button{height:36px;min-width:0!important}
[class*=st-key-result_]{padding:14px 13px 10px!important}.titleline{font-size:16px;gap:4px}
.grade{display:block;text-align:right}.grade span{display:block;font-size:10px}.grade b{font-size:23px}
.sectiontitle{font-size:17px}.sectiontitle small{display:none}.rank{padding:3px 7px}
.st-key-chips button{padding:3px 9px}.st-key-chips button p{font-size:12px}
}
</style>""",unsafe_allow_html=True)

pairs=catalog()
posts={r['post_id']:r for r in read('forum/posts.jsonl')}
comments=read('forum/comments.jsonl')
directory={k:list(v) for k,v in pairs.items()}
for record in FACULTY:
    directory.setdefault((record['course'],record['teacher']),[]).append(record)
teachers={n for c,t in directory for n in t.split('/')}
official={r['teacher'] for r in FACULTY}
reviewed={n for (c,t),v in pairs.items() if not summary(v)['lead'] for n in t.split('/')}
courses=sorted({c for c,t in directory})
stats=[(len(posts),'论坛帖子'),(len(comments),'论坛评论'),(len(courses),'收录课程'),(len(teachers),'收录教师')]
icons=['M3 4h18v13H9l-6 4z M7 9h10M7 13h6','M20 11a8 8 0 0 1-8 8H9l-6 2 2-5a8 8 0 1 1 15-5z M8 11h.1m4 0h.1m4 0h.1','M12 6Q7 3 2 5v14q5-2 10 1 5-3 10-1V5q-5-2-10 1v14','M16 8a4 4 0 1 1-8 0 4 4 0 1 1 8 0M4 21a8 7 0 0 1 16 0']
campus="""<svg class="campus" viewBox="0 0 260 112" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true">
<circle cx="190" cy="68" r="51" fill="#d4e8ff" stroke="none"/>
<path d="M0 92h260M15 87h235M63 83h129M70 78h115M72 53h111v5H72zM65 51l62-30 63 30zM85 46l42-20 43 20zM25 85V62h46M184 62h53v23M22 59h45M188 59h53"/>
<circle cx="127" cy="39" r="4"/>
<path d="M79 78V58h6v20m13 0V58h6v20m13 0V58h6v20m10 0V58h6v20m13 0V58h6v20m13 0V58h6v20M35 81V68h7v13m10 0V68h7v13m140 0V68h7v13m10 0V68h7v13M49 26q5-2 9 3 3-6 9-6m142 13q4-2 7 2 1-5 7-6"/>
</svg>"""
metrics=''.join(f'<div><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true"><path d="{icon}"/></svg><span><b>{n:,}</b>{label}</span></div>' for (n,label),icon in zip(stats,icons))
st.markdown(f'<div class="hero">{campus}<h1>西南财经大学选课助手</h1><div class="subtitle">查任课老师，比较考核方式，按你的目标选公选课。</div><div class="stats">{metrics}</div></div>',unsafe_allow_html=True)
if 'saved' not in st.session_state:st.session_state.saved=[]
modes=['查课程','查老师','公选课推荐','选课对比']
mode=st.segmented_control('选课方式',modes,default=modes[0],required=True,width='stretch',key='nav',label_visibility='collapsed')
options=['成绩优先','论坛口碑','给分反馈','减轻负担','实践技能','来源较多']
labels={'给分':'给分较好','平时分':'平时分较好','友好':'态度友好','实践':'实践内容','轻松':'负担较轻','讲解':'讲解获认可','推荐':'明确推荐'}
def feedback(s):
    return '  ·  '.join(v for k,v in labels.items() if k in s['tags'])
def render(results,teacher=False,order=None):
    last=None
    for i,(key,(c,t)) in enumerate(results):
        if key!=last:rank=i+1
        last=key
        rows=pairs[c,t]
        s=summary(rows)
        with st.container(border=True,key=f'result_{courses.index(c)}_{sorted(teachers).index(t.split("/")[0])}'):
            badge='' if teacher else '<span class="rank">'+(f'第 {rank} 名' if key[0] and len(results)>1 else '仅一组' if key[0] else '依据不足')+'</span>'
            grade=f'<div class="grade"><span>自述中位数</span><b>{s["score"]:g}</b><strong>分</strong></div>' if s['score'] else ''
            tags=''.join(f'<span>{escape(x)}</span>' for x in dict.fromkeys(re.split('、| / ',s['tasks'])) if x!='未说明')
            warn='<i>样本较少</i>' if s['n']<3 else ''
            hints=[]
            if s['forum']:
                hints.append(' / '.join(initials(n).upper() for n in t.split('/')))
                hints.extend(dict.fromkeys(r['course_type'] for r in rows if 'features' in r))
                if feedback(s):hints.append(feedback(s))
            if order=='论坛口碑':hints.append(f"正向反馈 {s['support']} 帖")
            if order=='给分反馈':hints.append(f"肯定整体给分 {s['feedback']} 帖")
            if order=='减轻负担' and s['light'] and not s['forum']:hints.append('有学生提到无平时作业或安排较轻松')
            notes=[r['note'] for r in rows if r.get('note') and not r.get('lead_only')]
            context=''.join(f'<div class="context">{escape(x)}</div>' for x in [' · '.join(hints),*notes] if x)
            st.markdown(f"""<div class="heading"><div class="titleline">{badge}{escape(c)} <em>·</em> {escape(t)}</div>{grade}</div>
<div class="details">{tags or '<span>考核方式待确认</span>'}</div>{context}
<div class="meta">论坛 {s['forum']} 帖　·　小红书 {s['n']-s['forum']} 篇 {warn}</div>""",unsafe_allow_html=True)
            details,action=st.columns([5,1])
            with details.expander('查看评价与原文'):
                if s['score'] and len(rows)>1:st.caption('自述成绩　'+s['grades'])
                for r in rows:
                    st.text(r['excerpt'])
                    st.markdown(f"[{r['source_title']}]({r['source_url']})")
            selected=(c,t) in st.session_state.saved
            if action.button('移出对比' if selected else '加入对比',icon=':material/check:' if selected else ':material/add:',key='save'+c+t,width='stretch'):
                saved=st.session_state.saved
                if (c,t) in saved:saved.remove((c,t))
                elif len(saved)<3:saved.append((c,t))
                else:
                    st.warning('最多同时对比三项。')
                    continue
                st.rerun()

def fill_search(key,value):
    st.session_state[key]=value

for field in ('teacher','course'):
    if field in st.session_state:st.session_state[field]=st.session_state[field]

def search(key,label,placeholder,examples):
    with st.container(key=key+'box'):
        q=st.text_input(label,key=key,placeholder=placeholder,icon=':material/search:',label_visibility='collapsed')
        with st.container(horizontal=True,key='chips' if key=='course' else 'people'):
            for name in examples:
                st.button(name,key='chip_'+name,on_click=fill_search,args=(key,name))
            if key=='course':
                with st.popover('分类'):
                    for cat in categories:
                        count=len({c for (c,t),v in directory.items() if cat in groups(c,v)})
                        st.button(f'{cat} · {count} 门',key='category_'+cat,on_click=fill_search,args=(key,cat),width='stretch')
    return q.strip()

categories=['公选课','体育课','通识核心课','通识选修课','自由选修课','数学类','人文艺术']
def groups(course,rows):
    kinds={r['course_type'] for r in rows}
    if course in ('高数','高数二','数学分析','数学建模','线性代数','概率论'):kinds.add('数学类')
    if course in ('减脂','乒乓球','网球'):kinds.add('体育课')
    if '类别有分歧' in kinds:kinds.add('通识选修课')
    return kinds

def leads(subset):
    pending=[(k,v) for k,v in subset.items() if summary(v)['lead'] and not any('school' in r for r in directory[k])]
    if not pending:return
    with st.expander(f'论坛提及 · {len(pending)} 组待核实',expanded=len(pending)==len(subset)):
        st.caption('仅有课程与老师的关联线索，可能是提问或开课信息。未参与评价排名，请核对当期课表。')
        for (c,t),rows in pending:
            st.markdown(f"**{c} · {t}**　{' / '.join(initials(n).upper() for n in t.split('/'))}　[{rows[0]['source_title']}]({rows[0]['source_url']})")

def faculty_panel(keys):
    rows=[r for r in FACULTY if (r['course'],r['teacher']) in keys]
    if not rows:return
    evaluated=any(k in pairs and not summary(pairs[k])['lead'] for k in keys)
    with st.expander(f'学院公开授课资料 · {len(rows)} 组',expanded=not evaluated):
        st.caption('学院简介列出的授课经历，按姓名拼音排列。开课学期、校区和可选范围请以教务课表为准。')
        for r in sorted(rows,key=lambda r:(r['pinyin'],r['course'])):
            name=r['teacher']
            st.markdown(f"**{name}**　{r['listed_course']}　·　[{r['school']} ↗]({r['source_url']})")
        if any(r['course_type']=='通识核心课' for r in rows):
            st.caption('课程归类参考[2025 年通识核心课设置方案](https://rwxy.swufe.edu.cn/info/1124/8134.htm)和学院介绍。')

terms=[]
if mode=='查课程':
    q=search('course','搜索课程','搜索课程名称或关键词，如金融、高数',['行为金融学','网络信息检索','高数'])
    query={'高等数学':'高数','综英三':'综合英语三','线代':'线性代数','数分':'数学分析','数学':'数学类','体育':'体育课','通识核心':'通识核心课','通识选修':'通识选修课','自由选修':'自由选修课','公选':'公选课'}.get(q,q) or '行为金融学'
    pool={k:v for k,v in directory.items() if query in groups(k[0],v)} if query in categories else directory
    choices=sorted({c for c,t in pool if query in categories or query.casefold() in c.casefold()})
    if choices:
        course=query if query in choices else choices[0]
        if len(choices)>1 and query not in choices:
            course=st.selectbox('匹配的课程',choices,index=choices.index(course))
        keys={k for k in pool if k[0]==course}
        subset={k:v for k,v in pairs.items() if k in keys}
        has_score=any(summary(v)['score'] for v in subset.values())
        evaluated={k:v for k,v in subset.items() if not summary(v)['lead']}
        if evaluated:
          with st.container(key='sort'):
            a,b=st.columns([3,1],vertical_alignment='center')
            a.markdown(f'<div class="sectiontitle">任课老师推荐<small>{len(evaluated)} 组授课记录</small></div>',unsafe_allow_html=True)
            goal=b.selectbox('排序依据',options,index=0 if has_score else 1,key='order_'+course,label_visibility='collapsed')
          if not has_score:st.caption('暂无明确总评，可参考论坛口碑和考核方式。')
          render(ranked(subset,goal),order=goal)
        terms=[course]
        faculty_panel(keys)
        leads(subset)
    else:
        st.info('暂未收录这门课。试试上方示例，或查看下方相关论坛讨论。')
        terms=[q]
elif mode=='查老师':
    q=search('teacher','搜索老师','输入姓名、拼音或首字母，如王征、wangzheng、WZ',['王征','LFY','LC'])

    matches=[n for n in names(q) if n in teachers]
    if matches:
        if len(matches)>1:st.info('匹配到多位老师，请结合课程确认姓名。')
        n=st.selectbox('匹配的老师',matches,format_func=lambda n:n+' · '+PIN[n].replace('-',' ')+' · '+'、'.join(c for c,t in directory if n in t.split('/')))
        terms=[n]
        if norm(q) in DISPUTED:
            st.info('论坛姓名与学院资料写法不同。这里列出同音候选，未合并两者的评价。')
            terms=[norm(q)]
        subset={k:v for k,v in pairs.items() if n in k[1].split('/')}
        render(ranked(subset,'来源较多'),True)
        faculty_panel({k for k in directory if n in k[1].split('/')})
        leads(subset)
    elif norm(q):
        terms=[q.strip()]
        st.info('暂未收录该姓名或缩写。下面只显示文字匹配。')
    else:st.caption(f'可查 {len(teachers)} 位老师。{len(official)} 位有学院授课资料，{len(reviewed)} 位有评价或考核信息，两者有重合。缩写相同时，请结合课程选择。')
elif mode=='公选课推荐':
    goal=st.selectbox('你的主要目标',['保研 / 提高绩点','减轻负担','实践技能','论坛口碑','来源较多'])
    if goal.startswith('保研'):
        st.caption('按历史自述成绩排序。公选课是否计入推免成绩，请核对学院规则。')
        goal='成绩优先'
    a,b=st.columns(2)
    tag=a.selectbox('希望包含的考核方式',['不限','论文','报告','展示','实践','开卷','闭卷'])
    avoid=b.checkbox('排除提到展示、汇报或表演的课程')
    interest=b.text_input('兴趣关键词',placeholder='如 金融、文学、社会')
    pool={k:v for k,v in pairs.items() if not interest.strip() or interest.strip() in k[0] or any(interest.strip() in r['excerpt'] for r in v)}
    def recommend(target):
        return ranked(pool,target,True,'' if tag=='不限' else tag,avoid)
    results=recommend(goal)
    st.caption('只列有明确教师并有公选课来源的组合。未提及某项考核不代表一定没有。')
    extra=[item for item in recommend('给分反馈') if not summary(pairs[item[1]])['score']] if goal=='成绩优先' else []
    if not results and not extra:st.info('暂无符合条件且有依据的组合。可以放宽考核或兴趣条件。')
    if extra and results:
        numeric,qualitative=st.tabs([f'有自述成绩 · {len(results)} 组',f'论坛给分反馈 · {len(extra)} 组'])
        with numeric:render(results,order=goal)
    else:
        render(results,order=goal)
        qualitative=st.container()
    if extra:
        with qualitative:
            st.caption('以下组合有正向给分描述，暂无明确总评。单独按反馈帖数排序，不折算分数。')
            render(extra,order='给分反馈')
else:
    pick=st.multiselect('选择两到三组课程与老师',[k for k,v in pairs.items() if not summary(v)['lead']],default=st.session_state.saved,max_selections=3,format_func=lambda x:' · '.join(x))
    st.session_state.saved=pick.copy()
    if pick:
        table={}
        for k in pick:
            s=summary(pairs[k])
            table[' · '.join(k)]={'自述成绩':s['grades'],'考核方式':s['tasks'],'论坛反馈':feedback(s) or '暂无明确反馈','论坛主帖':str(s['forum']),'来源篇数':str(s['n'])}
        st.table(pd.DataFrame(table))
    else:st.info('从上方选择，或在查询结果中点击「加入对比」。')

if terms:
    hits=[]
    for label,items in [('帖子',posts.values()),('评论',comments)]:
        for r in items:
            if any(x and x.casefold() in r['content'].casefold() for x in terms):
                p=posts[r['post_id']]
                hits.append({'论坛':'小财论坛' if p['channel']=='iloveswufe' else '校园论坛','类型':label,'讨论内容':r['content'],'原帖':p['source_url']})
    with st.expander(f'相关论坛讨论 · {len(hits)} 条',expanded=not matches if mode=='查老师' else not choices):
        if hits:st.dataframe(pd.DataFrame(hits),hide_index=True,width='stretch',column_config={'原帖':st.column_config.LinkColumn('原帖',display_text='打开')})
        else:st.caption('暂无对应讨论。')


with st.container(key='method'), st.expander('数据来源与排名依据',icon=':material/help_outline:'):
    st.write(f'按姓名去重。{len(reviewed)} 位有评价或考核信息，{len(official-reviewed)} 位另有学院授课资料但暂无评价，{len(teachers-reviewed-official)} 位仅有论坛任课线索。学院介绍不参与口碑排名，未核对学期课表。')
    st.write(f"小财论坛 {sum(p['channel']=='iloveswufe' for p in posts.values())} 篇，西南财经大学校园论坛 {sum(p['channel']=='cvz7ib683b' for p in posts.values())} 篇。帖子按 ID 去重，评论为部分采样。论坛搜索包含提问和截断文本。")
    st.write('小红书笔记和论坛主帖、回复按课程与授课组合归类，合授不拆分。成绩优先按自述分数中位数排序，同分时来源多者优先。论坛评价只使用已逐条对照的摘录，同帖多条回复算一个来源。')
    st.write('论坛口碑按正向反馈帖数排序，同帖数时优先展示提及更多正向维度的组合。给分反馈按明确提到整体给分较好的帖数排序，平时分单列。并列表示依据相同。样本覆盖有限，未统计好评率。')
    st.write('减轻负担参考无平时作业或安排轻松的描述，实践技能参考实验、操作、设计等内容。课程类别依据发帖人或回复，存在分歧时不进入公选课榜。')
    st.caption('个人经历不代表课程平均成绩。开课、学分与推免核算请核对所在学院当年规定。')

