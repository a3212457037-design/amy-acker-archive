"""Run against the local build only: python search_tests.py [390 1280]."""
import json
import os
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

HOST = 'https://amy.19761205.best'
TITLE = 'The Lost Boys'


def run(page, prefix):
    errors = []

    def local(route):
        request = route.request
        url = urlsplit(request.url)
        if url.netloc != urlsplit(HOST).netloc or request.resource_type == 'image':
            return route.abort()
        key = url.path.lstrip('/')
        if not key or key.endswith('/'):
            key += 'index.html'
        path = Path('site') / key
        if not path.is_file():
            path = Path('orig') / key
        if not path.is_file():
            errors.append(str(path))
            return route.abort()
        return route.fulfill(path=path)

    page.route('**/*', local)
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.set_default_timeout(20000)

    def go(path):
        page.goto(HOST + prefix + path)
        page.wait_for_function("!document.querySelector('main[aria-busy]')")

    def total():
        page.wait_for_function(r"/^\d/.test(document.querySelector('#counts,.vcount')?.textContent)")
        value = page.locator('#counts,.vcount').first.text_content()
        return int(re.match(r'\d+', value)[0])

    def query(value):
        page.fill('#q', value)
        return total()

    def links():
        return page.locator('#hits a.match,#hits .chapter').evaluate_all("a=>a.map(x=>x.getAttribute('href'))")

    def equivalents(*queries):
        snapshots = [(query(q), links()) for q in queries]
        assert snapshots[0][0] > 0 and all(v == snapshots[0] for v in snapshots), (queries, snapshots)
        return snapshots[0][0]

    # Enter through the reported deep link, then exercise the actual shortcut.
    go('/search/?p=amy&scope=profiles&q=The+Lost+Boys')
    assert total() == 0 and not links()
    assert query('boyshot') == 0
    assert query('boys') and all('/amy/32/' not in h for h in links())
    assert query('The Unbreakable Boy') and any('/amy/32/' in h for h in links())
    assert query('压根没想到') and prefix + '/amy/6/?at=L163' in links()
    root_count = query('Root')
    combined = equivalents('Root Shaw', 'Shaw  ROOT')
    assert combined < root_count and any('/amy/6/' in h for h in links())
    equivalents('疑犯追踪', 'POI', 'Person of Interest', 'P.O.I.')
    equivalents('大提琴', 'Cello')
    equivalents('上海', 'Shanghai')
    equivalents('神盾局特工', 'Agents of S.H.I.E.L.D.')
    equivalents('天赋异禀', 'The Gifted')
    equivalents('无事生非', 'Much Ado About Nothing')
    page.click(f'button[data-q="{TITLE}"]')
    assert total() == 0
    page.select_option('#p', 'james')
    james = equivalents(TITLE, '《THE  Lost Boys》')
    assert links() and all(h.startswith(prefix + '/james/') for h in links())
    assert any('/james/8/' in h for h in links())
    assert query('James The Lost Boys') == james
    page.select_option('#scope', 'cards')
    james_cards = total()
    assert james_cards and links() and all('/item/' in h for h in links())
    assert all('James' in label for label in page.locator('#hits .match .dim').all_text_contents())
    page.select_option('#p', 'amy')
    assert total() == 0
    amy_cards = equivalents('POI', '疑犯追踪', 'Person of Interest')
    assert prefix + '/item/18/' in links()
    assert all('Amy' in label for label in page.locator('#hits .match .dim').all_text_contents())
    page.select_option('#p', '')
    page.select_option('#scope', '')
    assert query('Root Shaw') and '/item/' in links()[0]
    assert query('boyshot') == 0

    for who in ['amy', 'james']:
        go('/' + who + '/')
        page.fill('#term', TITLE)
        page.wait_for_function("!document.querySelector('#hits[aria-busy]')")
        assert bool(links()) == (who == 'james')
        page.fill('#term', 'boyshot')
        assert not links(), (who, page.url, page.locator('#term').input_value(), links()[:4], errors)
        page.fill('#term', 'Root')
        assert links() and all(h.startswith(prefix + '/' + who + '/') for h in links())
        if who == 'amy':
            page.fill('#term', 'Root Shaw')
            assert prefix + '/amy/6/' in links()
            page.fill('#term', '压根没想到')
            assert prefix + '/amy/6/' in links()

    for path in ['/all-interviews/', '/videos/', '/captions/']:
        go(path)
        page.select_option('#p', 'amy')
        assert query('boyshot') == 0
        equivalents('POI', '疑犯追踪', 'Person of Interest')
        assert query('Root Shaw')
        if path == '/captions/':
            query(TITLE)
        else:
            page.click(f'button[data-q="{TITLE}"]')
        assert total() == 0
        page.select_option('#p', 'james')
        assert total() > 0

    # Synthetic text exists only in this browser. A real "Boys" in another
    # paragraph must not turn a bare "The Lost" into the recommended title.
    injected = []

    def boundary_fixture(route):
        path = Path('site') / urlsplit(route.request.url).path.lstrip('/')
        rows = json.loads(path.read_text())
        for row in rows:
            if row[1] == 'amy-32':
                row[2] += '<div id="L98761"><p>The Lost</p></div><div id="L98762"><p>Boys</p></div>'
                injected.append(row[0])
        route.fulfill(json=rows)

    page.route('**/assets/text.*.json', boundary_fixture)
    go('/search/?p=amy&scope=profiles&q=The+Lost+Boys')
    assert total() == 0 and set(injected) == {'zh', 'en'}
    assert query('boys') and prefix + '/amy/32/?at=L98762' in links()
    assert not errors, errors
    print(prefix or '/zh', 'Amy Lost Boys 0, James', james, 'profiles,', james_cards,
          'cards, Amy POI', amy_cards, 'cards, Root Shaw', combined, 'Amy profiles. OK', flush=True)


if __name__ == '__main__':
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=os.getenv('CHROME_PATH') or ('/tmp/chromium' if Path('/tmp/chromium').is_file() else None),
            args=['--no-sandbox'])
        for width in map(int, sys.argv[1:] or ['1280', '390']):
            for lang in ['', '/en']:
                tab = browser.new_page(viewport={'width': width, 'height': 844}, service_workers='block')
                print(width, end=' ', flush=True)
                run(tab, lang)
                tab.close()
        browser.close()
