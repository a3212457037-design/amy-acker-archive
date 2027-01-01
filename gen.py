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
 if rel=='/favicon.ico':continue # binary handled by release packer
 files.append((rel,p))
errors=[];site='https://amy.19761205.best'
for u in ET.parse(root/'sitemap.xml').getroot():
 url=u[0].text;path=url[len(site):];s=(root/path[1:]/'index.html').read_text()
 if f'rel="canonical" href="{url}"' not in s or 'noindex' in s or '<main id="main"></main>' in s or any(('hreflang="'+item.attrib['hreflang']+'" href="'+item.attrib['href']+'"') not in s for item in u[1:]):errors.append(url)
print('errors',len(errors),errors[:3]);assert not errors
make(files,'batches')
ico = Path("site/favicon.ico").read_bytes()
icon_hash = blake3.blake3(base64.b64encode(ico)+b"ico").hexdigest()[:32]
manifest = Path("batches/manifest.json")
bundle=json.loads(manifest.read_text())
bundle["/favicon.ico"]=icon_hash
manifest.write_text(json.dumps(bundle,separators=(',',':')))
Path("batches/icon.json").write_text(json.dumps(dict(key=icon_hash,value=base64.b64encode(ico).decode(),metadata=dict(contentType='image/x-icon'),base64=True)))
