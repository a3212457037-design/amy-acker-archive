from batch import *
from collections import Counter
import re,xml.etree.ElementTree as ET,sys
root=Path("site")
files=[]
shell=(root/'index.html').read_text()
catalog=(root/re.search('src="/(assets/sections[.][^"]+)"',shell)[1]).read_text()
for p in sorted(root.rglob('*')):
 if not p.is_file():continue
 rel='/'+p.relative_to(root).as_posix()
 if rel in ('/favicon.ico', '/favicon-96x96.png'):continue
 # Preserve the deployed text encoding on every platform. The later homepage
 # comment was inserted using LF, while the original release used CRLF.
 if p.suffix in ('.html', '.xml', '.txt', '.js', '.css', '.json'):
  from edition_r10 import DEDICATION
  text=p.read_text(encoding='utf-8').replace('\n','\r\n')
  if rel in ('/index.html','/en/index.html'):
   text=text.replace(DEDICATION.replace('\n','\r\n'),DEDICATION)
  p.write_bytes(text.encode('utf-8'))
 files.append((rel,p))
errors=[];site='https://amy.19761205.best'
for u in ET.parse(root/'sitemap.xml').getroot():
 url=u[0].text;path=url[len(site):];s=(root/path[1:]/'index.html').read_text()
 if f'rel="canonical" href="{url}"' not in s or 'noindex' in s or '<main id="main"></main>' in s or any(('hreflang="'+item.attrib['hreflang']+'" href="'+item.attrib['href']+'"') not in s for item in u[1:]):errors.append(url)
print('errors',len(errors),errors[:3]);assert not errors
make(files,'batches')
manifest = Path("batches/manifest.json")
bundle=json.loads(manifest.read_text())
for name,kind,label in [('favicon.ico','image/x-icon','icon'), ('favicon-96x96.png','image/png','png')]:
 value=base64.b64encode((root/name).read_bytes())
 key=blake3.blake3(value+name.split('.')[-1].encode()).hexdigest()[:32]
 bundle['/'+name]=key
 payload=dict(key=key,value=value.decode(),metadata=dict(contentType=kind),base64=True)
 Path('batches/'+label+'.json').write_text(json.dumps(payload))
manifest.write_text(json.dumps(bundle,separators=(',',':')))
