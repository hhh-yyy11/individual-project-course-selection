from pathlib import Path
import os
os.environ['PLAYWRIGHT_BROWSERS_PATH']=str(Path.home()/'AppData/Local/ms-playwright')
from playwright.sync_api import sync_playwright
from pathlib import Path
import json, time, re, datetime
folder=Path(__file__).resolve().parents[1]/'data/forum'
folder.mkdir(parents=True,exist_ok=True)
url='https://pd.qq.com/s/0dyyi2s9qr?b=9&subc=741041212'
selector='a[href*="/g/iloveswufe/post/"][href*="subc=741041212"]'
names={'iloveswufe':'西南财经大学版·小财论坛','cvz7ib683b':'西南财经大学校园论坛'}
def switch(ch):
    page.locator('#app-aside').get_by_text(names[ch],exact=True).last.click(timeout=4500)
    time.sleep(2)
def search_word(word):
    if not field.is_visible():
        page.locator('#app-aside').get_by_text('搜索',exact=True).first.click(timeout=3000)
    field.fill(word,timeout=3000)
    field.press('Enter')
    time.sleep(2)
    page.get_by_text('帖子',exact=True).first.click(timeout=3500)
    time.sleep(1)
guilds={'iloveswufe':'98740441650984183','cvz7ib683b':'578316163998803632'}
out=folder/'posts.jsonl'
records=list(map(json.loads,out.read_text(encoding='utf8').splitlines()))
known={r['post_id'] for r in records}
texts={re.sub(r'\s+','',r['content']) for r in records}
target=2100
print('baseline',len(known),len(texts),flush=True)
def gather(ch,word,limit=90):
    local=set()
    idle=0
    page.mouse.move(660,500)
    for step in range(limit):
        old=len(local)
        batch=cards.evaluate_all("""ns=>ns.slice(-10).map(a=>[a.href,a.innerText])""")
        with out.open('a',encoding='utf8') as file:
            for href,txt in batch:
                if not href.startswith('https://pd.qq.com/g/'+guilds[ch]+'/post/'):continue
                pid=href.split('?')[0].split('/')[-1]
                local.add(pid)
                lines=txt.splitlines()
                if pid in known or len(lines)<6:continue
                content='\n'.join(lines[2:-3]).strip()
                if not content or not re.match(r'^(?:(?:\d{4}-)?\d\d-\d\d|\d+(?:天|小时|分钟)前|刚刚|昨天|今天)',lines[1]):continue
                clean=re.sub(r'\s+','',content)
                if len(known)>=target:break
                if clean in texts or len(clean)<5:continue
                if re.search('有偿|带价|收.*真题|收书|出书|出售|收.*教材|出.*指南',clean):continue
                if not re.search('选课|选修|选哪|选什么|选啥|公选|跨选|给分|绩点|推荐.*课|老师|刷分|考核|选体育|课.*推荐|避雷|水课|抢课|退课|补选|通识|重修|选上|课表',clean):continue
                texts.add(clean)
                count=lines[-2]
                row=dict(post_id=pid,source_url=href,content=content,display_date=lines[1],comment_count=int(count) if count.isdigit() else None,truncated='全文' in content or content.endswith('...'),collected_at=datetime.datetime.now().astimezone().isoformat(timespec='seconds'),section='频道内搜索',keyword=word,platform='腾讯频道',channel=ch)
                file.write(json.dumps(row,ensure_ascii=False)+'\n')
                known.add(pid)
        idle=idle+1 if len(local)==old else 0
        if step%20==0:print(ch,word,step,len(local),len(known),flush=True)
        if idle>=4 or len(known)>=target:break
        page.mouse.wheel(0,1500)
        time.sleep(.60 if idle<2 else 2)
    print('end',word,len(local),len(known),flush=True)
def run_search(ch,words,limit=70):
    for word in words:
        if len(known)>=target:break
        search_word(word)
        if '搜索“'+word+'”' not in page.locator('body').inner_text():break
        gather(ch,word,limit)
with sync_playwright() as p:
    b=p.chromium.launch(headless=False)
    page=b.new_page(locale='zh-CN')
    page.goto(url,wait_until='domcontentloaded',timeout=40000)
    print('请在浏览器内登录腾讯频道。')
    page.get_by_text('我的频道',exact=True).first.wait_for(timeout=600000)
    field=page.locator('#aside-search-input')
    cards=page.locator('a[href*="/post/"]')
    time.sleep(3)
    for ch,words in [('cvz7ib683b','选课 抢课 补选 退课 英语老师'),
                     ('iloveswufe','选课 通识选修 体育老师 英语老师 退课 抢课 补选 课表 刷分 公选 选课推荐 推荐老师'),
                     ('cvz7ib683b','通识选修 体育老师 课表 刷分 公选 选课推荐 推荐老师')]:
        if len(known)>=target:break
        switch(ch)
        for word in words.split():
            if len(known)>=target:break
            try:
                run_search(ch,[word],45)
            except Exception as err:
                print(word,type(err).__name__,flush=True)
                if page.is_closed() or re.search('请完成验证|访问过于频繁',page.locator('body').inner_text()):break
    b.close()
