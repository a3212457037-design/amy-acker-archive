"""Snapshot the public unfiltered result sets. The public URL stays ?page=n."""
from pathlib import Path
import json,sys,re,html,os,shutil
from urllib.parse import urlsplit
sys.argv.append('snap')
exec(Path('test.py').read_text().split('def check(')[0])
base=Path('site')
keys=['all-interviews','chronology','videos','library','captions','interviews','james-interviews','timeline','james-timeline','interviews-angel','interviews-poi','interviews-other']
maxima={}
def maincontent(s,body):
 return s[:s.index('<main id="main">')]+'<main id="main">'+body+s[s.index('</main>'):]
def gotos(s,pre,path,n):
 a=path+'?page='+str(n);other='' if pre else '/en'
 # Change the head and language switch, not the navigation or filters.
 s=s.replace(host+'/en'+path+'"',host+'/en'+a+'"').replace(host+path+'"',host+a+'"')
 s=s.replace('id="language" href="'+other+path+'"','id="language" href="'+other+a+'"')
 tag=' · Page '+str(n) if pre else ' · 第 '+str(n)+' 页'
 s=re.sub(r'<title>(.*?)</title>',lambda m:'<title>'+m[1]+tag+'</title>',s)
 s=re.sub(r'(<meta property="og:title" content="[^"]*)"',lambda m:m[1]+tag+'"',s)
 return s
def save_page(key,pre,rows):
 path='/'+key+'/' if key else '/'
 template=base/(pre+path).lstrip('/')/'index.html'
 s=template.read_text()
 for n,body in enumerate(rows,1):
  f=template
  if n>1:
   f=template.parent/'page'/str(n)/'index.html'
   f.parent.mkdir(exist_ok=True,parents=True)
  elif key in keys and key not in ['all-interviews','chronology','videos']:
   # Previously available plain HTML indexes are still usable without JS.
   old=s.split('<main id="main">',1)[1].split('</main>',1)[0]
   links=re.findall(r'<a class="listing" href="([^"]*)"><h3>(.*?)</h3>',old)
   if links:
    title=('All entries' if pre else '全部条目')+' · '+str(len(links))
    body+='<div class="wrap card-index"><details class="archive-text"><summary>'+title+'</summary><ol>'+''.join('<li><a href="'+u+'">'+t+'</a></li>' for u,t in links)+'</ol></details></div>'
  if not key:
   # Keep direct navigation even before JS enables the profile switch.
   body=re.sub(r'<button data-choice="(amy|james)"[^>]*>(.*?)</button>',lambda m:'<a href="'+pre+'/'+m[1]+'/">'+m[2]+'</a>',body)
  f.write_text(maincontent(gotos(s,pre,path,n) if n>1 else s,body))
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.getenv('CHROME_PATH') or ('/tmp/chromium' if Path('/tmp/chromium').is_file() else None),args=['--no-sandbox'])
 page=b.new_page(viewport={'width':1280,'height':850})
 page.route('**/*',local);page.on('pageerror',lambda e:errs.append(str(e)))
 for pre in ['','/en']:
  page.goto(host+pre+'/')
  for key in ['', 'documents']+keys:
   path=pre+('/'+key+'/' if key else '/')
   rows=page.evaluate("""async path=>{
    history.replaceState(null,'',path);dispatchEvent(new PopStateEvent('popstate'));
    if(document.querySelector('main[aria-busy]'))await new Promise((ok,fail)=>{
     const stop=setTimeout(()=>fail(Error('payload timeout')),12000);
     const observer=new MutationObserver(()=>{if(!document.querySelector('main[aria-busy]')){clearTimeout(stop);observer.disconnect();ok()}});
     observer.observe(document.querySelector('main'),{attributes:true})
    });
    const rows=[];
    for(let n=1;n<=100;n++){
     await Promise.resolve();
     if(location.pathname+location.search!==path+(n>1?'?page='+n:'')||document.querySelector('link[rel=canonical]').href!==location.href)throw Error('bad canonical '+location.href);
     const main=document.querySelector('main');
     if(!main.querySelector('h1')||main.querySelector('a[href^="#"]'))throw Error('bad main '+path);
     rows.push(main.innerHTML);
     const next=main.querySelector('a#next');if(!next)return rows;
     next.click()
    }
    throw Error('pager loop')
   }""",path)
   assert not errs,errs[:2]
   if key in keys:assert maxima.setdefault(key,len(rows))==len(rows)
   save_page(key,pre,rows)
   print(path,len(rows),flush=True)
 b.close()
worker=Path('worker-template.js').read_text().replace('__PAGE_LIMITS__',json.dumps(maxima,separators=(',',':')))
Path('_worker.js').write_text(worker)
print('All public pages',sum(maxima.values())*2,'extra files',sum(x-1 for x in maxima.values())*2)
