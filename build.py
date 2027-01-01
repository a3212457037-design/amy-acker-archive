from pathlib import Path
import json,re,html,hashlib,os,shutil
from batch import make
root=Path('snap/input');dest=Path('site')
dest.mkdir(exist_ok=True)
p=json.load(open('pack.json'))
def asset(name,content,ext):
 rel='/assets/'+name+'.'+hashlib.sha256(content.encode()).hexdigest()[:12]+'.'+ext
 f=dest/rel[1:];f.parent.mkdir(exist_ok=True);f.write_text(content)
 return rel
from chunks import prepare,titles,descriptions
from editorial import edit,editorial_reader
from visual_r2 import visual_shell
from media_r2 import patch_media
from search_patch import patch_search
from lean import make_scripts
import edition_r10 as edition
core,full,lite=make_scripts(p,root,dest,asset)
rewrite,copyJS=edit(p)
for folder in ('','en'):
 (dest/folder).mkdir(exist_ok=True,parents=True)
 llms=Path('r10/en-llms.txt') if folder else root/'llms.txt'
 (dest/folder/'llms.txt').write_text(rewrite(llms.read_text()))
articleTags,sections=prepare(p,root,asset,rewrite,copyJS)
r=next((root/'assets').glob('reader.*.js')).read_text()
def swap(a,b):
 global r
 assert r.count(a)==2,(a,r.count(a))
 r=r.replace(a,b)
swap("const rootPrefix=DOC.dataset.root||'./';","const rootPrefix='/';")
swap("if(anchor)anchor.href=altUrl()","if(anchor)anchor.href=destination(namesForSwitch(route,params),!EN)||altUrl()")
swap("history.replaceState(null,'','#'+route+(params.size?'?'+params:''))","history.replaceState(null,'',destination(route+'?'+params))")
r,n=re.subn(r' let hash=location.hash.slice\(1\);.*? const \[path,',""" let hash=stateFromUrl();
 const [path,""",r,flags=re.S);assert n==2
r,n=re.subn(r";if\(!location.hash&&document.querySelector\('meta.*?\.content\n",";updatePage(key,v)\n",r);assert n==2
swap("if(route==='find')$('#q').focus();else location.hash='find'",
     "if(route!=='find')follow(destination('find'));else if(!m.hasAttribute('aria-busy'))(m.querySelector('#q')||m.querySelector('#load-error button'))?.focus()")
swap("remember('t',b.dataset.topic);people(active);", "remember('t',b.dataset.topic===ui('全部章节','All sections')?'':b.dataset.topic);people(active);")
swap("function render(){","function renderNow(){")
swap("function find(){","function find(){let searchTicket=0;")
swap("function paint(){\n const query=", "function paint(){\n searchTicket++;const query=")
swap(" const result=[],isIdx=",Path('search-load.js').read_text()+" const result=[],isIdx=")
swap("paginate(results,x=>card(x,time,rec))","paginate(results,x=>card(x,time,rec));cardIndex()")
swap("if(document.getElementById('language'))syncPosition()","if(document.getElementById('language'))syncPosition();syncMetadata()")
# Replace the same position-selection block in both original readers.
start=r.index("  const y=document.querySelector('header').getBoundingClientRect().bottom+4;")
end=r.index("\n }\n if(route==='home'",start)
swap(r[start:end],"""  const line=readingLine();
  if(line)copy.set('at',line.id);
  else if(scrollY<=125)copy.delete('at')""")
swap("function namesForSwitch(route,params){",Path('reading-position.js').read_text()+"function namesForSwitch(route,params){")
swap("const span=timecode(a)+'–'+timecode(b);", """const precise=Math.floor(a)===Math.floor(b);
  const stamp=t=>timecode(t)+(precise?(t%1).toFixed(2).slice(1):'');
  const span=stamp(a)+'–'+stamp(b);""")
