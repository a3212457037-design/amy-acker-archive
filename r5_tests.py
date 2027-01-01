"""R5 local regression checks for bilingual search, profile links and previews."""
import json
import re
import sys
sys.argv.append('local')
exec(open('test.py').read().split('def check(')[0])

def static_checks():
    data=json.loads(Path('pack.json').read_text())
    items=[c['rid'] for c in data['zh']['cards'] if c['person']=='James']
    assert len(items)==53
    seen=0
    for pre in ('','/en'):
        paths=[f'/james/{i}/' for i in range(1,110)]+[f'/item/{i}/' for i in items]
        for path in paths+topics:
            s=Path('site'+pre+path+'index.html').read_text()
            assert f'property="og:image" content="{picture}"' in s,path
            people=re.findall(r'data-route="#people" href="([^"]+)"',s)
            assert people and set(people)=={pre+'/james/'},(path,people)
            seen+=1
    print('Static navigation and sharing image OK',seen)

def check_browser(page,pre):
    page.route('**/*',local)
    page.on('pageerror',lambda e: errs.append(str(e)))
    page.set_default_timeout(20000)
    def go(path):
        page.goto(host+pre+path)
        page.wait_for_selector('header.menu-ready')
        page.wait_for_function("!document.querySelector('main[aria-busy]')")
    def query(s):
        page.fill('#q',s)
        page.wait_for_function(r"/^\d/.test(document.querySelector('#counts,.vcount')?.textContent)")
        return int(page.locator('#counts,.vcount').first.inner_text().split()[0])
    go('/search/')
    for full,term,alias in [('疑犯追踪','疑犯','POI'),('天赋异禀','异禀','The Gifted'),('无事生非','无事','Much Ado About Nothing')]:
        total=query(full)
        part=query(term)
        assert part and total==query(alias)>0,(full,total,part)
        print(pre or 'zh',full,total,term,part)
    assert query('Root')==144
    page.select_option('#p','james')
    assert page.locator('a.match').evaluate_all('a=>a.map(x=>x.pathname)')==[pre+'/james/66/',pre+'/james/97/']
    assert query('疑犯追踪')>0
    assert page.locator('a.match[href*="interviews-poi"]').count()==0
    assert page.locator('a.match[href*="/topics/"]').count()
    page.select_option('#p','amy')
    assert query('Root')>0
    page.select_option('#scope','index')
    assert page.locator('a.match[href*="/topics/"]').count()
    for path in ['/videos/','/interviews/']:
        go(path)
        print(pre+path,query('疑犯追踪'),query('疑犯'))
        assert query('疑犯')>0
    go('/amy/')
    page.fill('#term','疑犯')
    page.wait_for_function("!document.querySelector('#hits[aria-busy]')")
    assert page.locator('.chapter').count()>0
    for path in topics+['/item/440/','/james-interviews/']:
        go(path)
        assert page.locator('nav a[data-route="#people"]').get_attribute('href')==pre+'/james/'
        assert page.locator('meta[property="og:image"]').get_attribute('content')==picture
    go('/james-ig/')
    page.locator('footer a[data-route="#people"]').click()
    page.wait_for_selector('#term')
    assert page.url==host+pre+'/james/'
    page.go_back()
    page.wait_for_selector('main .prose')
    assert page.locator('nav a[data-route="#people"]').get_attribute('href')==pre+'/james/'
    assert not errs,errs
    print('Passed',pre or 'zh',page.viewport_size)

if __name__=='__main__':
    topics=['/james-update/','/james-ig/','/james-x/','/james-ig-links/','/james-x-links/']
    picture=re.search('property="og:image" content="([^"]+)"',Path('site/james/index.html').read_text())[1]
    static_checks()
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.getenv('CHROME_PATH') or None,args=['--no-sandbox'])
        for width in [390,1280]:
            for lang in ['','/en']:
                page=browser.new_page(viewport=dict(width=width,height=844))
                check_browser(page,lang)
                page.close()
        browser.close()
