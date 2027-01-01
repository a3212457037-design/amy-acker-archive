"""Apply the December 24 interview to a fresh copy of the frozen R6 export."""
import json, html, re, shutil
from pathlib import Path

URL = 'https://www.assignmentx.com/2026/hallmark-channel-christmas-movies-actor-writer-amy-acker-on-my-christmas-cowboy-and-return-to-santa-exclusive-interview/'
DATE = '2026-12-24'
CREDIT = 'Abbie Bernstein · Assignment X'
ROOT = Path('snap/input')

def add_entry(p, lang):
    en = lang == 'en'
    def t(zh, eng):
        return eng if en else zh

    data = p[lang]
    articles = {a['slug']: a for a in data['art']}
    assert len(data['cards']) == 499 and 'amy-186' not in articles
    title = t('写完《My Christmas Cowboy》，Amy 却想演 Allison',
              'Why Amy Acker wanted to play Allison in My Christmas Cowboy')
    summary = t('Amy 说，自己写的角色演起来格外难。她还透露她和大学好友为 Wonder 写了十集悬疑喜剧。',
                'Acker explains why playing a character she wrote was so difficult. She also discusses the ten episodes of a comedy murder mystery she wrote with college friends for Wonder.')
    source = f'<a href="{URL}" target="_blank" rel="noopener noreferrer">{CREDIT}</a>'
    parts = [
        t(f'{source}，2026 年 12 月 24 日刊出。以下根据 Zoom 专访的文字报道整理，采访日期未注明。',
          f'{source} published this interview on December 24, 2026. These notes draw on the written account of a Zoom conversation. The interview date was not given.'),
        t('和 Emma Bates 写《My Christmas Cowboy》时，两人把每个角色的台词都演了一遍。Emma 觉得 Meg 说话特别像 Amy。剧本写完，Amy 却有点想演 Allison。这个角色是男主角 Billy 的姐妹，最后由 Sara Canning 饰演。',
          'As Amy Acker and Emma Bates wrote <i>My Christmas Cowboy</i>, they played every part out loud together. Bates could hear Acker’s voice in Meg’s dialogue. By the end, Acker had her eye on another part, Billy’s sister Allison, played by Sara Canning.'),
        t('Amy 原以为演 Meg 会很轻松。她连对手的台词都记得，人物的过去也一清二楚。到了片场，眼前的场景却和脑海里排过无数遍的戏不一样。她得先放下自己的演法，才能接住对手的反应。比起那些离自己很远的角色，Meg 倒让她犯起了嘀咕，自己平常也这么说话吗？',
          'Acker knew Meg’s backstory and even her scene partners’ lines. She thought that would make the part easy. On location she had to let go of the scene she had pictured and respond to what was happening in front of her. Playing someone so close to home also made her wonder whether she really sounded like Meg.'),
        t('<strong>父亲摔倒的那场戏</strong>　剧本里，马场的门突然打开，孩子们尖叫，父亲抓住缰绳爬上围栏，马一动，木桩就断了。剧组没那么多时间拍这一整套动作。成片里，观众看到父亲时，他已经躺在地上了。',
          '<strong>The fall at the ranch</strong>　On the page, a gate swung open, children screamed and Meg’s father grabbed the reins. He climbed the fence and a post snapped as the horse moved. With little time to shoot the sequence, the filmmakers cut to her father already on the ground.'),
        t('<strong>假雪能拍什么</strong>　《Return to Santa》的故事起点来自 Hallmark。一封孩子写给圣诞老人的信迟了三十年才被找到，Amy 和 Emma 得想出他当年许了哪些愿。两人还要考虑夏天怎么拍雪景。假雪看起来很逼真，却没法让演员坐雪橇、堆雪人，原先写好的几场戏只好重想。',
          '<strong>What fake snow can do</strong>　Hallmark brought the writers the premise of <i>Return to Santa</i>. Santa finds a boy’s letter thirty years late. Acker and Bates had to dream up the boy’s wish list. They also had to rethink the winter activities they had written for a shoot with artificial snow. The snow would never hold together for a snowman or carry a sled.'),
        t('<strong>为 Wonder 写了十集</strong>　Amy 说，她和大学好友把一部每集半小时的悬疑喜剧卖给了 Wonder，他们一共写了十集。采访时，她还不知道这部剧能不能拍出来。她也提到正参与一部暂时不能谈的剧，并和 Emma 合写另一部圣诞电影，这次的剧本不是为 Hallmark 写的。报道没有披露这些作品的片名。',
          '<strong>Ten episodes for Wonder</strong>　Acker said she and friends from college had sold Wonder a half-hour comedy murder mystery and written ten episodes. She was still unsure whether it would go into production. She also mentioned working on a show she could not discuss yet and writing another Christmas film with Bates outside Hallmark. She gave no titles.'),
        t('相关资料见<a href="#read/amy-61?at=L3182">第 61 节的联合编剧记录</a>和<a href="#read/amy-185?at=L6564">11 月的 Hallmarkies 访谈</a>。',
          'See also <a href="#read/amy-61?at=L3182">the writing credits in section 61</a> and <a href="#read/amy-185?at=L6564">the November Hallmarkies interview</a>.')
    ]
    body = '<div id="L6576" class="jumpmark"></div>' + ''.join(
        f'<div id="L{6578+i*2}"><p>{part}</p>\n</div>' for i, part in enumerate(parts))
    previous = articles['amy-185']
    chapter = dict(previous, slug='amy-186', n=186, head='L6576', title=title, html=body)
    data['art'].insert(data['art'].index(previous)+1, chapter)
    note61 = t('Amy 在<a href="#read/amy-186?at=L6588">12 月 24 日刊出的专访</a>中亲口提到 Wonder。她和大学好友写了十集，每集半小时，故事围绕一桩谋杀案展开，走的是喜剧路线。她没有说故事发生在哪里，也没有确认开拍。',
               'In an <a href="#read/amy-186?at=L6588">interview published December 24</a>, Acker named Wonder and described the ten half-hour episodes she wrote with college friends as a comedy murder mystery. She did not identify the setting or confirm production.')
    note185 = t('后续见<a href="#read/amy-186?at=L6588">12 月刊出的 Assignment X 专访</a>。Amy 在这次访问中说出了公司的名字 Wonder，也谈到了写完的十集剧本。<a href="#read/amy-61?at=L3182">第 61 节</a>收录了两位合作者的资料。',
                'In <a href="#read/amy-186?at=L6588">Assignment X’s December interview</a>, Acker named the company, Wonder, and said the writers had completed ten episodes. <a href="#read/amy-61?at=L3182">Section 61</a> identifies her collaborators.')
    fields = {t('类型','Format'):t('Zoom 专访文字报道','Written account of a Zoom interview'),
              t('采访与撰文','Interviewer and writer'):'Abbie Bernstein',
              t('作品','Films'):'My Christmas Cowboy · Return to Santa',
              t('日期依据','Dating notes'):t('采用 Assignment X 刊登日期，采访日期未注明。','Assignment X gives the publication date only.'),
              t('片长与字幕','Running time and captions'):t('文字专访','Print interview')}
    card = dict(person='Amy',title='Assignment X · '+title,category='other',page=URL,route='/amy/#L6576',state=summary,
                interviewDate='',publicationDate=DATE,timelineDate=DATE,workName='',key='amy_assignmentx20261224',
                dateText=t('发布日 ','Published ')+DATE,fields=fields,record=True,recDate=DATE,rid=499)
    data['cards'].append(card)
    prefix = '/en' if en else ''
    base = ROOT / prefix.lstrip('/')
    audio = articles['audio-1']
    def audio_row(s):
        row = re.search('<tr id="L390">.*?</tr>',s,re.S)[0]
        old = data['cards'][438]
        for a,b in [('L390','L392'),('2026-11-13',DATE),(old['page'],URL),(old['title'],card['title']),
                    (old['state'],summary),(old['fields'][t('类型','Format')],fields[t('类型','Format')]),
                    (t('文字报道','Written report'),t('文字专访','Print interview')),('#item/438','#item/499'),
                    ('amy-185?at=L6557','amy-186?at=L6576'),('/amy/#L6557','/amy/#L6576')]:
            if a in ('amy-185?at=L6557','/amy/#L6557') and a not in row:continue
            assert a in row,a
            row=row.replace(a,b)
        assert 'L6576' in row and 'L6557' not in row
        return s.replace('</tbody>',row+'\n</tbody>',1).replace('December 1, 2026','December 24, 2026',1).replace('2026 年 12 月 1 日','2026 年 12 月 24 日',1)

    def revise(s):
        old = t('资料更新至 2026 年 12 月 1 日，收录至 11 月的新访谈（第 182—185 节）。','Updated December 1, 2026, with interviews through November (sections 182–185).')
        return s.replace(old,t('资料更新至 2026 年 12 月 24 日，最新访谈见第 186 节。','Updated through December 24, 2026. The latest interview is in section 186.'))

    def update_amy(s):
        s=revise(s)
        for n,marker,line,note in [(61,'<details class="evidence">',3185,note61),(185,None,6575,note185)]:
            a=articles[f'amy-{n}']
            old=a['html']
            add=f'<div id="L{line}"><p>{note}</p>\n</div>'
            new=old.replace(marker,add+marker,1) if marker else old+add
            assert new!=old and old in s
            s=s.replace(old,new)
            a['html']=new
        return s.replace(new+'</article>',new+'</article><h2>186. '+html.escape(title)+'</h2><article>'+body+'</article>')
    articles['amy-1']['html']=revise(articles['amy-1']['html'])
    audio['html']=audio_row(audio['html'])
    for a in [chapter,previous,articles['amy-61'],audio]:
        for id_ in re.findall('id="(L[0-9]+)"',a['html']):
            assert p['shared']['ix'].setdefault('/'+a['p']+'/#'+id_,a['slug'])==a['slug']
    p['shared']['audioMap']['L392']=499
    replacements={}
    for key,before,after in [('home','440','441'),('interviews','440','441'),('interviews-other','274','275'),('library','396','397'),
                             ('audio',t('12 月 1 日','December 1,'),t('12 月 24 日','December 24,'))]:
        old=data['memo'][key][1]
        replacements[old]=data['memo'][key][1]=old.replace(before,after)
    old=data['memo']['amy'][1]
    replacements[old]=data['memo']['amy'][1]=t('从早期舞台到《疑犯追踪》里的 Root，读 Amy Acker 的访谈和漫展问答。第 186 节收录 2026 年 12 月 24 日刊出的 Assignment X 专访。','Follow Amy Acker from the stage to Person of Interest through interviews and convention Q&As. Section 186 covers the December 24, 2026 Assignment X interview.')
    data['intros']['library'][2]=data['intros']['library'][2].replace('396','397')
    for lines in data['home'].values():
        for i,line in enumerate(lines):
            for x,y in [('2026.12.20','2026.12.24'),('440','441'),('396','397'),('185','186'),('274','275'),('7,728','7,729')]:
                line=re.sub(r'(?<!\d)'+re.escape(x)+r'(?!\d)',y,line)
            lines[i]=line
    data['home']['3']=[t('2026 年 12 月 · 专访','December 2026 · Interview'),'## '+title,summary,'Assignment X',t('阅读专访整理','Read interview notes'),'[Assignment X](</amy/#L6576>)']
    for f in [base/'llms.txt']+[base/('' if k=='home' else k)/'index.html' for k in p['shared']['routes']]:
        s=f.read_text()
        for x,y in replacements.items():
            s=s.replace(x,y).replace(html.escape(x),html.escape(y))
        if f.parent==base/'amy':
            s=update_amy(s)
            assert '186. '+title in s
        if f.parent==base/'audio':
            s=audio_row(s)
        if f.parent.name in ('interviews','interviews-other','timeline','library'):
            marker='<a class="listing"'
            assert marker in s
            s=s.replace(marker,f'<a class="listing" href="{prefix}/#item/499"><h3>{card["title"]}</h3><p>{summary}</p></a>'+marker,1)
        if f.name=='llms.txt':
            s+='\n- [Assignment X · '+title+'](https://amy.19761205.best'+prefix+'/amy/186/)\n'
        f.write_text(s)

def apply():
    shutil.copytree('orig',ROOT,dirs_exist_ok=True)
    p=json.loads(Path('pack.json').read_text())
    for lang in ['zh','en']:
        add_entry(p,lang)
    Path('pack.json').write_text(json.dumps(p,ensure_ascii=False))
    core=next((ROOT/'assets').glob('index.*.js'))
    index=json.loads(core.read_text().split('=',1)[1].strip().rstrip(';'))
    for lang in ['zh','en']:
        for key in ('memo','intros','home'):
            index[lang][key]=p[lang][key]
    index['shared']=p['shared']
    core.write_text('const ARCHIVE_PACK='+json.dumps(index,ensure_ascii=False)+';')
    reader=next((ROOT/'assets').glob('reader.*.js'))
    s=reader.read_text().replace("entry(3,line('/amy/#L6519'))","entry(3,line('/amy/#L6576'))")
    for before,after in [('396 ','397 '),('493 ','494 '),('390 also','391 also'),('其中 390 条','其中 391 条')]:
        s=s.replace(before,after)
    reader.write_text(s)

if __name__=='__main__':
    apply()