swap(" if(route.startsWith('read/')){"," if(route.startsWith('read/')&&!document.querySelector('main[aria-busy]')){")
swap("Number(params.get('page'))","parseInt(params.get('page'),10)")
r,n=re.subn(r" [^\n]*?innerHTML=maxPage>1.*?\n if\(maxPage>1\).*", " $('.pager').innerHTML=pagerMarkup(pg,maxPage);",r);assert n==2
r,n=re.subn(r" const pager=.+?pager.innerHTML=pages>1.*?\n if\(pages>1\).*", " $('.pager').innerHTML=pagerMarkup(pg,pages);",r);assert n==2
r=editorial_reader(patch_media(patch_search(r)))
swap("window.scrollTo(0,0);document.title='Amy Acker & James Carpinello · A&J Archive';","window.scrollTo(0,0);")
swap("$('.hero').innerHTML=hero();syncPosition()", "$('.hero').innerHTML=hero();syncPerson();syncPosition()")
swap('requestAnimationFrame(()=>focusLine(pos))','requestAnimationFrame(()=>{if(route==="read/"+slug)focusLine(pos)})')
swap("""for(const link of document.querySelectorAll('header a[data-route]'))link.setAttribute('href',link.dataset.route);
addEventListener('hashchange',render);render()""",Path('lazy.js').read_text()+Path('routing.js').read_text().replace('render(history.state)',Path('visual_r2.js').read_text()+'\nrender(history.state)'))
# Share the existing route, error and retry handling with the deferred catalog.
i=r.index('const altCaptionIndex=')
swap(r[i:r.index('const byReporter=',i)],Path('catalog.js').read_text().replace('__CATALOG__',json.dumps(full)))
swap('const V=D.videos;', 'let V=D.videos;')
swap(" const filter=()=>{\n const needle=keys($('#term').value);",Path('filter-load.js').read_text())
swap("const loading=key==='read'&&Object.hasOwn(A,v)?bodies([A[v]]):key==='people'?bodies(D.art.filter(a=>a.p===v)):null;",'const loading=requiredData(key,v,query);')
swap('render(history.state)','adoptStaticText();render(history.state)')
swap("return '<img class=", """return '<img '+(k==='amy'||k==='james'?'':'loading="lazy" decoding="async" ')+'class=""")
# One language-specific implementation per page. Language changes use a new document.
en,zh=r.split('\n}else{\n(()=>{\n"use strict";')
def reader(lang,body):
 boot=Path('startup.js').read_text().replace('__CATALOG__',json.dumps(full)).replace('__LITE__',json.dumps(lite[lang]))
 return asset('reader',edition.edit_reader(lang,boot.replace('__READER__',body)),'js')
readers={'en':reader('en',en[en.index('(()=>{'):]),'zh':reader('zh','(()=>{\n"use strict";'+zh.rstrip()[:-1])}
css=asset('layout', '\n'.join(Path(n).read_text() for n in ['extra.css','media_r2.css','visual_r2.css']),'css')
print(readers,css)
from urllib.parse import urlsplit,parse_qsl,urlencode
origin='https://amy.19761205.best'
routes={r:('/' if k=='home' else '/'+k+'/') for k,r in p['shared']['routes'].items()}
new={'journal':'journal','photos':'photos','videos':'videos','credits':'credits','notes':'notes','all-interviews':'library','chronology':'time'}
routes.update({v:'/'+k+'/' for k,v in new.items()});routes['people']='/amy/'
for a in p['zh']['art']:
 if a['p'] in ['amy','james']:routes['read/'+a['slug']]=f"/{a['p']}/{a['n']}/"
for x in p['zh']['cards']:routes['item/'+str(x['rid'])]=f"/item/{x['rid']}/"
def escape(s):return html.escape(str(s),quote=True)
def fix(s,pre):
 def convert(m):
  raw=html.unescape(m[1]);lead,mark,frag=raw.partition('#')
  if not mark or lead not in ('','/','/en/'):return m[0]
  path,_,q=frag.partition('?')
  # Use the specific work/person URL when applicable.
  z=dict(parse_qsl(q))
  if path in ['library','time'] and z.get('p') in ('amy','james'):
   path+='?p='+z.pop('p')
   if path+'&work='+z.get('work','') in routes:path+='&work='+z.pop('work')
  if path not in routes:return m[0]
  return 'href="'+pre+routes[path]+('?' +escape(urlencode(z)) if z else '')+'"'
 return re.sub('href="([^"]*#[^"]*)"',convert,s)
def shell(s,pre):
 for path in articleTags:s=s.replace('<script defer src="'+path+'"></script>','')
 s=s.replace('<script defer src="/assets/reader.', '<script defer src="'+sections+'"></script><script defer src="/assets/reader.')
 assert sections in s
 lang='en' if pre else 'zh'
 s=re.sub('/assets/reader[.][0-9a-f]+.js',readers[lang],s)
 s=re.sub('/assets/index[.][0-9a-f]+.js',core,s)
 s=re.sub(r'<script defer src="/assets/data[.][0-9a-f]+.js"></script>','',s)
 s=s.replace('<script defer src="'+sections+'">','<!--CATALOG--><script defer src="'+sections+'">')
 s=s.replace('</head>','<link rel="stylesheet" href="'+css+'"><link rel="icon" type="image/svg+xml" href="/favicon.svg"></head>')
 s=re.sub('data-root="[^"]+"','data-root="/"',s)
 return visual_shell(rewrite(fix(s,pre)),pre)
james_items={f"/item/{x['rid']}/" for x in p['zh']['cards'] if x['person']=='James'}
james_image=p['shared']['pics']['james'].replace('@root/',origin+'/')
def store(page,s):
 local=page[3:] if page.startswith('/en/') else page
 if local.startswith(('/james/','/james-')) or local in james_items:
  s=re.sub(r'(<meta (?:property="og:image"|name="twitter:image") content=")[^"]+',lambda m:m[1]+james_image,s)
  s=re.sub(r'(<a [^>]*data-route="#people"[^>]*href="(?:/en)?/)amy/',r'\1james/',s)
 f=dest/page.lstrip('/')/'index.html';f.parent.mkdir(exist_ok=True,parents=True);f.write_text(s)
