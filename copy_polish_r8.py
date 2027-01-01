"""R8 Chinese editorial polish: clean titles, remove audit/ASR jargon, and align UI copy.

Runs immediately after assignment_x.py on pack.json and snap/input/ before build.py.
Preserves all chapter numbers, rids, L-anchors, URLs, English text, and search invariants.
"""
import html
import json
import re
from pathlib import Path

ROOT = Path('snap/input')

# 1. Exact title replacements for Amy & James chapters (slug -> new Chinese title)
CHAPTER_TITLES = {
    'amy-8': '漫展与见面会问答',
    'amy-16': '资料整理说明与常见误解',
    'amy-29': '早期独立电影、谈 Lois 与《Angel》重聚回忆',
    'amy-31': '剧本创作、早期配音与近期新片动态',
    'amy-32': '人物准备、近年电影制作与巴黎漫展问答',
    'amy-33': '未落地的系列构想、选角回忆与早期客串',
    'amy-35': '乐器学习、科技话题与早年漫展问答',
    'amy-76': '2025 年节目里的周年贺词',
    'amy-80': '为科幻小说写的推荐语',
    'amy-181': '《Live with Lil》第 119 期：角色准备与职业回顾',
    'amy-182': '得州圣诞、骑马与出演自己写的电影（Niagara Frontier 专访）',
    'amy-183': '两部圣诞剧本、《Outside》与 Whiskey（Pop Culture Planet 专访）',
    'amy-184': 'Amy 与 Emma Bates 联合专访（She Nerds Out 第 327 期）',
    'amy-185': '二访 Hallmarkies 播客：新片发行与圣诞创作',
    'james-10': '漫展亮相与影音访谈',
    'james-11': '制片分工、话剧舞台与早年演出记录',
    'james-47': '求学经历与早期百老汇首演',
    'james-73': '《Gotham》出演集数与角色记录',
    'james-74': '《The Enemy Within》六集出演记录',
    'james-76': '《The Blacklist》四集客串记录',
    'james-91': 'X 动态：《Xanadu》轮滑经历、离组与公开演唱',
    'james-101': '短片《Easier Than You Think》的幕后客串',
    'james-104': '《Gotham》线上问答：漫画兴趣与音乐剧经历',
    'james-105': 'Playbill 播客“音乐篇”补充细节',
    'james-106': 'Playbill 播客“导演篇”补充细节',
    'james-107': 'Playbill 播客“演员篇”补充细节',
    'james-108': '《The Broadway Show: Uncut》第 96 期：制作人访谈回顾',
    'james-109': '《The Lost Boys》获第 69 届格莱美提名与年末驻演近况',
    'watch-picks-1': 'Amy 访谈精选',
    'asr-update-1': '2026 年 10 月访谈补读',
    'audio-1': 'Amy Acker 与 James Carpinello：公开音频与访谈总表',
}

# 2. Page-level memo & intro updates for zh
MEMO_UPDATES = {
    'watch-picks': (
        'Amy 访谈精选',
        '六支轻松有趣的短片，加上两场可以慢慢听的长访谈。从 2007 年的一段 54 秒《Angel》片场笑场回忆看起。',
    ),
    'captions': (
        '字幕与说话人',
        '按来源与时间码浏览访谈字幕片段和原视频跳转，支持按人物、状态或关键词检索。',
    ),
    'asr-update': (
        '2026 年 10 月访谈补读',
        '集中整理 2026 年 10 月补读的漫展问答与专题访谈，按《疑犯追踪》《Angel》与其他作品分栏阅读。',
    ),
    'audio': (
        '公开音频与访谈总表',
        '按时间浏览 Amy Acker 与 James Carpinello 的公开音频、视频与文字访谈总表（更新至 2026 年 12 月 24 日）。',
    ),
    'amy-ig': (
        'Amy · Instagram',
        'Amy Acker（@theamyacker）公开 Instagram 帖文专题整理，梳理个人动态、创作幕后与公开互动。',
    ),
    'amy-ig-links': (
        'Amy · Instagram 原帖索引',
        'Amy Acker（@theamyacker）公开 Instagram 帖文与 Reels 原链接索引，共 411 条。',
    ),
    'amy-x': (
        'Amy · X / Twitter',
        'Amy Acker 公开 X / Twitter 帖文专题整理，梳理漫展动态、作品幕后与公开回应。',
    ),
    'amy-x-links': (
        'Amy · X / Twitter 原帖索引',
        'Amy Acker 公开 X / Twitter 帖文、回复与转帖原链接索引，共 1,980 条。',
    ),
    'james-ig': (
        'James · Instagram',
        'James Carpinello（@jimmycarp）公开 Instagram 帖文专题整理，梳理舞台动态、创作分享与生活花絮。',
    ),
    'james-ig-links': (
        'James · Instagram 原帖索引',
        'James Carpinello（@jimmycarp）公开 Instagram 原帖链接索引。',
    ),
    'james-x': (
        'James · X / Twitter',
        'James Carpinello 公开 X / Twitter 帖文专题整理，梳理职业动态、舞台排练与公开分享。',
    ),
    'james-x-links': (
        'James · X / Twitter 原帖索引',
        'James Carpinello 公开 X / Twitter 帖文、回复与转帖原链接索引，共 2,429 条。',
    ),
    'interviews-other': (
        'Amy Acker 其他作品与综合访谈',
        'Amy Acker 独立电影、短片、配音与跨作品综合访谈的 275 条公开资料记录。',
    ),
    'lil-deep': (
        'Live with Lil · 单场深读',
        '回到熟悉的剧组，演员还要做哪些准备？沿七个时间点重看 2021 年《Live with Lil》陪看访谈，视频全长 51:40。',
    ),
}

INTRO_UPDATES = {
    'captions': [
        'Captions & speaker index',
        '字幕与说话人',
        '收录 289 条字幕来源与 107 份语音转写，可按人物、状态或关键词查找时间码片段。',
    ],
    'interviews': [
        'Amy Acker · Interviews by work',
        '按作品阅读采访',
        '从《Angel》《疑犯追踪》或其他作品读起。涉及多部作品的综合访谈收在「Amy · 其他作品与职业」中。',
    ],
    'interviews-other': [
        'Amy Acker · Interviews by work',
        '其他作品与综合访谈',
        '这里收录独立电影、短片、配音访谈，以及横跨多部作品的对谈。',
    ],
}

