"""Apply the shared navigation and footer after converting archive URLs."""
import re


def visual_shell(s, pre):
    menu, footer_label, search, top = (
        ('Open menu', 'Footer navigation', 'Search', 'Back to top') if pre else
        ('打开菜单', '页脚导航', '搜索', '返回顶部')
    )
    nav = re.search(r'<nav ([^>]*)>(.*?)</nav>', s, re.S)
    foot = re.search(r'<footer><div class="wrap row">(<a [^>]*class="brand">.*?</a>)(<span>.*?</span>)(<a .*?</a>)</div></footer>', s, re.S)
    assert nav and foot, 'Archive shell changed'
    links = nav[2]
    assert links.count('<a ') == 7 and f'data-route="#people" href="{pre}/amy/"' in links
    toggle = (
        f'<button type="button" id="menu-toggle" aria-controls="site-nav" aria-label="{menu}" '
        'aria-expanded="false" hidden><svg viewBox="0 0 24 24" aria-hidden="true">'
        '<path d="M3 5h18M3 12h18M3 19h18"/><path d="M5 5l14 14M5 19 19 5"/></svg></button>'
    )
    footer = (
        '<footer class="archive-footer"><div class="wrap"><div class="foot-head">'
        + foot[1] + f'<a class="to-top" href="#page-top">{top}'
        '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 20V4m-7 7 7-7 7 7"/></svg></a></div>'
        f'<div role="navigation" aria-label="{footer_label}" class="foot-links">{links}'
        f'<a href="{pre}/search/">{search}</a></div>'
        f'<div class="foot-info">{foot[2]}{foot[3]}</div></div></footer>'
    )
    s = s[:foot.start()] + footer + s[foot.end():]
    s = s[:nav.start()] + toggle + f'<nav id="site-nav" {nav[1]}>{links}</nav>' + s[nav.end():]
    return s.replace('<body>', '<body id="page-top">', 1)
