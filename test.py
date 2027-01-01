import re,sys,os
from pathlib import Path
from playwright.sync_api import sync_playwright
from urllib.parse import urlsplit
mode=sys.argv[1]
host='https://amy.19761205.best'
errs=[]
def local(route):
 u=urlsplit(route.request.url)
 if u.netloc!=urlsplit(host).netloc or route.request.resource_type=='image':return route.abort()
 k=u.path.lstrip('/')
 if not k or k.endswith('/'):k+='index.html'
 f=Path('site')/k
 if not f.is_file():f=Path('orig')/k
 if not f.is_file():errs.append('missing '+str(f));return route.abort()
 route.fulfill(path=f)
def check(path):
 page.wait_for_function("!document.querySelector('main[aria-busy]')",timeout=12000)
 page.wait_for_url(host+path,timeout=4000)
 assert page.locator('link[rel="canonical"]').get_attribute('href')==host+path.split('?')[0],page.url
 assert not errs,errs[:3]
def save():
 for pre in ['','/en']:
  for name in ['journal','photos','videos','credits','notes','all-interviews','chronology']:
   path=pre+'/'+name+'/'
   page.goto(host+path)
   print(path,page.title(),len(page.locator('main').inner_text()),errs[:1],flush=True)
   check(path)
   d=Path('snap'+path);d.mkdir(exist_ok=True,parents=True)
   (d/'body').write_text(page.locator('main').inner_html())
def run():
 for path in ['/','/en/','/amy/','/en/james/','/amy/6/','/en/amy/6/','/james/109/','/item/145/','/library/','/videos/','/timeline/','/documents/','/interviews-poi/','/topics/','/captions/','/search/','/photos/','/journal/','/notes/','/credits/']:
  page.goto(host+path);check(path)
  print(path,page.locator('h1').first.inner_text()[:25],page.locator('a[href^="#"]').count(),page.evaluate('document.body.scrollWidth-innerWidth'),flush=True)
  if path=='/amy/':assert page.locator('main').text_content().find('压根没想到')!=-1
 page.goto(host+'/#read/amy-6?at=L163');check('/amy/6/?at=L163')
 page.locator('#compare').click();check('/amy/6/?at=L163&parallel=1')
 page.locator('#language').click()
 print('switched',page.url);assert '/en/amy/6/' in page.url
 page.wait_for_selector('header.menu-ready');
 if page.locator('#menu-toggle').is_visible():page.locator('#menu-toggle').click()
 page.locator('nav a').first.click();check('/en/')
 page.go_back();page.wait_for_function("!document.querySelector('main[aria-busy]')");assert 'Understood Root' in page.title()
 page.goto(host+'/amy/#L163');check('/amy/6/?at=L163')
 page.goto(host+'/');page.locator('.works a').nth(1).click();check('/amy/6/')
 page.wait_for_selector('header.menu-ready');
 if page.locator('#menu-toggle').is_visible():page.locator('#menu-toggle').click()
 page.locator('nav a').nth(4).click();check('/all-interviews/')
 page.locator('#q').fill('Root');check('/all-interviews/?q=Root')
 page.locator('#p').select_option('amy');print(page.url);page.reload();assert page.locator('#p').input_value()=='amy'
 page.locator('#clear').click();check('/all-interviews/')
 page.keyboard.press('Control+k');check('/search/');page.locator('#q').fill('Root Shaw');page.locator('#hits a').first.wait_for(timeout=20000)
 print(page.locator('#counts').inner_text());page.locator('#hits a').first.click();print(page.url);assert any(x in page.url for x in ['/item/','/amy/'])
 page.goto(host+'/');page.locator('#theme').click();assert page.locator('#theme circle').count()==1;assert page.locator('.hang-title').count()>=1
 print('DONE',errs)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.getenv('CHROME_PATH') or ('/tmp/chromium' if Path('/tmp/chromium').is_file() else None),args=['--no-sandbox'])
 page=b.new_page(viewport={'width':390 if mode=='mobile' else 1280,'height':850})
 page.route('**/*',local);page.on('pageerror',lambda e:errs.append(str(e)));page.set_default_timeout(9000)
 if mode=='snap':save()
 else:run()
 b.close()
