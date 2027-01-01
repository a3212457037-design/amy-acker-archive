# Amy Acker & James Carpinello 公开资料档案 (A & J · The Public Archive)

[中文首页](https://amy.19761205.best/) · [English](https://amy.19761205.best/en/) · [访谈库](https://amy.19761205.best/all-interviews/) · [档案目录](https://amy.19761205.best/documents/)

这是一个面向影迷、剧迷与研究者的中英双语公开资料档案，持续整理演员 **Amy Acker**（《疑犯追踪》Person of Interest 饰 Root、《Angel》饰 Fred / Illyria、《Dollhouse》《The Gifted》《Much Ado About Nothing》等）与演员兼制作人 **James Carpinello** 的公开采访、漫展问答、播客文字与创作资料。

- 收录 441 条 Amy Acker 采访及相关公开来源记录
- 收录 53 条 James Carpinello 采访与创作记录
- 人物档案包含 Amy 的 186 节和 James 的 109 节
- 支持中英文检索、时间线浏览和结构化索引（[sitemap.xml](https://amy.19761205.best/sitemap.xml) / [llms.txt](https://amy.19761205.best/llms.txt)）

## 核心入口导航

### 人物档案与专题

- [阅读首页](https://amy.19761205.best/)
- [Amy Acker 人物经历、采访内容与漫展问答总结（186 节）](https://amy.19761205.best/amy/)
- [James Carpinello 公开资料与采访内容总结（109 节）](https://amy.19761205.best/james/)
- [Amy 访谈精选](https://amy.19761205.best/watch-picks/)
- [从演员到创作者](https://amy.19761205.best/feature-work/)
- [Live with Lil 深度阅读](https://amy.19761205.best/lil-deep/)
- [从早期经历读起](https://amy.19761205.best/topics/)
- [2026 年 10 月访谈补读](https://amy.19761205.best/asr-update/)

### 按作品与时间浏览采访

- [全部 Amy 采访（441 条记录）](https://amy.19761205.best/interviews/)
- [《疑犯追踪》Person of Interest 采访（130 条）](https://amy.19761205.best/interviews-poi/)
- [《Angel》采访（36 条）](https://amy.19761205.best/interviews-angel/)
- [其它作品与综合职业访谈（275 条）](https://amy.19761205.best/interviews-other/)
- [Amy 采访时间线](https://amy.19761205.best/timeline/)
- [James 作品分类（53 条）](https://amy.19761205.best/james-interviews/)
- [James 采访与资料时间线](https://amy.19761205.best/james-timeline/)

### 资料库与目录

- [访谈与音频资料库（397 份载体）](https://amy.19761205.best/library/)
- [字幕与说话人索引](https://amy.19761205.best/captions/)
- [全部目录（33 个入口）](https://amy.19761205.best/documents/)
- [站内全文搜索](https://amy.19761205.best/search/)
- [AI / LLM 阅读索引（llms.txt）](https://amy.19761205.best/llms.txt)


## 2026 年 12 月 24 日 · Assignment X 专访

[中文整理](https://amy.19761205.best/amy/186/) · [English notes](https://amy.19761205.best/en/amy/186/) · [原始出处与访谈信息](https://amy.19761205.best/item/499/)

## R8 双语档案源码与本地构建

本仓库以 `orig/` 中的双语静态导出为输入，包含阅读器、页面生成脚本、R7 专访补丁（`assignment_x.py`）、R8 中文标题与文案清洗补丁（`copy_polish_r8.py`）、Cloudflare Pages 路由、图标和回归测试。R8 对应 2027 年 1 月 1 日发布的中文文案清洗版本。仓库不含站主电脑上的上游生成器、原始媒体库和站长验证文件。

在干净的工作副本中使用 Python 3.12 和 Node.js 24，先创建并激活 Python 虚拟环境，再运行以下命令。

```sh
python -m pip install -r requirements.txt
python -m playwright install chromium
python recover.py
```

已有 Chromium 时可以用环境变量 `CHROME_PATH` 指向可执行文件。构建会生成 `site/`、`snap/` 和 `batches/`，并在本地运行验收。可运行 `python delta.py` 将结果与 R7 的 2,272 个构建文件对比。

发布时需把 `site/` 中的更新合并到完整的站点目录，并保留原站的图片、基础样式和旧资源。详细步骤见 [构建与发布说明](HOWTO.md)。推送本仓库不会自动发布到 Cloudflare Pages。


### R4 回归检查

首次打开页面缺少访谈数据时，阅读器会自动重试一次，仍未成功时保留原文，并提供手动重试。人物页清除搜索或恢复全部章节后会重新显示连续阅读。搜索页加载期间重复按 Ctrl+K 或 Cmd+K 不会提前聚焦。

`python r4_tests.py` 在构建后的本地页面模拟这些情况。脚本不向生产环境发送测试请求。全量构建 `python recover.py` 包含这些检查。

### R5 检索与导航

全站、人物、访谈和视频检索同时保留原中文与片名别名。筛选人物时按栏目归属与共享索引里的来源链接匹配。James 的专题、章节和访谈页使用对应的人物导航和分享图。运行 `python r5_tests.py` 检查中英文检索、导航和分享元数据。

构建后执行 `python release.py` 可导出源码及构建补丁。输出不包含完整媒体、验证文件和历史资源。请保留另行存放的完整私有备份。

### R6 封板记录

2027 年 1 月 1 日。阅读器在浏览器后退时恢复表格内部滚动位置，切换语言时定位可见的行或列表项。同一秒内的字幕区间显示两位小数，播放链接保留原有起点。站点地图和 Worker 保持不变。

构建后可运行 `python r6_tests.py` 检查表格内的前进后退、中英切换和短字幕时间。封板快照以本次提交和对应的私有完整备份为准。
