# R10 · 双语资料与首页更新 · 2027 年 1 月 2 日

本次从公开站的 R10 产物还原 R8 之后的更改。以生成文件的内容为准，未取得当时的 R9、R10 编辑脚本。此版生成的 2,273 个静态文件逐项匹配发布清单。站点地图有 1,674 个网址，双语列表共 586 页。保留原有 Worker 路由。生产环境另有媒体、历史资源、验证文件等，仍按原流程单独保留。

在干净副本中安装 README 所列依赖，运行 `python recover.py`。用 `python delta.py` 比对改动，原样重建的结果应为空。运行 `python release.py` 校验所有文件并打包。全量重建前清理旧输出，避免旧哈希资源混入清单。

- `edition_r10.py` 在 R8 处理和卡片修订后按章节 slug、条目 rid、视频和字幕 ID 合并 `r10/` 中的内容。`*-art.json` 的 `_lines` 使用原章节 HTML 的零基行号、右端不含，按逆序替换。修改上游导出或 R8 处理时要重新核对这些行和锚点。
- `reader.json` 分为通用、中文、英文三组替换，目标代码不唯一时会报错。字幕入口依据 ordinal 定位静态页和时间码，双语对照按字段和行号匹配。
- `gen.py` 写入清单前统一成发布版的换行符。两份首页的题字保留 LF，图标为 ICO、PNG 和 SVG，其中 ICO 和 PNG 各有独立上传文件。
- `python r10_tests.py` 检查首页、图标、字幕定位和来源说明。发布前另将完整生产清单与新构建合并，不要删除构建目录以外的站点资源。

# R8 · 中文标题与文案清洗 · 2027 年 1 月 1 日

在 R7 基础上新增 `copy_polish_r8.py`（由 `recover.py` 在 `assignment_x.py` 之后自动执行），统一清理中文页面、主报告章节、专题页、访谈与视频卡片以及字幕目录中的内部核查黑话、爬虫记录、重复导语、无效本地文件引用和生硬标题，并修正 `gen.py` / `audit.py` 的跨平台 POSIX 路径规范化。所有章节编号、条目 rid、段落定位点（L 锚点）、英文内容和检索结果数均保持不变。

R8 构建清单含 2,272 个文件，站点地图保持 1,674 个网址，全套回归测试与公网 `livecheck.py`（78/78）全部通过。Cloudflare Pages 生产部署为 `8f62aee8-55a0-4792-b079-072cbf537f8a`，上一版本回退点为 R7 `212e83ce-fa16-4ead-a149-eea7a33ca17c`。

# R7 · Assignment X 中英文专访 · 2027 年 1 月 1 日

在干净的工作目录执行 `python recover.py`。保留 R6 的 `orig/` 原始导出，`assignment_x.py` 将资料补丁应用到 `pack.json` 和 `snap/input/`，再由 `build.py` 构建双语站。若以后原始生成器已包含本篇，先核对条目 499、第 186 节及第 61、185 节补注，再移除重复的补丁步骤。勿重新分配已有编号。

R7 构建清单含 2,272 个文件，站点地图有 1,674 个网址。来源库增至 34 页，须连同本版 `_worker.js` 发布。发布时将构建清单与当时线上完整清单合并，保留既有媒体与历史资源。新内容检查可单独运行 `python interview_test.py`。

# A&J Archive 第六轮双语发布包（封板版） · 2027 年 1 月 1 日

本包是基于站主原始静态导出的累计补丁，包含双语搜索、静态章节、目录和分页、阅读器、导航、首页、测试，以及 Cloudflare Pages 的 _worker.js。直接上传项目为 amy-acker-archive，生产分支 main。公开版 deployed.json 仅保存 2,266 个构建文件的校验值。完整的生产清单和回滚信息保存在站主的私有发布包中。

## 更新流程

