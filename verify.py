import subprocess,sys,concurrent.futures as cf,re
from pathlib import Path
import xml.etree.ElementTree as E
host=sys.argv[1].strip('/')
def check(path):
 c=subprocess.run(['curl','-isS','--retry','1','--max-time','18',host+path],capture_output=True)
 raw=c.stdout;heads,data=raw.rsplit(b'\r\n\r\n',1) if b'\r\n\r\n' in raw else (raw,b'')
 code=re.findall(br'HTTP/\S+ (\d+)',heads)
 f=Path('site'+path+('index.html' if path.endswith('/') else ''))
 eq= f.read_bytes()==data if f.exists() else None
 print(path,code[-1:] or c.returncode,len(data),eq,'noindex' if b'x-robots-tag: noindex' in heads.lower() else '-',flush=True)
 if path=='/sitemap.xml' and eq:print('XML size',len(E.fromstring(data)),flush=True)
paths=['/','/en/','/amy/6/','/en/amy/6/','/amy/','/en/james/109/','/item/145/','/all-interviews/','/sitemap.xml','/robots.txt','/googlebcded55ca2881030.html','/journal/','/photos/','/library/','/media/ebe57d1836eb31a76ef1d26c.jpg']+re.findall(r'(/assets/(?:reader|layout)[^"]+)',Path('site/index.html').read_text())
with cf.ThreadPoolExecutor(5) as t:list(t.map(check,paths))