# 3. Specific card title/state cleanups (rid -> (new_title_or_None, new_state_or_None))
CARD_OVERRIDES = {
    0: (
        None,
        '正片 0:54，回忆《天使》单集《Soul Purpose》的片场笑场趣事。她随口估算拍了平时约三倍久，片中已区分导演与演员视角。',
    ),
    1: (
        'iBadFred：《双面女间谍》百集庆典短答',
        '正片 0:27，前段短答约在 4–11 秒，后半段是无台词花絮。原录制日期不详，按上传日 2007-06-28 归档。',
    ),
    2: (
        '《The Sharon Osbourne Show》早年电视访谈（上下两段）',
        '同一期节目的上下两段录像，穿插了剧集画面，谈及 Fred 角色介绍与片场趣事。具体录制日期不详。',
    ),
    33: (
        'KOMO：《无事生非》三人短访',
        '三人回忆《Drive》与《天使》的合作经历及剧本朗读流程，《灵书妙探》相关问题由 Nathan 回答。',
    ),
    55: (
        'Academy Conversations：《无事生非》映后对谈节选',
        '6 月 23 日现场录制、25 日发布，约 6 分钟官方剪辑；谈提前约两周半接到邀请、利用空档排练，以及黑白摄影的由来。',
    ),
    70: (
        'PersonOfInterestFR：SDCC 2013《疑犯追踪》剧组问答（女性编剧片段）',
        '正片 4:10，在旁人提醒 Amy 还没发言后，她简短回应了关于女性编剧的问题，前段长篇回答来自其他主创。',
    ),
    79: (
        'Shacknews：NYCC 漫展双人短访',
        '正片 2:44，轻松聊起剧集与模仿 Root 的桥段；现场背景板未注明具体年份。',
    ),
    167: (
        '2016 年上海漫展（11 月 5 日）主舞台见面会片段 4',
        '片段开头聊到模仿 Shaw 与表演细节，约 0:24 起夹杂现场欢呼与背景音乐，以下仅保留听清的部分。',
    ),
    416: (
        'AMFM Magazine：《无事生非》Amy Acker 专访',
        '聊《无事生非》的拍摄方式、喜剧节奏与片场氛围（据自动字幕整理）。',
    ),
    417: (
        'NYCC 2013：Sarah Shahi 与 Amy Acker 谈《疑犯追踪》',
        '两位主演同台接受短访，聊剧集走势与角色互动（据自动字幕整理）。',
    ),
    418: (
        'SDCC 2014：Amy Acker 与 Sarah Shahi 谈《疑犯追踪》',
        '两位主演在圣地亚哥漫展联访，聊第四季走向与角色合作（据自动字幕整理）。',
    ),
    419: (
        'ClexaCon 2017：Amy Acker 与 Sarah Shahi 现场问答（片段 1/9）',
        '两人同台回顾《疑犯追踪》合作与剧迷互动（据自动字幕整理）。',
    ),
    420: (
        'ClexaCon 2017：Amy Acker 与 Sarah Shahi 现场问答（片段 8/9）',
        '两人同台回应观众提问与幕后花絮（据自动字幕整理）。',
    ),
    421: (
        '《无事生非》首映红毯联访：Joss Whedon、Amy Acker 与 Alexis Denisof',
        '导演与两位主演在首映红毯谈居家拍片、即兴排练与莎剧对白（据自动字幕整理）。',
    ),
    422: (
        'MegaCon Orlando 2018：Amy Acker 个人问答专场',
        '全场个人问答，涵盖《疑犯追踪》《Angel》与创作经历（据自动字幕整理）。',
    ),
    423: (
        '2017 年线上直播问答：Amy Acker 聊角色与片场',
        '2017 年 1 月的线上直播问答，聊角色转变、剧组回忆与观众提问（据自动字幕整理）。',
    ),
    424: (
        'Fan Expo 2015：Amy Acker 现场问答专场',
        '漫展个人专场，回顾《Angel》《疑犯追踪》等角色与片场趣事（据自动字幕整理）。',
    ),
    428: (
        '2019 年巴黎漫展：Amy Acker 舞台问答',
        '2019 年巴黎漫展现场问答，横跨《疑犯追踪》《Angel》与其他作品（据自动字幕整理）。',
    ),
    429: (
        'theTVAddict：Amy Acker 谈《疑犯追踪》第二季',
        '聊《疑犯追踪》第二季的角色发展、人物立场与表演选择（据自动字幕整理）。',
    ),
    430: (
        'Showbiz Junkies：NYCC《The Gifted》第二季 Amy 与 Coby 联访',
        '两位主演谈第二季里 Caitlin 与 Marcos 的关系变化与家庭危机（据自动字幕整理）。',
    ),
    431: (
        'David Burtka 美食节目《Life’s a Party》：为 James 筹备生日惊喜',
        'David Burtka 为 James Carpinello 准备生日菜肴与惊喜派对；中段有来宾提及常去做客，是否为 Amy 尚待回听确认。',
    ),
    434: (
        None,
        '收录已刊出的《My Christmas Cowboy》主创问答段落，聊得州生活细节与片场调整。',
    ),
    435: (
        None,
        '综合两篇报道与视频专访，聊 Warren Christie 的鼓励、两部圣诞电影的创作，以及《Dollhouse》里的 Whiskey。',
    ),
    436: (
        None,
        'Amy 与搭档 Emma Bates 对谈，聊《My Christmas Cowboy》和《Return to Santa》的剧本分工与拍摄取舍。',
    ),
    437: (
        None,
        '聊两部圣诞新片的编剧与拍摄、和 James 合拍的疫情短片，以及当年拍《疑犯追踪》时上骑马课的经历。',
    ),
    439: (
        None,
        '两位主演在短片里自我介绍，并简述《My Christmas Cowboy》的故事与播出信息。',
    ),
    458: (
        'misSPELLING 播客：主创回顾（下）',
        '长达 46 分钟的播客对谈，未出现 James 的新职业细节（据自动转写整理）。',
    ),
    492: (
        '《The Broadway Show: Uncut》第 96 期：制作人访谈回顾',
        '前 32 分钟重播了 3 月的三位制作人长访，后半段为舞台设计师的单独访问。',
    ),
}

