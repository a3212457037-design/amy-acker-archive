"""Bilingual interaction checks for the second independent audit and mobile follow-up."""
import sys,re,json
sys.argv.append('local')
exec(open('test.py').read().split('def check(')[0])
def run(page,pre):
 def go(path):
  page.goto(host+pre+path)
  page.wait_for_function("!!document.querySelector('header.menu-ready')&&!document.querySelector('main[aria-busy]')")
  assert not errs,errs[:2]
 go('/#people')
 assert page.locator('.archive-text .prose').count()==185
 page.fill('#term','Root');assert 0<page.locator('#hits .chapter').count()<185
 go('/#people?profile=james')
 assert page.locator('.archive-text .prose').count()==109
 page.fill('#term','The Lost Boys');assert 0<page.locator('#hits .chapter').count()<109
 go('/#people?q=Root');assert 0<page.locator('#hits .chapter').count()<185
 go('/');assert page.locator('.recent-cover').count()==2
 assert len(set(page.locator('.watchdesk img').evaluate_all('els=>els.map(i=>i.src)')))==8
 assert page.locator('.archive-dates time').evaluate_all('els=>els.map(i=>i.dateTime)')==['2026-12-20','2027-01-01']
 page.click('button[data-choice="james"]')
 for sel in ['nav','footer']:assert page.locator(sel+' a[data-route="#people"]').get_attribute('href')==pre+'/james/'
 page.click('#menu-toggle');page.keyboard.press('Escape')
 assert page.locator('#menu-toggle').get_attribute('aria-expanded')=='false'
 page.click('#menu-toggle');page.click('nav a[data-route="#people"]');page.wait_for_selector('#term')
 assert page.url==host+pre+'/james/'
 assert page.locator('#menu-toggle').get_attribute('aria-expanded')=='false'
 assert page.locator('button[data-topic]').evaluate_all('els=>els.length>3&&els.every(e=>e.clientWidth+1>=e.scrollWidth&&e.getBoundingClientRect().right<=innerWidth&&e.clientHeight>=42)')
 page.click('#theme');page.locator('button[data-topic]').nth(1).click()
 assert page.locator('button[data-topic]').nth(1).get_attribute('aria-pressed')=='true'
 page.locator('footer .to-top').click()
 assert page.evaluate('scrollY')==0
 go('/documents/');assert page.locator('main .listing').count()==33
 assert all(x not in page.locator('main').inner_text() for x in ['36 份','36 pages','36 reports','December 1, 2026','2026 年 12 月 1 日'])
 go('/all-interviews/?page=75');assert page.url==host+pre+'/all-interviews/?page=42'
 assert page.locator('link[rel=canonical]').get_attribute('href')==page.url
 go('/captions/?page=2');assert page.locator('link[rel=canonical]').get_attribute('href')==page.url
 # Stall a chapter fetch. The old layout should remain in place until the data arrives.
 go('/');old=page.title();requests=[]
 def stall(route):requests.append(route)
 page.route('**/assets/text.*.json',stall)
 page.locator('.works a').nth(1).click()
 page.wait_for_function("document.querySelector('main[aria-busy]')!==null")
 page.wait_for_timeout(170)
 assert requests and 'Root' in page.title() and page.title()!=old and page.locator('main .hero').count()
 assert not re.search(r'正在载入正文|Loading text',page.locator('main').inner_text())
 for req in requests:local(req)
 page.wait_for_selector('#compare')
 assert page.locator('article.prose').count() and not errs,errs
 print(pre,'legacy links, filtered chips, James menu, dates, 33 entries, pagination and slow reader OK',flush=True)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.getenv('CHROME_PATH') or ('/tmp/chromium' if Path('/tmp/chromium').is_file() else None),args=['--no-sandbox'])
 for pre in ('','/en'):
  page=b.new_page(viewport={'width':390,'height':844})
  page.route('**/*',local);page.on('pageerror',lambda e:errs.append(str(e)));page.set_default_timeout(15000)
  run(page,pre);page.close()
 b.close()