def plain(s):return ' '.join(html.unescape(re.sub('<[^>]*>',' ',s)).split())
def fresh(page,title,desc,body,kind):
 url=origin+pre+page
 top=template[:template.index('<main ')]
 top=re.sub('data-page="[^"]+"','data-page="'+kind+'"',top)
 top=top.replace(origin+pre+'/watch-picks/',url).replace(origin+'/en/watch-picks/',origin+'/en'+page).replace(origin+'/watch-picks/',origin+page)
 top=top.replace('href="'+opposite+'/watch-picks/"','href="'+opposite+page+'"')
 title=escape(title)+' · A&amp;J Archive'
 top=re.sub('<title>.*?</title>',lambda m:'<title>'+title+'</title>',top)
 for tag,content in [('name="description"',escape(desc)),('property="og:title"',title),('property="og:description"',escape(desc))]:
  top=re.sub('(<meta '+tag+' content=")[^"]*"',lambda m:m[1]+content+'"',top)
 tail=template[template.index('</main>'):]
 store(pre+page,top+'<main id="main">'+fix(body,pre)+tail)
def linked(page,s):return '<a class="quiet" href="'+pre+page+'">'+escape(s)+'</a>'
def text(a,b):return b if pre else a
for pre in ('','/en'):
 opposite='' if pre else '/en';data=p['en' if pre else 'zh']
 for k in p['shared']['routes']:
  path=pre+('/' if k=='home' else '/'+k+'/');s=shell((root/path[1:]/'index.html').read_text(),pre)
  if k in ('amy','james'):
   s=re.sub(r'<h2>(\d+)[.] (.*?)</h2><article>',lambda m:'<h2>'+linked('/'+k+'/'+m[1]+'/',m[1]+'. '+html.unescape(m[2]))+'</h2><article>',s)
  s=edition.static_page(s,k,data,pre,fix)
  store(path,edition.homepage(s) if k=="home" else s)
 template=(dest/pre.lstrip('/')/'watch-picks/index.html').read_text()
 for a in data['art']:
  who,n=a['p'],a['n']
  if who not in ('amy','james'):continue
  profile='/'+who+'/';page=profile+str(n)+'/';title=a['title'];name='Amy Acker' if who=='amy' else 'James Carpinello'
  body='<div class="wrap preload paper"><div class="readtitle">'+linked(profile,name)+'<h1 class="big">'+escape(title)+'</h1></div><article class="prose">'+a['html']+'</article></div>'
  fresh(page,title,plain(a['html'])[:165],body,who)
 for x in data['cards']:
  rid=x['rid'];url=x['page'];target=x.get('readRoute') or x['route'];slug=p['shared']['ix'].get(target)
  article=linked(routes['read/'+slug]+'?at='+target.split('#')[-1],text('文中位置','Read passage')) if slug else ''
  body='<div class="wrap credits item">'+linked('/all-interviews/',text('访谈库','Interviews'))+'<h1 class="big">'+escape(x['title'])+'</h1><div class="meta">'+escape(x['dateText'] or x['fields'][text('类型','Format')])+'</div><p class="leadCopy">'+escape(x['state'])+'</p>'+article
  if url.startswith(('https://','http://')):body+=' <a href="'+escape(url)+'">'+text('原始来源','Source')+'</a>'
  body+='<dl>'+''.join('<dt>'+escape(k)+'</dt><dd>'+escape(v)+'</dd>' for k,v in x['fields'].items())+'</dl>'+edition.caption_links(data, rid, pre)+'</div>'
  fresh(f'/item/{rid}/',x['title'],x['state'][:175] or x['title'],body,'item')
 for name in new:
  page='/'+name+'/'
  if Path('snap'+pre+page+'body').exists():
   body=Path('snap'+pre+page+'body').read_text()
   title=plain(re.search('<h1[^>]*>(.*?)</h1>',body,re.S)[1])
   assert title==titles[name][bool(pre)],(name,title)
   fresh(page,title,descriptions[name][bool(pre)],body,name)
  else:fresh(page,name,name,'',name)
paths=sorted(set(routes.values())-{'/search/'})
xml=['<?xml version="1.0" encoding="UTF-8"?>','<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
for page in paths:
 for pre in ['','/en']:
  xml.append(f'<url><loc>{origin}{pre}{page}</loc><xhtml:link rel="alternate" hreflang="zh-CN" href="{origin}{page}"/><xhtml:link rel="alternate" hreflang="en" href="{origin}/en{page}"/></url>')
(dest/'sitemap.xml').write_text('\n'.join(xml+['</urlset>']))
for f in dest.rglob('index.html'):
 page='/'+f.relative_to(dest).as_posix()[:-10];lang='en' if page.startswith('/en/') else 'zh'
 key=page.removeprefix('/en/').strip('/').split('/')[0]
 route='item' if key=='item' else p['shared']['routes'].get(key,new.get(key,'')).split('?')[0]
 scripts=list(full.values()) if route in ('library','records','time','captions','find','videos','notes','item') else [lite[lang]]
 s=f.read_text()
 if '<!--CATALOG-->' in s:
  f.write_text(s.replace('<!--CATALOG-->',''.join('<script defer src="'+v+'"></script>' for v in scripts)))
print('sitemap:',len(paths)*2)