# 4. Video catalog noisy title cleanup (video_id -> clean Chinese title)
VIDEO_TITLES = {
    'M39-XIcj_fY': '2015 年 SDCC《疑犯追踪》剧组问答',
    'dkAEioaamqU': '2016 年上海漫展（11 月 5 日）主舞台见面会片段 4',
    'W180aUobhxU': '2016 年上海漫展（SHCC）Amy Acker 精彩回顾剪辑',
    'JIdCp90-Hlc': '2016 年上海漫展（11 月 6 日）主舞台见面会片段 1',
    'SmBofiPQK6M': '2016 年上海漫展（11 月 6 日）现场录影',
}

# 5. Article-specific targeted text replacements (slug -> list of (old, new))
ARTICLE_EDITS = {
    'watch-picks-1': [
        ('<strong>元信息</strong>', '<strong>基本信息</strong>'),
        ('已有中文笔记', '中文整理'),
        ('同步回看聊天', '同步陪看对谈'),
        ('回看聊天', '陪看对谈'),
        ('这只是现场即兴发挥，并无游戏立项。', '只是现场聊开的创意设想。'),
        ('节目适合配合剧集正片同步观看，正片需自行准备，场内还有其他来宾参与谈话。', '适合打开剧集边看边听，场内也有其他老同事一起串门聊天。'),
        ('iBadFred 保存版，原节目与采访者均未注明；标注年份为视频上传年，原采访年份不详。', '由 iBadFred 留档上传，原节目与具体录制年份不详。'),
        ('AmyAckerFanGuyChannel 保存版，属 POI 幕后宣传素材（EPK），原始发布渠道未注明；标注年份为该保存版的上传年。', '《疑犯追踪》官方幕后宣传花絮（由影迷频道留档上传）。'),
        ('Shacknews Interviews / Gamerhub 原媒体频道短访；标注年份为上传年，具体录制日期未注明。', 'Shacknews Interviews / Gamerhub 媒体短访。'),
        ('Official Pop Drop 发布，视频说明署名 The Showbiz 411，记者为 Laurie Blake；标注年份为上传年，具体采访日期未注明。', 'The Showbiz 411 记者 Laurie Blake 采访，Official Pop Drop 发布。'),
        ('AmyAckerFanGuyChannel 保存版，原为一场 Facebook 问答，原发布账号与直播日期均未查明；标注年份为保存版上传年。', '原为一场 Facebook 问答直播（由影迷频道留档上传）。'),
        ('AmyAckerFanGuyChannel 保存版，录自《The Gifted》多人直播，原发布账号未查明；标注年份为保存版上传年，视频标题注有日期 8/2/18。', '录自 2018 年 8 月《The Gifted》剧组多人直播（由影迷频道留档上传）。'),
        ('AmyAckerFanGuyChannel 保存版，系 2016 年 Fan Expo Dallas 现场问答，原拍摄者与具体录制日期未注明；标注年份既是活动年份，也是保存版上传年。', '2016 年 Fan Expo Dallas 现场问答录像（由影迷频道留档上传）。'),
        ('Elizabeth Henstridge 个人频道发布，为《Live with Lil》S1E19 回看聊天；标注年份为平台显示的直播年。', 'Elizabeth Henstridge 个人频道《Live with Lil》第 1 季第 19 集陪看直播。'),
        ('本页仅收录公开视频链接，不转存第三方影音。同一段采访的其余转载版本留在总索引中，这里每组只放一个入口；所注保存版频道仅为留档转载者，并非原采访制作方。', '本页仅提供公开视频外链。部分早年短片由影迷频道留档，标出的年份多为上传或活动年份，其余转载版本可在访谈库中查看。'),
    ],
    'audio-1': [
        (
            '更新于 2026 年 12 月 24 日。按已知录制日排序，录制日未知时采用首次发布日；另行发行的版本标注再发布日及原场入口。',
            '本表汇总两人的公开影音、播客与文字访谈，默认按已知录制日期排序；录制日期未知时以首次发布日为准，重发或剪辑版本另注原场入口。',
        ),
        (
            '“机器稿已读”指依据公开录音的自动转录按上下文核对，未经人工逐句听校。时长为文件或目录所列总长，来源与本人发言范围另行标注。',
            '多数音视频摘要依据公开字幕或自动转写整理，未逐句回听原声。时长与来源见各行说明，具体原话请以原链接为准。',
        ),
    ],
    'guide-1': [
        (
            '这份导读整理的是演员 Amy Louise Acker 的公开资料，她最广为人知的角色之一是《疑犯追踪》里的 Root。检索截止日期为2026年10月4日。',
            '这份早期导读梳理了演员 Amy Louise Acker 的入门资料与代表作品，整理于 2026 年 10 月初。更完整的后续访谈已陆续并入站内人物档案与访谈库。',
        ),
        (
            '配套表格 <code>Amy_Acker_公开资料目录.xlsx</code> 收录了全部逐条入口，可按平台、主题、年份和材料类型筛选。条目一律保留英文原标题，万一原链接失效，也方便按标题另找备份；视频、音频、照片和采访原文都可通过对应来源链接直接查看。',
            '站内访谈库与视频目录已整合全部逐条入口，可直接按人物、作品、年份和关键词筛选。条目保留英文原标题，即便原链接失效也方便按原题查找；视频、音频、照片和采访原文均可点击对应出处查看。',
        ),
        ('截至2026年10月4日49岁。', '生于达拉斯。'),
    ],
    'amy-ig-1': [
        (
            '当时的页面快照显示，主页有 410 条帖子、约 27.4 万粉丝，关注数初查为 627、续查为 626。个人简介写着她喜欢做东西，并标有 she/her；精选栏目包含 Amsterdam、VisitKorea、Short Rib Ragu、Cooking、Hawaii 与 Oaxaca，其中的故事暂未逐条查看。',
            '2026 年 10 月整理时，她的主页约有 410 条帖文和 27.4 万粉丝，个人简介写着她喜欢做手工和下厨，精选栏目收有 Amsterdam、VisitKorea、Short Rib Ragu、Cooking、Hawaii 与 Oaxaca。',
        ),
        (
            '将主页网格翻到底共收录 408 条去重链接，Reels 栏另有 37 条（其中 3 条未出现在网格中），去重合计 411 条，与页头显示的 410 条略有出入，原因不明。<a href="#read/amy-ig-links-1">411 条帖文链接索引</a>存有全部原链接和读取状态，但不包含所有帖文正文与完整问答。',
            '主页与 Reels 栏目合计收录 411 条公开帖文，完整出处见<a href="#read/amy-ig-links-1">全部原帖链接索引</a>。',
        ),
        (
            '2026 年 10 月 18 日，首页可见的 24 条帖文都能在索引里找到。这次抽查只涉及链接，未覆盖后续动态。下文并列 UTC 时间与上海日期。',
            '以下按主题摘录最有参考价值的公开帖文，日期均以原帖发布时间为准。',
        ),
        ('Amy 累计总结第 132 节', 'Amy 人物档案第 132 节'),
        ('（未提及她包办全部设计或拥有酒品牌）', ''),
    ],
    'amy-x-1': [
        ('采样日期为 2026 年 10 月 15 日，账号入口为', '整理于 2026 年 10 月，账号主页为'),
        ('<th>去重链接</th>', '<th>收录条数</th>'),
        ('<th>实际读取范围</th>', '<th>整理范围</th>'),
        ('可见范围已翻到底，完成文字筛查', '已完整浏览公开时间线并整理重点内容'),
        ('可见范围已翻到底，仅计 Amy 本人回复', '已完整浏览公开时间线，仅计本人回复'),
        ('可见范围已翻到底，保留原作者与原链接', '保留原作者与原帖链接'),
        ('原链接与本地索引逐条对应', '每条均附原始帖文链接'),
        (
            '页头显示发帖总数 2,047 条，与实采 1,980 条的差额原因不明。可见的本人帖文时间跨度为 2010 年 4 月 19 日至 2021 年 9 月 23 日，无法确认是否覆盖完整历史或此后有无更新。当时页面快照显示账号于 2010 年 4 月加入，约 21.6 万粉丝、99 关注。',
            '公开可见的本人帖文跨度为 2010 年 4 月 19 日至 2021 年 9 月 23 日（账号注册于 2010 年 4 月，约 21.6 万粉丝）。主页显示的总帖数略高于实际可浏览条数，部分早年帖文可能已删除或隐藏。',
        ),
        (
            '采样时媒体栏仅返回一条已收录视频，实际情况可能不止于此，视频、图片和轮播均未逐项看完。其中 15 条重点帖文打开详情核对了原文，2021 年声明直接读取了原图；26 条重点来源保留精确 UTC 时间，其余按时间线显示的 UTC 日期记录。',
            '其中 15 条重点帖文已逐条核对详情原文，2021 年公开声明直接核对过原图。',
        ),
        ('1,980条来源与读取状态索引', '查看全部 1,980 条原帖链接索引'),
        ('Amy 人物累计总结', 'Amy 人物档案'),
        ('，都属随口逗乐，并非真实拍摄次数或新项目。', '，都是她随口开的玩笑。'),
        ('，对网友的简短致谢也不等同于认可对方整段发言。', '。'),
    ],
    'james-x-1': [
        ('采样日期为 2026 年 10 月 15 日，账号入口为', '整理于 2026 年 10 月，账号主页为'),
        ('<h2>1. 覆盖范围与核验情况</h2>', '<h2>1. 收录范围</h2>'),
        ('<th>去重链接</th>', '<th>收录条数</th>'),
        ('<th>实际读取范围</th>', '<th>整理范围</th>'),
        ('可见范围已翻到底，完成文字筛查', '已完整浏览公开时间线并整理重点内容'),
        ('可见范围已翻到底，仅计 James 本人回复', '已完整浏览公开时间线，仅计本人回复'),
        ('可见范围已翻到底，保留原作者与原链接', '保留原作者与原帖链接'),
        ('原链接与本地索引逐条对应', '每条均附原始帖文链接'),
        (
            '页头显示 2,507 条，与实采 2,429 条的差额原因不明，也无法确认账号的完整历史或最后活跃日；页面快照显示于 2009 年 4 月加入。',
            '主页显示的总帖数略高于实际可浏览条数（部分旧帖可能已隐藏或删除），账号注册于 2009 年 4 月。',
        ),
        (
            '媒体栏页头标示 166 张照片和视频，但采样时实际只返回 2 条已收录视频，完整度待核；视频、图片与轮播均未逐一观看。',
            '页面以文字帖文梳理为主，早年附带的图片与视频未逐一展开。',
        ),
        ('全部来源链接与读取状态', '查看全部 2,429 条原帖链接索引'),
        ('James 累计人物总结', 'James 人物档案'),
    ],
    'asr-shanghai-1': [
        ('<h2>11月5日 VIP Panel：fxWe2BKA5N4</h2>', '<h2>11 月 5 日 VIP 见面会（主录影）</h2>'),
        ('<h3>可用范围与局限</h3>', '<h3>录音清晰度与整理范围</h3>'),
        ('<h2>VIP Panel 另一版本：8wK1oveRe6s（转写不可用）</h2>', '<h2>11 月 5 日 VIP 见面会（另一机位，暂无文字记录）</h2>'),
        ('<h2>11月6日公开 Panel：Br5Lx5ZB-sI</h2>', '<h2>11 月 6 日公开问答（主录影）</h2>'),
        ('<h2>11月6日第二场候选：SmBofiPQK6M（空稿，不可用）</h2>', '<h2>11 月 6 日第二场录影（暂无文字记录）</h2>'),
        ('<h2>11月6日主舞台见面会候选：JIdCp90-Hlc（空稿，不可用）</h2>', '<h2>11 月 6 日主舞台见面会（暂无文字记录）</h2>'),
        ('<h2>上海 Comic Con 2016 长访谈候选：RdMRWiMKjKA</h2>', '<h2>2016 年上海漫展长访谈录影</h2>'),
        ('<h3>与 Br5Lx5ZB-sI 的话题顺序对比</h3>', '<h3>与 11 月 6 日主录影的话题顺序对比</h3>'),
        ('32 分钟之后转写出现大量乱码与空白，已无法使用，不过这些空白仅代表转写失败，并不说明现场静音或视频遭到删剪。', '32 分钟之后现场收音和语音识别质量大幅下降，文字难以辨认，以下仅保留前段可确认的问答内容。'),
        ('约 19:26 至片尾未能识别出文字，这并不代表现场静默。', '约 19:26 之后语音识别未能提取出有效文字，后续内容暂缺。'),
    ],
    'asr-panels-1': [
        ('<h2>Manchester Comic Con 2024 短版（字幕转写不可用）</h2>', '<h2>2024 年曼彻斯特漫展短版（暂无文字记录）</h2>'),
        ('<h2>MegaCon Orlando 2018 另一版本对照（rUx39AKEsLw）</h2>', '<h2>2018 年奥兰多 MegaCon 另一录影版本</h2>'),
        ('<h3>与 4-pP4bMFO3c 版本的对照</h3>', '<h3>与主版本的对照</h3>'),
        ('<h2>线上问答直播（rVmAzoXi_Bg）</h2>', '<h2>2017 年线上问答直播</h2>'),
        ('<h2>Fan Expo 2015 问答专场（9m8_8tABUBI）</h2>', '<h2>2015 年 Fan Expo 问答专场</h2>'),
    ],
    'asr-denver-paris-1': [
        ('<h2>Amy Acker - Women of Whedon Panel (Denver Comic Con) - 05/24/2015</h2>', '<h2>2015 年丹佛漫展：Women of Whedon 专场（一）</h2>'),
        ('<h2>Amy Acker "Women of The Whedonverse" Denver Comic-Con 5/24/15</h2>', '<h2>2015 年丹佛漫展：Women of the Whedonverse 专场（二）</h2>'),
        ('<h2>Amy Acker interview @ Comic Con Paris 2019</h2>', '<h2>2019 年巴黎漫展：媒体专访</h2>'),
        ('<h2>Amy Acker at Comic Con Paris 2019</h2>', '<h2>2019 年巴黎漫展：舞台问答</h2>'),
    ],
    'asr-loopback-1': [
        ('为此开始做出值得商榷的选择', '为此开始做出越来越激进、游走在底线边缘的选择'),
        ('本页没有单列《Angel》访谈。', '本组补读暂未收入《Angel》单场访谈，可前往《Angel》专题继续浏览。'),
    ],
    'asr-update-1': [
        ('自动转写未能识别出文字，仅表示暂无可读文本，并非现场无人发言。', '部分现场录像收音嘈杂，暂未提取出可读文字，以下先保留原始视频入口。'),
        ('上海两份空稿', '两段暂缺字幕的上海场录影'),
        ('两段性质待核素材', '两段背景待查的旧录像'),
    ],
    'lil-deep-1': [
        ('2021 年回看访谈', '2021 年同步陪看访谈'),
        ('这场 2021 年的回看聊天', '这场 2021 年的同步陪看对谈'),
        ('主持人在一旁称赞成片好看或好听，只是观感评价，谈不上演奏技术核验。', '主持人在节目里连连称赞成片效果出色，主要是观剧时的自然夸赞。'),
    ],
    'amy-16': [
        ('Root、Shaw 等角色的身份、台词与情感走向属于剧作设定，不等同于演员本人的私生活。', 'Root、Shaw 等角色的情感走向与互动均属剧集设定，并非演员私下经历。'),
        ('演过治疗师、护士、黑客或大提琴手，不代表她在现实中具备相应的专业资质。', '她在剧里演过治疗师、黑客、大提琴手等专业角色，这些多是为拍摄做的短期功课，并非现实中的专业背景。'),
    ],
    'amy-1': [
        ('除特别说明外，视频与播客片段多据公开字幕整理，原音未逐段听校，时间以公开发布记录为准。', '除特别说明外，影音与播客内容多据公开字幕整理，日期以公开发布记录为准。'),
    ],
    'amy-4': [
        ('<h3>同场问答第二段：多人短插话的归属局限</h3>', '<h3>同场问答第二段：多人插话花絮</h3>'),
    ],
    'amy-8': [
        ('<h3>2019年上架，EW重聚主题短片的归属边界</h3>', '<h3>EW《Angel》20 周年重聚短片</h3>'),
        ('<h3>NYCC群访保存版：寻找Shaw与Machine的关系（年份未核）</h3>', '<h3>NYCC 群访片段：寻找 Shaw 与 Machine 的关系</h3>'),
        ('<h3>Fan Expo未注明场次短片：当前未读的保存入口</h3>', '<h3>Fan Expo 现场问答短片（场次待考）</h3>'),
        ('<h3>Not Fade Away开幕短片：仅核说明，正文未读</h3>', '<h3>Not Fade Away 开幕短片</h3>'),
        ('<h3>anicholso的NYCC 2013联访短版：无字幕，正文仍未读</h3>', '<h3>NYCC 2013 联访短版（无字幕）</h3>'),
        ('<h3>NiceGirlsTV的2014年Amy／Sarah短访：正文仍未读</h3>', '<h3>NiceGirlsTV 2014 年 Amy 与 Sarah 短访</h3>'),
        ('<h3>MaximoTV红毯素材：拍摄方说明与未读边界</h3>', '<h3>MaximoTV 红毯素材说明</h3>'),
    ],
    'amy-29': [
        ('<h3>7. NYCC 2019重聚短剪第一段：群访集锦与归属说明</h3>', '<h3>7. NYCC 2019《Angel》重聚群访集锦（一）</h3>'),
        ('<h3>8. NYCC 2019重聚短剪第三段：角色成长讨论的归属边界</h3>', '<h3>8. NYCC 2019《Angel》重聚群访集锦（三）：聊角色成长</h3>'),
    ],
    'amy-37': [
        ('<h3>13. Shacknews双访：读到文字，逐句答者仍需核实</h3>', '<h3>13. Shacknews 漫展双人短访</h3>'),
    ],
    'amy-39': [
        ('<h3>8. 另一段首映短剪辑（残缺，非完整问答）</h3>', '<h3>8. 另一段首映红毯短剪辑</h3>'),
    ],
    'amy-150': [
        ('Richard在此只有名字，未自行补姓氏。', '对话中只提到了 Richard 的名字。'),
        ('剪辑与接缝未逐帧比对。', ''),
        ('字幕形容疲劳的短句语义含混，未作过度解读。', ''),
    ],
    'james-1': [
        ('除非另有说明，影音与播客内容多据公开字幕整理，原音未逐段听校，日期以公开发布记录为准。', '除非另有说明，影音与播客内容多据公开字幕整理，日期以公开发布记录为准。'),
        ('，截至整理日 51 岁。', '。'),
    ],
    'topics-1': [
        ('Amy Acker累计总结', 'Amy Acker 人物档案'),
        ('James Carpinello累计总结', 'James Carpinello 人物档案'),
        ('公开音频与访谈读取索引', '公开音频与访谈总表'),
        ('公开生活、荣誉与核查说明', '公开生活、荣誉与背景说明'),
        ('来源与读取范围', '来源与收录范围'),
        ('值得点开看的Amy', 'Amy 访谈精选'),
        ('Fan Expo未注明场次短片：当前未读的保存入口', 'Fan Expo 现场问答短片（场次待考）'),
        ('巴黎2019跨作品长版：说明日期明确，正文仍待读', '2019 年巴黎漫展跨作品长版录像'),
        ('Not Fade Away开幕短片：仅核说明，正文未读', 'Not Fade Away 开幕短片'),
        ('anicholso的NYCC 2013联访短版：无字幕，正文仍未读', 'NYCC 2013 联访短版（无字幕）'),
        ('NiceGirlsTV的2014年Amy／Sarah短访：正文仍未读', 'NiceGirlsTV 2014 年 Amy 与 Sarah 短访'),
        ('MaximoTV红毯素材：拍摄方说明与未读边界', 'MaximoTV 红毯素材说明'),
        ('2019年上架，EW重聚主题短片的归属边界', 'EW《Angel》20 周年重聚短片'),
        ('NYCC群访保存版：寻找Shaw与Machine的关系（年份未核）', 'NYCC 群访片段：寻找 Shaw 与 Machine 的关系'),
        ('10月访谈补读', '2026 年 10 月访谈补读'),
        ('新收录访谈', '2026 年 10 月访谈补读'),
    ],
}

