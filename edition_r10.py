"""Apply the published R10 edits on top of the R8 bilingual archive."""
import json
from pathlib import Path

DATA = Path(__file__).with_name('r10')
DEDICATION = """<!--
    For Amy.
    Built by ChatGPT & Gemini.
-->"""
ICONS = ('<link rel="icon" href="/favicon.ico" type="image/x-icon" sizes="16x16 32x32 48x48 64x64">'
         '<link rel="icon" href="/favicon-96x96.png" type="image/png" sizes="96x96">')


def read(name):
    return json.loads((DATA / (name + '.json')).read_text(encoding='utf-8'))


def edit_content(pack):
    for lang in ('zh', 'en'):
        data = pack[lang]
        for section, field in [('art', 'slug'), ('cards', 'rid'), ('videos', 'id'), ('cap', 'id')]:
            rows = data[section]
            records = rows if isinstance(rows, dict) else {str(r[field]): r for r in rows}
            for key, updates in read(lang + '-' + section).items():
                row = records[key]
                if '_lines' in updates:
                    lines = row['html'].split('\n')
                    for start, stop, new_lines in reversed(updates.pop('_lines')):
                        lines[start:stop] = new_lines
                    row['html'] = '\n'.join(lines)
                row.update(updates)
        if lang == 'en':
            for key, updates in read('en-copy').items():
                if key != 'routeInfo':
                    data[key].update(updates)


def edit_reader(lang, source):
    patch = read('reader')
    for old, new in patch['shared'] + patch[lang]:
        if source.count(old) != 1:
            raise ValueError(f'Unexpected {lang} reader source near {old[:60]}')
        source = source.replace(old, new)
    return source


def homepage(source):
    return source.replace('<head>', '<head>' + DEDICATION, 1).replace(
        '<link rel="icon" type="image/svg+xml"', ICONS + '<link rel="icon" type="image/svg+xml"', 1)


def caption_links(data, rid, prefix):
    from html import escape
    links = []
    for entry in data['cap']:
        if entry.get('rid') != rid:
            continue
        number = entry['ordinal']
        page = (number - 1) // 12 + 1
        query = f'?page={page}' if page != 1 else ''
        url = f'{prefix}/captions/{query}#cue-{number}'
        links.append(f'<a href="{url}">{escape(entry["linkLabel"])}</a>')
    if not links:
        return ''
    heading = 'Captions &amp; Speakers' if prefix else '字幕与说话人'
    return f'<h2>{heading}</h2><div class="tabs">{"".join(links)}</div>'


def static_page(source, key, data, prefix, fix):
    import re
    from html import escape
    if prefix:
        source = source.replace('Carpinello　·　Unofficial archive', 'Carpinello · Unofficial archive')
        route = '/' if key == 'home' else '/' + key + '/'
        meta = read('en-copy')['routeInfo'].get(route)
        if key == 'search':
            meta = data['memo'][key][0] + ' · A&J Archive', data['memo'][key][1]
            source = re.sub(r'(<p class="deck intro">).*?</p>', lambda m: m[1] + escape(meta[1]) + '</p>', source)
            def listing(m):
                title, desc = data['memo'][m[2]]
                return m[1] + escape(title) + '</h3><p>' + escape(desc) + '</p>'
            source = re.sub(r'(<a class="listing" href="/en/([a-z-]+)/"><h3>).*?</h3><p>.*?</p>', listing, source)
        if meta:
            title, description = map(escape, meta)
            source = re.sub('<title>.*?</title>', lambda _: '<title>' + title + '</title>', source)
            for prop, value in [('name="description"', description), ('property="og:title"', title),
                                ('property="og:description"', description)]:
                source = re.sub('(<meta ' + prop + ' content=")[^"]*"', lambda m: m[1] + value + '"', source)
    articles = [a for a in data['art'] if a['p'] == key]
    if articles:
        if key in ('amy', 'james'):
            parts = []
            for a in articles:
                n = a['n']
                heading = f'<h2><a class="quiet" href="{prefix}/{key}/{n}/">{n}. {escape(a["title"])}</a></h2>'
                parts.append(heading + '<article>' + fix(a['html'], prefix) + '</article>')
            source = source[:source.index('<h2>', source.index('<main '))] + ''.join(parts) + source[source.rindex('</article>')+10:]
        elif len(articles) == 1:
            a = articles[0]
            body = '<h1 class="big">' + escape(a['title']) + '</h1><div class="prose"><article>' + fix(a['html'], prefix)
            source = source[:source.index('<h1 class="big">')] + body + source[source.rindex('</article>'):]
    if '<a class="listing"' in source:
        names = {f'{prefix}/item/{c["rid"]}/': c['title'] for c in data['cards']}
        names.update({f'{prefix}/captions/?id={c["id"]}': c['name'] for c in data['cap']})
        def name(m):
            return m[1]+escape(names[m[2]])+'</h3>' if m[2] in names else m[0]
        source = re.sub(r'(<a class="listing" href="([^"]*)"><h3>).*?</h3>', name, source)
    return source


if __name__ == '__main__':
    from lean import edit_cards
    path = Path('pack.json')
    pack = json.loads(path.read_text(encoding='utf-8'))
    edit_cards(pack)
    edit_content(pack)
    path.write_text(json.dumps(pack, ensure_ascii=False), encoding='utf-8')
