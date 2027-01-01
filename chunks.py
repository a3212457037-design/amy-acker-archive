import re,json,html
titles={'journal': ['专题', 'Features'], 'photos': ['影像', 'Photos'], 'videos': ['视频目录', 'Videos'], 'credits': ['关于本站', 'About the archive'], 'notes': ['资料来源与说明', 'Source notes'], 'all-interviews': ['访谈库', 'Interviews'], 'chronology': ['时间线', 'Timeline']}
descriptions={'journal': ['从角色、作品与访谈出发，阅读 Amy Acker 和 James Carpinello 的精选专题。', 'Read selected features on Amy Acker and James Carpinello, their roles, projects and interviews.'], 'photos': ['浏览 Amy Acker 与 James Carpinello 的影像资料。', 'Browse photographs of Amy Acker and James Carpinello.'], 'videos': ['按人物、平台和关键词查找访谈视频与出处。', 'Find interview videos and their sources by person, platform or keyword.'], 'credits': ['了解档案的内容范围、整理方式与资料来源。', 'Learn about the archive, its scope, editorial approach and sources.'], 'notes': ['查看档案的资料出处、整理说明与待补细节。', 'Review the sources used in the archive and records awaiting verification.'], 'all-interviews': ['按人物、作品、年份或关键词查找 Amy Acker 与 James Carpinello 的访谈、视频和原始出处。', 'Find Amy Acker and James Carpinello interviews, videos and original sources by person, title, year or keyword.'], 'chronology': ['按时间查看 Amy Acker 与 James Carpinello 的访谈、作品及公开活动。', 'Explore interviews, projects and appearances by Amy Acker and James Carpinello in chronological order.']}
def prepare(p,root,asset,rewrite,copyJS):
 def encode(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'))
 tags={}
 for f in (root/'assets').glob('data.*.js'):
  if '.art.push(' in f.read_text()[:60]: tags['/assets/'+f.name]=''
 assert len(tags)==10
 groups={};links={}
 for lang in ('zh','en'):
  for a in p[lang]['art']:
   k=a['p']
   if k in ('amy','james'):k+=str((a['n']-1)//50)
   elif len(a['html'].encode())<90000:k='features'
   else:k+='-'+lang
   groups.setdefault(k,[]).append([lang,a['slug'],a['html']])
 for entries in groups.values():
  path=asset('text',encode(entries),'json')
  for lang,slug,_ in entries:links[lang,slug]=path
 output=''
 for lang in ('zh','en'):
  meta=[]
  for a in p[lang]['art']:
   rec={k:v for k,v in a.items() if k!='html'}
   rec['bodyURL']=links[lang,a['slug']]
   meta.append(rec)
  info={}
  for k in p['shared']['routes']:
   path='/' if k=='home' else '/'+k+'/'
   s=rewrite((root/('en' if lang=='en' else '')/path[1:]/'index.html').read_text())
   info[path]=[html.unescape(re.search('<title>(.*?)</title>',s)[1]),html.unescape(re.search('<meta name="description" content="([^"]*)"',s)[1])]
  for key in titles:info['/'+key+'/']=[titles[key][lang=='en']+' · A&J Archive',descriptions[key][lang=='en']]
  if lang=='en':
   from edition_r10 import read
   info.update(read('en-copy')['routeInfo'])
   info['/search/'][1] = p[lang]['memo']['search'][1]
  output+='ARCHIVE_PACK.'+lang+'.art='+encode(meta)+';\nARCHIVE_PACK.'+lang+'.routeInfo='+encode(info)+';\n'
 return tags,asset('sections',output+copyJS,'js')