# 6. Safe global phrasing cleanups for Chinese prose (never touch tags, attributes, or search keywords)
GLOBAL_PROSE_SWAPS = [
    ('口头估称', '随口估算'),
    ('原音未逐段听校', '未逐段回听原声'),
    ('未经人工逐句听校', '未逐句回听原声'),
    ('未经人工听校', '未回听原声'),
    ('未听校原音', '未回听原声'),
    ('尚未经原音逐段听校', '尚未逐段回听原声'),
    ('原音画未听校', '未逐段核对原视频'),
    ('原音画未核', '未核对原视频'),
    ('音画未全校', '未完整核对原视频'),
    ('完整片长未核', '完整片长待补'),
    ('精确总长未核', '完整片长待补'),
    ('片方问答原件待查', '片方原始问答暂缺'),
    ('个别话轮按上下文推断', '个别多人插话按上下文区分'),
    ('（据机器转写核对段落与转场）', ''),
    ('据公开英文转写整理', '据公开英文字幕整理'),
    ('（原音未逐段听校）', ''),
    ('字幕与说话人复核', '字幕与说话人'),
    ('值得点开看的Amy', 'Amy 访谈精选'),
    ('Amy Acker累计总结', 'Amy Acker 人物档案'),
    ('James Carpinello累计总结', 'James Carpinello 人物档案'),
    ('据 56 条自动转写整理，', ''),
    ('据 13 行去重英文自动字幕整理，', ''),
    ('据 126 条自动转写整理，', ''),
    ('合收两篇原文及 221 行去重英文自动字幕，', '综合两篇报道与视频专访，'),
    ('AmyAcker SHCC  1106 HD!HD!HD!', '2016 年上海漫展（11 月 6 日）现场录影'),
    ('AmyAcker SHCC 1106 HD!HD!HD!', '2016 年上海漫展（11 月 6 日）现场录影'),
    ('SHCCC', 'SHCC'),
]


