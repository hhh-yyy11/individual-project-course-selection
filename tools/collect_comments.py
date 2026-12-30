from pathlib import Path
import os,json,re,time,datetime,sys
from collections import Counter
os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH',str(Path.home()/'AppData/Local/ms-playwright'))
from playwright.sync_api import sync_playwright
folder=Path(__file__).resolve().parents[1]/'data/forum'
def read(name):
    path=folder/name
    return list(map(json.loads,path.read_text(encoding='utf8').splitlines())) if path.exists() else []
posts=read('candidates.jsonl')
recent={r['post_id'] for r in posts if r['channel']=='iloveswufe'
        and r.get('collected_at','').startswith('2026-12-30')
        and re.match(r'^(?:刚刚|今天|昨天|\d+(?:分钟|小时)前|[1-6]天前|(?:2026-)?12-(?:2[4-9]|30)\b)',r['display_date'])}
out=folder/'comments.jsonl'
seen={(r['post_id'],r['content']) for r in read(out.name)}
done={a for a,b in seen}
ranked=sorted([r for r in posts if r['comment_count'] and r['post_id'] not in done],key=lambda r:-r['comment_count'])
queue=[r for r in ranked if r['post_id'] in recent]
for ch in ['cvz7ib683b','iloveswufe']:
    queue.extend([r for r in ranked if r['channel']==ch and r['post_id'] not in recent and re.search('给分|绩点|考核|高分',r['content'])][:10])
print('queue',len(queue),Counter(r['channel'] for r in queue),flush=True)
with sync_playwright() as p:
    b=p.chromium.launch(headless=False)
    page=b.new_page(locale='zh-CN')
    if '--login' in sys.argv:
        page.goto('https://pd.qq.com/s/0dyyi2s9qr?b=9',wait_until='domcontentloaded')
        print('请登录腾讯频道',flush=True)
        page.get_by_text('我的频道',exact=True).first.wait_for(timeout=600000)
    failures=0
    for i,r in enumerate(queue,1):
        pid=r['post_id']
        if not re.fullmatch(r'https://pd\.qq\.com/g/[\w-]+/post/'+re.escape(pid)+r'(?:\?.*)?',r['source_url']):continue
        try:
            resp=page.goto(r['source_url'],wait_until='domcontentloaded',timeout=25000)
            if resp and resp.status>=400:
                print('http',resp.status)
                if resp.status in (401,403,429): break
                continue
            page.locator('.comment-richcontent').first.wait_for(timeout=10000)
            time.sleep(.5)
            if pid not in page.url: raise ValueError('redirect')
            nodes=page.locator('.comment-list-item__info-content')
            before=len(seen)
            for step in range(5):
                items=nodes.evaluate_all("""nodes=>nodes.map(n=>[n.querySelector('.comment-richcontent')?.innerText,n.querySelector('.comment-list-item__info__title-time')?.innerText,!!n.querySelector('.comment-list-item__info__title-reply-target')])""")
                with out.open('a',encoding='utf8') as f:
                    for txt,date,reply in items:
                        txt=(txt or '').strip()
                        txt=re.sub(r'(?<!\d)1[3-9]\d{9}(?!\d)|[\w.+-]+@[\w.-]+\.\w+','[联系方式已隐藏]',txt)
                        if not txt or (pid,txt) in seen:continue
                        seen.add((pid,txt))
                        f.write(json.dumps(dict(post_id=pid,content=txt,display_date=date,is_reply=reply,channel=r['channel'],collected_at=datetime.datetime.now().astimezone().isoformat(timespec='seconds')),ensure_ascii=False)+'\n')
                if len(seen)-before>=r['comment_count'] or not items:break
                nodes.last.scroll_into_view_if_needed(timeout=2000)
                time.sleep(.8)
                if nodes.count()==len(items):break
            print(i,r['channel'],r['comment_count'],len(seen)-before,len(seen),flush=True)
            failures=0
        except Exception as exc:
            failures+=1
            print(i,type(exc).__name__,flush=True)
            if page.is_closed():break
            body=page.locator('body').inner_text(timeout=3000)
            if re.search('请完成验证|访问过于频繁|登录后查看',body) or failures>=3:
                print('停止',body[-90:])
                break
        time.sleep(2)
    b.close()
