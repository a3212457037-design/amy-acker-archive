"""Test direct reads, on-demand catalog, transient failures, and the two editions."""
import sys
sys.argv.append("local")
exec(open('test.py').read().split('def check(')[0])
from lean import BLURBS
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.getenv('CHROME_PATH') or ('/tmp/chromium' if Path('/tmp/chromium').is_file() else None),args=['--no-sandbox'])
 for pre in ['','/en']:
  page=b.new_page(viewport=dict(width=390,height=825))
  page.set_default_timeout(12000);req=[];fail=False
  def load(route):
   global fail
   u=route.request.url
   if '/assets/' in u:req.append(u)
   if fail and '/assets/data.' in u:
    fail=False;return route.abort()
   return local(route)
  page.route('**/*',load);page.on('pageerror',lambda e:errs.append(str(e)))
  for path in ['/','/amy/','/james/','/amy/6/?at=L177']:
   req.clear();page.goto(host+pre+path);page.wait_for_selector('header.menu-ready')
   assert not any('data.' in x or '/text.' in x for x in req),req
   if path=='/amy/':
    page.fill('#term','Root');page.wait_for_function("!document.querySelector('#hits[aria-busy]')")
    assert 0<page.locator('.chapter').count()<185
   if path=='/':
    page.locator('.vthumb').first.click()
    assert page.locator('dialog[open]').count()
    page.keyboard.press('Escape')
  assert page.locator('#L177').count()
  page.goto(host+pre+'/');fail=True
  page.locator('#menu-toggle').click()
  page.locator('nav a[href$="/all-interviews/"]').click()
  page.locator('#load-error button').click()
  page.wait_for_selector('#hits h3')
  assert page.locator('.card-index a').count()==499 and not errs,errs
  for rid,v in BLURBS.items():
   page.goto(host+pre+'/item/'+str(rid)+'/')
   txt=v[bool(pre)]
   assert page.locator('.leadCopy').inner_text()==txt
   assert page.locator('meta[name=description]').get_attribute('content')==txt
   page.locator('#compare').click()
   assert v[not bool(pre)] in page.locator('main').inner_text()
   page.locator('#compare').click()
  assert not errs,errs
  print(pre or 'zh','passed',flush=True)
  page.close()
 b.close()