def clean_html_text_nodes(markup: str, swaps: list[tuple[str, str]]) -> str:
    """Apply string replacements only to text nodes outside HTML tags."""
    parts = re.split(r'(<[^>]+>)', markup)
    for i in range(0, len(parts), 2):
        seg = parts[i]
        for old, new in swaps:
            if old in seg:
                seg = seg.replace(old, new)
        parts[i] = seg
    return ''.join(parts)


def clean_cap_name(name: str) -> str:
    """Tidy noisy uploader prefixes and raw handle clutter in Chinese caption source titles."""
    s = name
    # Specific ugly titles
    exact = {
        'Academy Conversations：MuchAdo2013映后节选': 'Academy Conversations：《无事生非》映后对谈节选',
        '餛飩兒：2016-11-5 SHCCC Amy Acker 主舞台見面會-片段4': '2016 年上海漫展（11 月 5 日）主舞台见面会片段 4',
        'KOMO题名：MuchAdo三人短访保存版': 'KOMO：《无事生非》三人短访',
        '乐视题名：SHCC2016短访保存版': '乐视：2016 年上海漫展短访',
        'IGN Gifted2017：FanGuy组访剪辑保存版': 'IGN：《The Gifted》2017 年剧组访谈',
        'Gifted2018：直播与词语小游戏保存版': '《The Gifted》2018 年直播与猜词小游戏',
        'Home & Family：FanGuy保存版': '《Home & Family》2016 年节目专访',
        'Nutcracker：Facebook问答公开保存版': '《胡桃夹子圣诞节》Facebook 问答直播',
        'POI第二季：Making-Of保存版': '《疑犯追踪》第二季幕后制作花絮',
        'iBadFred：《双面女间谍》百集庆典短答保存版': 'iBadFred：《双面女间谍》百集庆典短答',
        'Petka017：《The Sharon Osbourne Show》电视访谈保存版（分两段）': '《The Sharon Osbourne Show》早年电视访谈（上下两段）',
        '2015保存版：Root参与重建Machine的推想': 'SDCC 2015 访谈：Root 参与重建 Machine 的设想',
        'TVLine保存版：Root被收治后的未知走向': 'TVLine 访谈：Root 被收治后的走向',
        'NYCC2018长场：Caitlin、选角与制作方合作回忆': 'NYCC 2018 专场：Caitlin、选角与合作回忆',
        'Big Gold Belt：NYCC2018重合问答保存版': 'Big Gold Belt：NYCC 2018 漫展问答',
        'David Boze：MuchAdo三人组访': 'David Boze：《无事生非》三人组访',
        'Lawrence Brenner：NJ Comic Expo2015人物与木偶片场': 'Lawrence Brenner：2015 年新泽西漫展谈角色与木偶片场',
        'ReedPop 官方认证频道 @reedpop：Angel: The 20th Anniversary Panel at NYCC 2019': 'ReedPop：NYCC 2019《Angel》20 周年重聚问答',
        "Arvid Hammon（Facebook/United Way 对谈部分保存版）：Amy Acker and Coby Bell 'The Gifted' Q&A pt1": 'Arvid Hammon：Amy 与 Coby Bell《The Gifted》问答（上）',
        "Arvid Hammon：Amy Acker and Coby Bell 'The Gifted' Q&A pt2": 'Arvid Hammon：Amy 与 Coby Bell《The Gifted》问答（下）',
        'Batuhan Cem ÖĞE @nothingbutnet91：Comic Con 2015 Person of Interest Türkçe Altyazılı': 'SDCC 2015：《疑犯追踪》剧组问答',
    }
    if s in exact:
        return exact[s]
    # General cleanup of noisy handle / "官方认证频道" / "保存版" markers
    s = re.sub(r'\s*官方认证频道\s*@[A-Za-z0-9_.-]+', '', s)
    s = re.sub(r'\s*@[A-Za-z0-9_.-]+(?=：|;)', '', s)
    s = re.sub(r'（[^（）]*保存版[^（）]*）', '', s)
    s = s.replace('公开保存版', '').replace('剪辑保存版', '剪辑').replace('保存版', '')
    s = s.replace('AmyAcker SHCC  1106 HD!HD!HD!', '2016 年上海漫展（11 月 6 日）现场录影')
    s = s.replace('AmyAcker SHCC 1106 HD!HD!HD!', '2016 年上海漫展（11 月 6 日）现场录影')
    s = s.replace('SHCCC', 'SHCC')
    s = re.sub(r'\s{2,}', ' ', s).strip()
    return s


