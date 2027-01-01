"""Release checks for hidden homepage credits, icons and static caption links."""
from pathlib import Path
import re
from edition_r10 import DEDICATION, ICONS

site = Path('site')
links = 0
targets = set()
for language in ('', 'en'):
    root = site / language
    home = (root / 'index.html').read_text(encoding='utf-8')
    assert home.count(DEDICATION) == 1 and '<head>' + DEDICATION in home
    assert ICONS in home and 'href="/favicon.svg"' in home
    assert 'Built by ChatGPT' not in home.split('</head>')[1]
    assert DEDICATION not in (root / 'amy/index.html').read_text(encoding='utf-8')
    for page in (root / 'item').glob('*/index.html'):
        text = page.read_text(encoding='utf-8')
        assert '<div class="meta"></div>' not in text, page
        for number, anchor in re.findall(r'href="/(?:en/)?captions/(?:\?page=(\d+))?#(cue-\d+)"', text):
            index = root / 'captions'
            if number:
                index = index / 'page' / number
            assert f'id="{anchor}"' in (index / 'index.html').read_text(encoding='utf-8'), (page, anchor)
            links += 1
            targets.add((language, anchor))
assert links and ('en', 'cue-125') in targets and ('', 'cue-125') in targets
assert 'Runtime &amp; captions' in (site / 'en/item/1/index.html').read_text(encoding='utf-8')
print(f'Bilingual homepage and metadata OK, {links} caption links verified.')