1. 在独立目录保留一份原工程输出与当前发布目录。orig/ 是本次构建的必要输入，来自原始模板，不要用已经打补丁的 site/ 覆盖。以后如有新资料，把来自可信生成器的原始静态输出放入新副本的 orig/，确认中英文的模板、数据、llms.txt 均在。pack.cjs 会执行这些模板关联的本地数据脚本。
2. 新增内容时保留已公开的章节编号、访谈 rid 和段落行号。核对 editorial.py 的网站日期与描述，资料整理日期从原始首页数据读取。新闻和访谈发布日期沿用原记录。个人资料和来源统计变化时应同步调整文案与验收断言。
3. 需要 Python 3、blake3、Playwright、Chromium 和 Node.js。可用 CHROME_PATH 指向浏览器。新构建请在副本内清空 site/、batches/、snap/ 再运行 python recover.py。脚本先从两种语言的模板与数据重建页面，再使用 Chromium 预渲染和验证。test_worker.cjs 检查分页与旧域名逻辑。构建或验收失败先排查，避免混用旧缓存。
4. 保留原始发布目录中的媒体、样式、数据、验证文本、robots、未公开索引的辅助页面和旧哈希资源。将 site/ 按相对路径合入该发布目录。把本包根部的 _worker.js 一起放入发布目录根部。只上传合并后的公开站点。不要单独上传 site/ 或整份压缩包。包里没有密钥和完整媒体库，核对生产文件时请另外使用完整的线上清单。此补丁未修改用户电脑上的原始生成器。
5. 先预览，再核对线上版本与发布前一致后切换。上线后运行 python livecheck.py，验证多种页码和脚本的真实响应。页面地图只含原有 1670 个网址。本次两种语言共 584 个列表页码由实际前后页链接发现，无需另加到地图。过滤关键字、指定年份或字幕 ID 的状态仍在浏览器过滤。旧的 ?page=N 由 Worker 匹配本地预渲染目录，路径 /page/N/ 不直接作为规范地址。修改规则请编辑 worker-template.js，实际每栏页数由 paginate.py 生成到 _worker.js。
6. 构建结果由 build.py、chunks.py、editorial.py、media_r2、visual_r2、search_patch、routing.js、lazy.js 和 search-load.js 共同生成。搜索采用已知完整片名优先、英文边界及中文子串，普通多词按同时出现检索。触控菜单、人物导航、双语切换、弱网和错误重试用例见 round2.py、search_tests.py、regression.py、retry.py、test.py。graph.py 和 audit.py 检查动态与静态链接。delta.py 只为已有发布清单计算差量，不能代替完整构建或发布。该脚本应在更新 deployed.json 前运行。


## 第三轮更新

预览和生产版本各核验了 2,715 个路径。重新构建请保留根目录 favicon.ico、favicon.svg、lean.py、catalog.js 和 filter-load.js。静态页面复用当前语种的正文，访谈详情、检索、视频、时间线、字幕等需要时加载完整资料。五组访谈简介与转写依据由 lean.py 维护。正文、地图和分页规则未改。若生成器更换栏目或访谈编号，须先核对五条 rid 和全文位置。

图标的二进制上传数据位于 batches/icon.json，和文本批次分开，delta.py 在图标变化时另外输出。新一次打包前先清理旧的构建目录，保留 orig/。正式发布前完整资产清单需要与实际线上部署合并，核对所有哈希，再附上根目录 _worker.js。不可只传差量文件。使用 python finalcheck.py 可模拟首次进入访谈库时资源请求失败并重试。python livecheck.py 对照正式站，须在发布后运行。


## 第四轮更新

R4 增加 startup.js 和 r4_tests.py。启动时先核对当前页面所需的数据脚本，再初始化搜索和路由。页面加载失败的回归用例包含中文、英文和轻量数据脚本分别失败一次或连续失败两次。公开版 deployed.json 保存本次构建的 2,266 项校验值，未包含历史资源、站长验证文件和媒体。

私有灾备中的 public/ 是完整发布目录，含 397 张图片和 _worker.js。恢复时先核对包内清单。不要上传源码、私有清单或整个灾备包，也不要把 public/ 中的站长验证文件放进公开仓库。

## 第五轮更新

1. 运行 `python recover.py` 并确认全部测试通过。R5 对中文片名片段、人物筛选、James 导航和页面分享图片增加回归检查。保留 orig/ 为原始输入，阅读器修改位于 search_patch.py、build.py、routing.js 和 lazy.js。
2. `python release.py` 读取 deployed.json 的版本及已核验清单。缺少源码或构建目录、文件哈希不一致、同名文件已存在时会停止。输出 Amy-Archive-R5-source-overlay.zip 包含 release-files.txt 列出的源码和 site/ 补丁。新增或删除源码时应同步更新 release-files.txt。新版本请先完成差异核对并更新 deployed.json，保留旧版本归档。
3. 该 ZIP 只能用于源码和补丁交接。恢复完整网站应使用私有包内的 public/。完整包另有 RESTORE.md、SHA256SUMS、源码和完整清单。只向 Pages 上传 public/ 的内容。

## 第六轮封板

R6 的 reading-position.js 选取可见条目，lazy.js 分别保存页面和表格的滚动值，build.py 为中英文阅读器生成同秒时间区间。recover.py 包含 r6_tests.py。主要用例覆盖 390 和 1280 像素视口、两个语言方向、长表格和多层列表、三段不足一秒的字幕。

本次 `python release.py` 输出 Amy-Archive-R6-source-overlay.zip。完整恢复请用独立保管的 Amy-Archive-R6-Private-20270101.zip，按 RESTORE.md 核验后仅发布 public/ 的内容。回退可使用 R5 部署。封板后保留原提交和备份。