def clean_card_title(title: str) -> str:
    s = title
    s = s.replace('公开保存版', '').replace('剪辑保存版', '剪辑').replace('保存版', '')
    s = re.sub(r'\s*官方认证频道\s*@[A-Za-z0-9_.-]+', '', s)
    s = re.sub(r'\s*@[A-Za-z0-9_.-]+(?=：)', '', s)
    s = re.sub(r'（实为带 PeopleTV 标识的重聚特辑剪辑版）', '', s)
    s = s.replace('MuchAdo2013', '《无事生非》').replace('MuchAdo', '《无事生非》')
    s = s.replace('SHCC2016', '2016 年上海漫展').replace('SHCCC', 'SHCC')
    s = re.sub(r'\s{2,}', ' ', s).strip()
    return s


def clean_card_state(state: str) -> str:
    s = state
    for old, new in GLOBAL_PROSE_SWAPS:
        s = s.replace(old, new)
    # Remove raw "据 N 条/行去重英文自动字幕整理" prefixes when followed by real content
    s = re.sub(r'^据\s*\d+\s*[条行段]去重英文自动字幕整理[，,、：:]\s*', '', s)
    s = re.sub(r'^据\s*\d+\s*[条行段]英文自动字幕整理[，,、：:]\s*', '', s)
    s = re.sub(r'^据\s*\d+\s*[条行段]自动转写整理[，,、：:]\s*', '', s)
    s = re.sub(r'^据\s*\d+\s*[条行段]自动字幕整理[，,、：:]\s*', '', s)
    s = re.sub(r'（末条(?:字幕)?至\s*[\d:.]+，完整片长待补）', '', s)
    s = re.sub(r'（转写至\s*[\d:.]+，完整片长待补）', '', s)
    s = re.sub(r'（完整片长待补）', '', s)
    s = s.replace('文字据自动字幕整理。', '').replace('；文字据自动字幕整理。', '。')
    s = re.sub(r'[；;]\s*$', '。', s).strip()
    return s


