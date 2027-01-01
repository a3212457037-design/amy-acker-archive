"""Small, home-only additions to both language branches of the reader."""


def patch_media(r):
    def change(old, new):
        nonlocal r
        if r.count(old) != 2:
            raise ValueError(f"Unexpected bilingual media template: {old}")
        r = r.replace(old, new)

    # The eight covers are distinct. Use the viewing guide's short labels,
    # keyed by video ID so a reordered list keeps the right attribution.
    change("function viewing(){", """function viewing(){
 const shows={we5aLalAJjY:'Angel',_ySHjq3A05Q:'POI','0IXUG-zTxJs':'POI',
  Mhty7YEwx7w:'Much Ado',CnKQt6Nn9W4:'Nutcracker',KIEPvRkIKmk:'The Gifted',
  '1sJigUPj0M0':ui('现场问答','Live Q&A'),gYjYFTpcIT4:'Live with Lil'};""")
    change('const r=P[k];return `<article>${fig(k,true)}<h3>',
           """const r=P[k],label=[r.year,shows[k]].filter(Boolean).join(' · ');
 return `<article>${fig(k,true)}${label?`<div class="pick-label">${clean(label)}</div>`:''}<h3>""")

    # Plain covers show the verified format, with the same publication
    # metadata as the video entries. No fabricated thumbnails or play icons.
    change("function card(x,time=false,rec=false){",
           """function recentCover(x){
 const format=x.fields?.[ui('类型','Format')]||'';
 const notes=x.fields?.[ui('片长与字幕','Running time and captions')]||'';
 const podcast=/播客|podcast/i.test(format);
 const label=podcast?ui('播客访谈','Podcast'):/文字报道|written report/i.test(notes)?ui('文字报道','Article'):ui('访谈','Interview');
 const icon=podcast?'<rect x="9" y="2" width="6" height="13" rx="3"/><path d="M5 10v2a7 7 0 0 0 14 0v-2M12 19v3M9 22h6"/>':'<rect x="4" y="2.5" width="16" height="19" rx="1"/><path d="M8 7h8M8 11h8M8 15h5"/>';
 return `<div class="recent-cover"><svg viewBox="0 0 24 24" aria-hidden="true">${icon}</svg><span>${label}</span></div>`
}
function card(x,time=false,rec=false,recent=false){""")
    change("recent.map(x=>card(x,false))", "recent.map(x=>card(x,false,false,true))")
    change("+fig(D.byurl[x.page])+'</div>':'';",
           "+fig(D.byurl[x.page])+'</div>':recent?recentCover(x):'';")
    change('class="result ${v?\'rVideo\':\'\'}"',
           'class="result ${v||recent?\'rVideo\':\'\'}"')
    return r
