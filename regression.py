import sys,json,collections,os
sys.argv.append('local')
exec(open('test.py').read().split('def check(')[0])
# Ensure that every lazy-loaded segment matches its original HTML byte for byte.
data=json.loads(Path('pack.json').read_text())
expected={(lang,a['slug']):a['html'] for lang in ('zh','en') for a in data[lang]['art']}
actual={(lang,slug):body for f in Path('site/assets').glob('text.*.json') for lang,slug,body in json.loads(f.read_text())}
assert expected==actual
print(len(actual),'bodies match',flush=True)
def run(page,pre):
 def goto(path):page.goto(host+pre+path)
 def url(path):assert page.url==host+pre+path,page.url
 def checkmeta(path):
  url(path)
  for selector,attr,want in [('link[rel=canonical]','href',host+pre+path),('meta[property="og:url"]','content',host+pre+path),('link[hreflang=en]','href',host+'/en'+path),('link[hreflang="zh-CN"]','href',host+path),('meta[property="og:title"]','content',page.title())]:
   got=page.locator(selector).get_attribute(attr)
   assert got==want,(got,want)
 def verify_back():
  y=page.evaluate('scrollY')
  assert y>400,y
  page.locator('#hits h3 a').last.click()
  assert '/item/' in page.url,page.url
  page.go_back();page.wait_for_timeout(200)
  current=page.evaluate('scrollY')
  print(pre,'back',y,current,flush=True)
  assert abs(y-current)<3
 goto('/all-interviews/')
 assert page.locator('.card-index a').count()==499
 page.locator('#hits h3 a').last.evaluate("a=>a.scrollIntoView({block:'center'})")
 verify_back()
 assert page.locator('a#next').get_attribute('href')==pre+'/all-interviews/?page=2'
 page.locator('#next').click()
 checkmeta('/all-interviews/?page=2')
 assert page.locator('a#prev').get_attribute('href')==pre+'/all-interviews/'
 page.locator('#hits h3 a').last.evaluate("a=>a.scrollIntoView({block:'center'})")
 verify_back();checkmeta('/all-interviews/?page=2')
 page.go_back();page.wait_for_timeout(120);checkmeta('/all-interviews/')
 page.go_forward();page.wait_for_timeout(120);checkmeta('/all-interviews/?page=2')
 goto('/interviews-poi/')
 page.select_option('#work','angel');checkmeta('/interviews-angel/')
 assert 'Angel' in page.title(),page.title()
 desc=page.locator('meta[name=description]').get_attribute('content')
 assert 'Angel' in desc and page.locator('meta[property="og:description"]').get_attribute('content')==desc
 page.locator('#next').click();checkmeta('/interviews-angel/?page=2')
 page.locator('#work').select_option('poi');checkmeta('/interviews-poi/')
 page.locator('#work').select_option('');page.locator('#p').select_option('');checkmeta('/all-interviews/')
 assert 'Person of Interest' not in page.title() and '疑犯追踪' not in page.title(),page.title()
 page.locator('#p').select_option('amy');page.locator('#work').select_option('poi')
 page.locator('#q').fill('Root');page.locator('#next').click();url('/interviews-poi/?q=Root&page=2')
 assert page.locator('#q').input_value()=='Root'
 goto('/videos/');page.locator('#next').click();checkmeta('/videos/?page=2')
 goto('/search/');page.locator('#q').fill('Ro');page.locator('#q').fill('Root')
 page.locator('#hits a.match').first.wait_for(timeout=25000)
 print(pre,page.locator('#counts').inner_text(),flush=True)
 total=int(page.locator('#counts').inner_text().split()[0]);assert total>50
 page.locator('#p').select_option('james')
 assert 0<int(page.locator('#counts').inner_text().split()[0])<total
 goto('/amy/6/?at=L163')
 page.locator('#compare').wait_for()
 if page.locator('#compare').get_attribute('aria-pressed')!='true':page.locator('#compare').click()
 page.locator('.altText').first.wait_for(state="attached");assert page.locator('.altText').count()>0
 assert not errs,errs
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.getenv('CHROME_PATH') or ('/tmp/chromium' if Path('/tmp/chromium').is_file() else None),args=['--no-sandbox'])
 for width in [1280,390]:
  page=b.new_page(viewport={'width':width,'height':844})
  page.route('**/*',local);page.on('pageerror',lambda e:errs.append(str(e)));page.set_default_timeout(8000)
  for pre in ['','/en']:
   print(width,pre,flush=True);run(page,pre)
  page.close()
 b.close()
print('OK',errs)