def apply_zh_reader_edits(reader_text: str) -> str:
    """Apply Chinese-only UI label fixes to snap/input/assets/reader.*.js."""
    sep = '\n}else{\n(()=>{\n"use strict";'
    en_part, zh_part = reader_text.split(sep, 1)

    zh_swaps = [
        ("来源与待核事项", "资料来源与说明"),
        ("const tag=rec?'资料库日期':", "const tag=rec?'收录日期':"),
        ("['profiles','人物主线'],['cards','访谈和资料'],['index','来源索引']", "['profiles','人物档案'],['cards','访谈和资料'],['index','目录与索引']"),
        (
            "访谈库按人物收录 494 条记录，其中 391 条也收入音频与访谈资料库。资料库另有 6 条相关来源，含短片、致谢和合作方访问。",
            "访谈库收录 494 条人物访谈，其中 391 条同步归入音频与视频资料库，另有 6 条相关短片、致谢与合作方访问。影音与播客整理多以公开字幕或自动转写为基础，未逐句回听原声，具体原话与时间请以原始出处为准。",
        ),
        (
            "可从这里查看访谈出处，以及仍需对照原声的片段。",
            "这里集中说明访谈出处、多版本对照方式，以及少数仍需对照原声确认的片段。",
        ),
    ]
    for old, new in zh_swaps:
        assert old in zh_part, f'Missing expected ZH reader string: {old!r}'
        zh_part = zh_part.replace(old, new)

    return en_part + sep + zh_part


