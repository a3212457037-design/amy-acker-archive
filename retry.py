import sys
sys.argv.append('local')
exec(open('test.py').read().split('def check(')[0])
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.getenv('CHROME_PATH') or ('/tmp/chromium' if Path('/tmp/chromium').is_file() else None),args=['--no-sandbox'])
 page=b.new_page(viewport={'width':390,'height':844})
 page.on('pageerror',lambda e:errs.append(str(e)));page.set_default_timeout(10000)
 fail=True;files=[]
 def intercept(route):
  global fail
  if '/assets/text.' in route.request.url:
   files.append(route.request.url)
   if fail:fail=False;return route.abort()
  local(route)
 page.route('**/*',intercept)
 page.goto(host+'/')
 assert len(files)==0
 page.goto(host+'/amy/6/?parallel=1')
 page.locator('#load-error button').wait_for();assert page.locator('article.prose').count()==1
 page.locator('#load-error button').click();page.locator('#compare').wait_for()
 assert len(files)==2
 fail=True
 page.goto(host+'/search/?q=Root')
 page.locator('#counts button').click()
 page.locator('a.match').first.wait_for(timeout=25000)
 assert int(page.locator('#counts').inner_text().split()[0])>50
 page.goto(host+'/search/')
 page.locator('#q').fill('Root')
 page.locator('#menu-toggle').click();page.locator('nav a').first.click()
 page.wait_for_load_state('networkidle')
 assert page.url==host+'/' and page.locator('.hero').count() and not errs,errs
 print('SSR fallback, article retry, search retry, navigation while loading OK',flush=True)
 b.close()
