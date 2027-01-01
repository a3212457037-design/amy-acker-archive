"""Local, bilingual release checks for the December interview."""
import sys
from assignment_x import URL
sys.argv.append('local')
exec(open('test.py').read().split('def check(')[0])
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=os.getenv('CHROME_PATH') or None,args=['--no-sandbox'])
    for prefix,width in [('',390),('/en',1280)]:
        page=b.new_page(viewport={'width':width,'height':850})
        page.set_default_timeout(11000)
        page.route('**/*',local)
        page.on('pageerror',lambda e:errs.append(str(e)))
        def visit(path):
            page.goto(host+prefix+path)
            page.wait_for_selector('header.menu-ready')
            page.wait_for_function("!document.querySelector('main[aria-busy]')")
            assert not errs,errs
        visit('/')
        assert page.locator('main a[href="'+prefix+'/item/499/"]').count()>=1
        visit('/item/499/')
        assert page.locator('main a[href="'+URL+'"]').count()>0
        page.locator('main a[href*="/amy/186/"]').first.click()
        page.locator('#L6588').wait_for()
        assert 'Wonder' in page.locator('#L6588').inner_text()
        assert 'Billy' in page.locator('#L6580').inner_text()
        assert page.locator('main a[href="'+URL+'"]').count()>0
        assert page.locator('#language').get_attribute('href').startswith(('/en' if not prefix else '')+'/amy/186/')
        for n in [61,185]:
            visit('/amy/'+str(n)+'/')
            assert page.locator('a[href="'+prefix+'/amy/186/?at=L6588"]').count()==1
        visit('/audio/?at=L392')
        assert page.locator('#L392 a[href="'+prefix+'/item/499/"]').count()==1
        visit('/search/')
        page.locator('#q').fill('Assignment X Allison')
        page.locator('#hits a[href="'+prefix+'/item/499/"]').first.wait_for()
        assert not errs,errs
        print(prefix or 'zh', 'home, card, text, credits, cross-links, index, search OK')
        page.close()
    b.close()
