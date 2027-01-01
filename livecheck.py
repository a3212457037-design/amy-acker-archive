"""Check public responses against the approved build. Read-only GETs."""
import concurrent.futures as cf,re,subprocess,sys
from pathlib import Path
host='https://amy.19761205.best'
links=['/','/en/','/all-interviews/','/en/all-interviews/','/all-interviews/?page=2','/interviews-poi/','/interviews-angel/','/en/interviews-angel/','/item/314/','/en/item/314/','/item/490/','/amy/6/','/en/amy/6/','/search/','/library/','/videos/','/journal/','/sitemap.xml']
links+=['/llms.txt','/en/llms.txt','/documents/','/en/documents/','/en/search/','/james/4/','/en/james/4/','/amy/','/en/amy/','/en/all-interviews/?page=42','/all-interviews/?page=42','/captions/?page=2','/en/captions/?page=33','/videos/?page=2','/en/chronology/?page=3','/interviews-angel/?page=3','/en/interviews-poi/?page=11','/library/?page=2']
links+=re.findall(r'(?:src|href)="(/assets/[^"]+[.](?:js|css))"',Path('site/index.html').read_text())
links+=sorted(set(re.findall(r'"bodyURL":"([^"]+)"',next(Path('site/assets').glob('sections.*.js')).read_text())))
links += ['/favicon.ico','/favicon.svg','/favicon-96x96.png']+[prefix+'/item/'+str(rid)+'/' for prefix in ('','/en') for rid in (231,233,284,443,444)]+['/assets/'+f.name for f in Path('site/assets').glob('*.js')]
links=list(dict.fromkeys(links))
def read(path):
 uri=path.split('?')[0]
 if '?page=' in path:uri+='page/'+path.split('?page=')[1]+'/' 
 file=uri+('index.html' if uri.endswith('/') else '')
 f=Path('site'+file)
 if not f.exists():f=Path('orig'+file)
 p=subprocess.run(['curl','-fsS','--compressed','--retry','1','--max-time','20','-w','%{http_code}',host+path],capture_output=True)
 data,code=p.stdout[:-3],p.stdout[-3:]
 match=data==f.read_bytes()
 if not match or code!=b'200':print('failed',path,code,len(data),p.stderr[:120],flush=True);return False
 return True
with cf.ThreadPoolExecutor(4) as pool:
 results=list(pool.map(read,links))
print(sum(results),'/',len(results),'HTTP 200 with matching bytes')
assert all(results)