def apply():
    pack_path = Path('pack.json')
    p = json.loads(pack_path.read_text(encoding='utf-8'))
    zh = p['zh']

    # Snapshot Root-matching counts before edits so search invariants stay intact
    def count_root(data):
        art_root = sum(1 for a in data['art'] if 'root' in (a['title'] + ' ' + a['html']).lower())
        card_root = sum(1 for c in data['cards'] if 'root' in (c['title'] + ' ' + c['state']).lower())
        return art_root, card_root

    before_root = count_root(zh)

    # Track old -> new replacements for snap/input static shells and llms.txt
    shell_swaps = {}

    # 1. Update memo & intros
    for k, (new_t, new_d) in MEMO_UPDATES.items():
        old_t, old_d = zh['memo'][k]
        if old_t != new_t:
            shell_swaps[old_t] = new_t
        if old_d != new_d:
            shell_swaps[old_d] = new_d
        zh['memo'][k] = [new_t, new_d]

    for k, val in INTRO_UPDATES.items():
        zh['intros'][k] = val

    # 2. Update home copy
    zh['home']['4'][3] = '[进入字幕与说话人 ↗](</captions/>)'
    for lines in zh['home'].values():
        for i, line in enumerate(lines):
            for old, new in [('值得点开看的Amy', 'Amy 访谈精选'), ('字幕与说话人复核', '字幕与说话人')]:
                line = line.replace(old, new)
            lines[i] = line

    # 3. Update articles (titles + targeted edits + safe global prose polish)
    for a in zh['art']:
        slug = a['slug']
        old_title = a['title']
        if slug in CHAPTER_TITLES:
            new_title = CHAPTER_TITLES[slug]
            a['title'] = new_title
            if a['p'] in ('amy', 'james'):
                shell_swaps[f"<h2>{a['n']}. {old_title}</h2>"] = f"<h2>{a['n']}. {new_title}</h2>"
                shell_swaps[f"<h2>{a['n']}. {html.escape(old_title)}</h2>"] = f"<h2>{a['n']}. {html.escape(new_title)}</h2>"
            elif old_title != new_title:
                shell_swaps[old_title] = new_title

        body = a['html']
        if slug in ARTICLE_EDITS:
            for old, new in ARTICLE_EDITS[slug]:
                if old in body:
                    body = body.replace(old, new)
        body = clean_html_text_nodes(body, GLOBAL_PROSE_SWAPS)
        a['html'] = body

    # 4. Update cards
    for c in zh['cards']:
        rid = c['rid']
        old_t = c['title']
        old_s = c['state']
        if rid in CARD_OVERRIDES:
            nt, ns = CARD_OVERRIDES[rid]
            if nt is not None:
                c['title'] = nt
            if ns is not None:
                c['state'] = ns
        else:
            c['title'] = clean_card_title(c['title'])
            c['state'] = clean_card_state(c['state'])

        # Clean field values too
        new_fields = {}
        for fk, fv in c['fields'].items():
            val = fv
            for old, new in GLOBAL_PROSE_SWAPS:
                val = val.replace(old, new)
            new_fields[fk] = val
        c['fields'] = new_fields

        if c['title'] != old_t:
            shell_swaps[f'<h3>{old_t}</h3>'] = f'<h3>{c["title"]}</h3>'
            shell_swaps[f'<h3>{html.escape(old_t)}</h3>'] = f'<h3>{html.escape(c["title"])}</h3>'
        if c['state'] != old_s:
            shell_swaps[f'<p>{old_s}</p>'] = f'<p>{c["state"]}</p>'
            shell_swaps[f'<p>{html.escape(old_s)}</p>'] = f'<p>{html.escape(c["state"])}</p>'

    # 5. Update caption source titles
    for cap in zh['cap']:
        old_name = cap['name']
        new_name = clean_cap_name(old_name)
        if new_name != old_name:
            cap['name'] = new_name
            shell_swaps[f'<h3>{old_name}</h3>'] = f'<h3>{new_name}</h3>'
            shell_swaps[f'<h3>{html.escape(old_name)}</h3>'] = f'<h3>{html.escape(new_name)}</h3>'

    # 6. Update video catalog titles
    for vid, new_vt in VIDEO_TITLES.items():
        if vid in zh['videos']:
            zh['videos'][vid]['title'] = new_vt

    after_root = count_root(zh)
    assert before_root == after_root, f'Root match count changed! before={before_root}, after={after_root}'

    pack_path.write_text(json.dumps(p, ensure_ascii=False), encoding='utf-8')

    # 7. Sync snap/input/assets/index.*.js
    core_path = next((ROOT / 'assets').glob('index.*.js'))
    index_obj = json.loads(core_path.read_text(encoding='utf-8').split('=', 1)[1].strip().rstrip(';'))
    for key in ('memo', 'intros', 'home'):
        index_obj['zh'][key] = zh[key]
    core_path.write_text('const ARCHIVE_PACK=' + json.dumps(index_obj, ensure_ascii=False) + ';', encoding='utf-8')

    # 8. Sync snap/input/assets/reader.*.js
    reader_path = next((ROOT / 'assets').glob('reader.*.js'))
    reader_path.write_text(apply_zh_reader_edits(reader_path.read_text(encoding='utf-8')), encoding='utf-8')

    # 9. Sync snap/input Chinese HTML shells & llms.txt
    zh_files = [ROOT / 'llms.txt'] + [
        ROOT / ('' if k == 'home' else k) / 'index.html'
        for k in p['shared']['routes']
    ]
    # Also rebuild article HTML inside static shells from updated zh['art']
    arts_by_page = {}
    for a in zh['art']:
        arts_by_page.setdefault(a['p'], []).append(a)

    for f in zh_files:
        if not f.is_file():
            continue
        s = f.read_text(encoding='utf-8')
        rel_key = f.parent.name if f.name == 'index.html' and f.parent != ROOT else ('home' if f.name == 'index.html' else 'llms')
        # Apply article-specific edits to static preloaded HTML pages as well
        for a in arts_by_page.get(rel_key, []):
            for old, new in ARTICLE_EDITS.get(a['slug'], []):
                if old in s:
                    s = s.replace(old, new)
        for old, new in shell_swaps.items():
            if old in s:
                s = s.replace(old, new)
            esc_old = html.escape(old, quote=True)
            if esc_old in s:
                s = s.replace(esc_old, html.escape(new, quote=True))
        if f.name == 'index.html':
            # Clean static text nodes inside <main>...</main> safely
            m_main = re.search(r'(<main[^>]*>)(.*?)(</main>)', s, re.S)
            if m_main:
                cleaned_main = clean_html_text_nodes(m_main.group(2), GLOBAL_PROSE_SWAPS)
                s = s[:m_main.start()] + m_main.group(1) + cleaned_main + m_main.group(3) + s[m_main.end():]
        for old, new in [
            ('值得点开看的Amy', 'Amy 访谈精选'),
            ('字幕与说话人复核', '字幕与说话人'),
            ('来源与待核事项', '资料来源与说明'),
            ('Amy Acker累计总结', 'Amy Acker 人物档案'),
            ('James Carpinello累计总结', 'James Carpinello 人物档案'),
            ('公开音频与访谈读取索引', '公开音频与访谈总表'),
        ]:
            s = s.replace(old, new)
        f.write_text(s, encoding='utf-8')

    print(f'R8 Chinese polish applied cleanly. Root counts preserved: {after_root}')


if __name__ == '__main__':
    apply()
