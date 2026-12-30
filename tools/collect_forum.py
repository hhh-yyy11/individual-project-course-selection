from pathlib import Path
import os
os.environ['PLAYWRIGHT_BROWSERS_PATH']=str(Path.home()/'AppData/Local/ms-playwright')
from playwright.sync_api import sync_playwright
from pathlib import Path
import json, time, re, datetime
folder=Path(__file__).resolve().parents[1]/'data/forum'
folder.mkdir(exist_ok=True)
url='https://pd.qq.com/s/0dyyi2s9qr?b=9&subc=741041212'
selector='a[href*="/g/iloveswufe/post/"][href*="subc=741041212"]'
with sync_playwright() as p:
    b=p.chromium.launch(headless=False)
    page=b.new_page(locale='zh-CN')
    page.goto(url,wait_until='domcontentloaded',timeout=40000)
    links=page.locator(selector)
    time.sleep(6)
    import sys
    if '--login' in sys.argv:
        print('等待你在独立 Chromium 窗口登录腾讯频道',flush=True)
        page.get_by_text('我的频道',exact=True).first.wait_for(timeout=360000)
        time.sleep(3)
    if not links.count():
        page.get_by_text('选课',exact=True).last.click(timeout=20000)
    links.first.wait_for(timeout=20000)
    idle=0
    output=folder/'posts.jsonl'
    known={json.loads(s)['post_id'] for s in output.read_text(encoding='utf8').splitlines() if s.strip()} if output.exists() else set()
    seen=set()
    for i in range(400):
        batch=links.evaluate_all("""nodes=>nodes.map(a=>[a.href,a.innerText.split('\\n').slice(2,-3).join('\\n'),a.querySelector('.edit-time')?.innerText||'',a.querySelector('[class$="__comment"]')?.innerText||'',a.innerText.includes('全文')])""")
        old=len(seen)
        with output.open('a',encoding='utf8') as f:
            for href,txt,date,count,cut in batch:
                pid=href.split('?')[0].split('/')[-1]
                seen.add(pid)
                if pid in known or not txt.strip():continue
                r=dict(post_id=pid,source_url=href,content=txt.strip(),display_date=date,comment_count=int(count) if count.isdigit() else 0 if count=='评论' else None,truncated=cut,collected_at=datetime.datetime.now().astimezone().isoformat(timespec='seconds'),section='选课',platform='腾讯频道',channel='iloveswufe')
                f.write(json.dumps(r,ensure_ascii=False)+'\n')
                known.add(pid)
                if len(known)>=560:break
        idle=idle+1 if old==len(seen) else 0
        if i%20==0: print(i,len(seen),len(known),flush=True)
        if idle in (2,6):
            page.mouse.wheel(0,-3800)
            time.sleep(2)
        if idle>=10 or len(known)>=560:break
        if re.search('请完成验证|访问过于频繁|登录后查看更多',page.locator('body').inner_text()):break
        page.mouse.move(640,510)
        page.mouse.wheel(0,980)
        time.sleep(1.0 if idle<3 else 1)
    print('saved',len(known))
    b.close()
