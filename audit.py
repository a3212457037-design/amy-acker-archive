from pathlib import Path
from urllib.parse import urlsplit
from html import unescape
import re,collections
base=Path('site')
files={};bad=collections.Counter();frags=collections.Counter()
for f in base.rglob('index.html'):
 if 'page' in f.parts:continue
 s=f.read_text();path='/'+f.relative_to(base).as_posix()[:-10]
 files[path]=set()
 for raw in re.findall(r'<a [^>]*?href="([^"]+)"',s):
  url=urlsplit(unescape(raw))
  if url.netloc:continue
  if url.fragment and url.fragment!='page-top' and not url.fragment.startswith('L'):frags[raw]+=1
  if url.path.startswith('/'):
   files[path].add(url.path)
   if not any((root/url.path[1:]/'index.html').exists() for root in [base,Path('orig')]):bad[raw]+=1
seen={'/'}
for _ in range(12):seen|=set().union(*(files.get(k,set()) for k in seen))
print(len(files),'unreachable',len(set(files)-seen),sorted(set(files)-seen)[:10],'missing',bad.most_common(12),'fragments',frags.most_common(9))
