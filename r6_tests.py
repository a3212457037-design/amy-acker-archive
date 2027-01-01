"""R6 checks for browser history, bilingual reading and short caption spans."""
import sys
sys.argv.append('local')
exec(open('test.py').read().split('def check(')[0])

def run(page,pre):
    page.set_default_timeout(15000)
    page.route('**/*',local)
    page.on('pageerror',lambda error:errs.append(str(error)))

    def ready():
        page.wait_for_selector('header.menu-ready')
        page.wait_for_function("!document.querySelector('main[aria-busy]')")
        page.evaluate("()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done(true))))")
        assert not errs,errs

    def open_page(path):
        page.goto(host+pre+path)
        ready()

    def scroll_to(key):
        line=page.locator('#'+key)
        line.evaluate("e=>{e.scrollIntoView({block:'center'});window.scrollBy(0,innerHeight*.295)}")
        return line

    for key,number in [('L256',236),('L130',116)]:
        open_page('/audio/')
        line=scroll_to(key)
        pos="e=>[window.scrollY,e.closest('.scroll').scrollTop,e.closest('.scroll').scrollLeft]"
        link=line.locator('a[href*="/item/'+str(number)+'/"]').first
        link.scroll_into_view_if_needed()
        before=line.evaluate(pos)
        assert before[1]>10000,before
        link.click()
        ready()
        assert page.url==host+pre+'/item/'+str(number)+'/',page.url
        for turn in range(2):
            page.go_back()
            ready()
            after=line.evaluate(pos)
            assert max(abs(x-y) for x,y in zip(before,after))<=2,(key,before,after)
            if not turn:
                page.go_forward()
                ready()
        print(pre,key,'history',before,after,flush=True)

    for path,key in [('/amy-ig-links/','L320'),('/audio/','L256'),('/topics/','L793'),('/amy/6/','L163')]:
        open_page(path)
        line=scroll_to(key)
        if path=='/topics/':
            line.evaluate("e=>window.scrollBy(0,e.getBoundingClientRect().top+e.offsetHeight/2-innerHeight/4)")
        # A locator click can scroll the sticky header and move the reading position.
        rect=page.locator('#language').bounding_box()
        x,y=rect['x']+rect['width']/2,rect['y']+rect['height']/2
        with page.expect_navigation():
            if page.viewport_size['width']<700:
                page.touchscreen.tap(x,y)
            else:
                page.mouse.click(x,y)
        ready()
        assert page.url==host+('' if pre else '/en')+path+'?at='+key,(page.url,key)
        assert line.evaluate("""el=>{
          const r=el.getBoundingClientRect(),box=el.closest('.scroll')?.getBoundingClientRect();
          return r.bottom>Math.max(document.querySelector('header').getBoundingClientRect().bottom,box?.top||0)
            && r.top<Math.min(innerHeight,box?.bottom||innerHeight)
        }"""),(key,page.url)
        print(pre,path,'language',key,flush=True)

    for code,expected,seconds in [
        ('cap_broadway_highstakes2_publiccaptions','02:49.02–02:49.86',None),
        ('asr_8kWfETWeKxk__turbo','49:22.08–49:22.98',2962),
        ('asr_4-pP4bMFO3c__turbo','16:40.08–16:40.48',1000)]:
        open_page('/captions/?id='+code)
        assert expected in page.locator('.cueTime').inner_text(),expected
        if seconds:
            href=page.get_by_text(expected,exact=True).first.get_attribute('href')
            assert 't='+str(seconds)+'s' in href,href
    print('R6 passed',pre or 'zh',page.viewport_size,flush=True)

if __name__=='__main__':
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.getenv('CHROME_PATH') or None,args=['--no-sandbox'])
        for width in [390,1280]:
            for lang in ['','/en']:
                page=browser.new_page(viewport=dict(width=width,height=844),is_mobile=width<700,has_touch=width<700)
                run(page,lang)
                page.context.close()
        browser.close()
