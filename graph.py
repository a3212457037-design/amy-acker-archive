import sys,json,xml.etree.ElementTree as ET,collections
sys.argv.append('local')
exec(open('test.py').read().split('def check(')[0])
urls=[i[0].text[len(host):] for i in ET.parse('site/sitemap.xml').getroot()]
result={}
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.getenv('CHROME_PATH') or ('/tmp/chromium' if Path('/tmp/chromium').is_file() else None),args=['--no-sandbox'])
 page=b.new_page(viewport={'width':390,'height':844})
 page.route('**/*',local);page.on('pageerror',lambda e:errs.append(str(e)))
 for pre in ('','/en'):
  page.goto(host+pre+'/')
  sources=[p for p in urls if p.startswith('/en/')==bool(pre)]
  for i in range(0,len(sources),32):
   batch=sources[i:i+32]
   data=page.evaluate('''async urls=>{
    const out={};
    for (let p of urls) {
      history.replaceState(null,'',p);window.dispatchEvent(new PopStateEvent('popstate'));await Promise.resolve();while(document.querySelector('main[aria-busy]'))await new Promise(r=>setTimeout(r,12));
      const links=[...document.links].filter(a=>a.hostname===location.hostname);
      const local=[...new Set(links.map(a=>a.pathname))];
      const direct=links.filter(a=>a.search.includes('at=')).map(a=>[a.pathname,new URL(a.href).searchParams.get('at')]);
      const width=document.body.scrollWidth-innerWidth,lang=document.querySelector('#language').pathname;
      const title=document.querySelector('main h1')?.textContent?.slice(0,50);
      const cc=document.querySelector('link[rel=canonical]').href;
      out[p]=[local,direct,width,lang,title,cc,links.filter(a=>a.hash).length];
    } return out}''',batch)
   result.update(data)
   if errs:print('errors',p if False else batch[0],errs[:2],flush=True)
   if i%160==0:print(pre,i,flush=True)
 b.close()

seen={'/'};urls=set(urls)
for _ in range(25):
 seen|=set(v for k in list(seen) if k in result for v in result[k][0])&urls
bad=[(k,r[2],r[3],r[4],r[5],r[6]) for k,r in result.items() if r[2]>1 or r[3]!=(k[3:] if k.startswith('/en/') else '/en'+k) or not r[4] or r[5]!=host+k or r[6]]
print('missing',len(urls-seen),collections.Counter(k.replace('/en/','/').split('/')[1] for k in urls-seen),'bad',len(bad),bad[:8],'js',len(errs))

assert not (urls-seen or bad or errs)
