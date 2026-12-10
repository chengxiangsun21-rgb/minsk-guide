# 明斯克城市漫游指南 —— Python 生成网页作业

主题：白俄罗斯首都明斯克的城市漫游指南（景点、美食、三日行程、实用贴士）。
实现：纯 Python 标准库，不依赖任何第三方包；内容写在脚本的数据区，
运行脚本即可生成 10 个静态网页：`index.html` 首页 +
`faq.html`、`checklist.html`、`blog.html` 三个独立页面 +
基石内容金字塔的 6 个页面（景点、美食各 1 篇基石 + 2 篇支撑）。

## 文件说明

| 文件 | 说明 |
| --- | --- |
| `generate.py` | 唯一的源码：数据区（景点/美食/行程/贴士）+ 渲染函数 + HTML 模板 |
| `index.html` | 运行 `generate.py` 后生成的首页，浏览器直接打开即可查看 |
| `faq.html` / `checklist.html` / `blog.html` | FAQ 与反馈、行前清单、博客三个独立页面，与首页共用同一套页眉 / 导航 / 页脚 |
| `sights-guide.html` / `foods-guide.html` | 基石内容金字塔的塔尖：景点、美食各一篇总述性基石文章，进导航栏 |
| `sights-old-town.html` / `sights-landmarks.html` | 景点金字塔的两篇支撑文章：老城区步行路线（更具体）、大地标细说（详细），只从基石页链入 |
| `foods-dishes.html` / `foods-eating-out.html` | 美食金字塔的两篇支撑文章：三道主菜细说（更具体）、外出就餐实用指南（详细），只从基石页链入 |
| `sitemap.xml` | 站点地图：首页 + 9 个子页面（2026-12-04 加了 6 个金字塔页面） |
| `README.md` | 本说明，含发布步骤 |
| `keyword-report.md` | 关键词优化报告：两组关键词、选词依据、布置位置（课堂展示用） |
| `trends-short-tail.pdf` | Google Trends 短尾组对比截图（选词证据） |
| `trends-long-tail.pdf` | Google Trends 长尾组对比截图（选词证据） |
| `yandex-results.pdf` | Yandex 搜索结果页截图（交叉核查证据，Wordstat 需登录未取得展示量） |
| `5118-results.pdf` | 5118 中文关键词工具结果页截图（交叉核查证据） |

## 本地运行

```bash
python generate.py
```

运行后同目录会生成 `index.html`、`faq.html`、`checklist.html`、`blog.html`
和 6 个金字塔页面，共十个页面，双击用浏览器打开就能看。
想改内容（换个景点、改一句话）时，只改 `generate.py` 数据区的文字，
再运行一次脚本，页面就更新了。

## 关键词优化（2026-11-19 晚，按老师分享会要求做）

按老师清单的三步顺序执行：① 用 Google Trends 查热度 → ② 筛选两组关键词 →
③ 自然布置到网站上。完整过程和选词依据见 `keyword-report.md`，
工具截图在 `trends-short-tail.pdf`、`trends-long-tail.pdf`、`yandex-results.pdf` 和 `5118-results.pdf`。

- 短尾组（1–2 个词）：Minsk（Trends 平均 61）、Belarus travel（4）、Minsk travel（1）、Minsk guide（1）
- 长尾组（3–5 个词）：best places in Minsk（4）、things to do in Minsk（3）、Minsk city guide（2）
- 筛掉的词（Trends 平均 0、无数据）：visit Minsk、Minsk travel guide、Minsk 3 day itinerary
- 布置位置：标题标签 + H1 + 页脚（Minsk city guide / Minsk guide）、H2 景点标题（best places in Minsk）、
  Meta 描述 + 景点导语（things to do in Minsk）、首段正文（Minsk travel / Belarus travel）
- 合规：每个词在可见内容中只出现 1–2 次，无堆砌、无隐藏文字

## 两个新功能（2026-11-26，同类型旅游网站没有的功能）

1. **我的行程规划器（My Minsk Planner）**：同类型网站只有写死的固定行程，
   这个让访客自己勾选景点和美食、选天数与每天乘车次数，自动算出总花费
   （BYN 与 CNY 一起显示），选择存在浏览器 `localStorage` 里，刷新后还在，
   点 "Clear my plan" 清空。门票与餐价是 2026 年 11 月约数，页面上有注明；
   交通按地铁单程 1.25 BYN 算（2026-11-25 起调价），汇率按 1 BYN ≈ 2.23 CNY。
   代码在 `generate.py` 的 `JS_PLANNER` 与 `render_planner()` 里。
2. **中国游客生存工具包（Survival Kit for Chinese Visitors）**：英文旅游站
   基本不做这个，四个小工具放在一页：
   - 俄语常用语 10 句（俄文 + 拉丁字母读音 + 中文意思，点 Copy 复制）；
   - BYN ↔ CNY 双向换算器（汇率 1 BYN ≈ 2.23 CNY，2026-11-25 中间价）；
   - 交通票价：地铁 1.25 BYN、公交/电车/无轨电车 1.20 BYN（2026-11-25 起）；
   - 紧急电话：警察 102、救护车 103、消防 101，中国大使馆领保电话
     +375-29-6286868（24 小时）、证件咨询 +375-17-3117555，
     馆址 67A Pobediteley Avenue（信息来自大使馆官网）。
   代码在 `generate.py` 的 `JS_KIT` 与 `render_kit()` 里，数据在数据区。

## 基石内容金字塔（2026-12-04，老师录音新任务）

老师的要求：每个主题做一个内容金字塔 —— 塔尖是一篇总述性的基石文章
（cornerstone），下面挂更具体、更详细的支撑文章，支撑文章链回基石文章；
两个主题的金字塔互相独立，之间不加链接。选了站里内容最丰富的两个主题：

- **景点金字塔**：1 级基石 `sights-guide.html`（六处景点分三组总述）→
  2 级支撑 `sights-old-town.html`（老城区步行路线，更具体）→
  3 级支撑 `sights-landmarks.html`（独立广场、胜利广场、国家图书馆、明斯克门，详细）。
- **美食金字塔**：1 级基石 `foods-guide.html`（四样必吃总述）→
  2 级支撑 `foods-dishes.html`（三道主菜 + 克瓦斯，逐个细说，更具体）→
  3 级支撑 `foods-eating-out.html`（价格、地点、点餐用语、付款，详细）。

结构：三级逐级往下链、逐级链回上一级；基石页进导航栏（全站可见），
2、3 级页不进导航，只从上一级链入，页面顶部有面包屑显示三级位置；
内容只用站里已有的数据（景点、美食、行程、贴士、常用语、票价），不编新事实。
2026-12-04 晚按老师要求给三级页面加了细节：基石页每处景点、每样菜都单列一行
（配标签、地铁、价格），老城区步行加了每站看点与实用信息，大地标每处加了
"what to look for" 与"怎么串起来"，外出就餐加了价格表与 7 句点餐俄语。
首页的景点、美食两节各链向自己的基石页。两个金字塔的正文之间没有任何
链接（已用脚本核查过）。正文只用站里已有的数据，不编新事实。

## 在哪买中国菜（2026-11-26 新增）

生存工具包的延伸：很多中国游客和留学生到明斯克最想知道去哪买中国菜。
新加了一节 "Where to Buy Chinese Food"，4 家店（HoGo 好购 Октябрьская 6 号、
Китайский фонарик 科马罗夫卡市场、Тимирязева 129/1 日达诺维奇市场、
Джунь Юэ 莫吉廖夫斯卡亚 5 号地下小店），每家给地址、营业时间、电话、
卖什么、最近地铁；下面还有 4 条提醒（能买到什么、价格比国内贵、
新鲜中国青菜最难找、小店营业时间先电话确认）。地址电话来自 hogo.by、
2ГИС、Yandex Maps 与 koko.by，2026-11-26 核查。代码在 `render_chinese_food()`，
数据在 `CHINESE_STORES` 与 `CHINESE_FOOD_TIPS`。

## 访客档案：按国家/地区动态呈现内容（2026-12-10，老师新要求）

老师的要求：网页要根据访客的国籍 / 文化背景呈现不同内容（比如穆斯林
访客怎么呈现、有哪些禁忌），按访客的地理位置动态更改。实现方式是
访客在导航栏自选国家 / 地区（手动选择器，不用自动定位——静态站没有
服务器，自动定位要调外部接口、不稳定；手动选最稳，老师也认）：

- 导航栏新增 “🌍 Where are you from?” 下拉框，选项：Europe / elsewhere
  （默认版，就是现有内容）、China （中国）、Muslim-majority country、
  India （印度）。选择存在浏览器 `localStorage`（`minsk-visitor-profile`），
  换页、刷新后保持。
- 首页：按所选档案显示一个欢迎提示框（欢迎语 + 贴士 + 禁忌）。
- 美食三页（基石 + 两篇支撑）：每道菜标是否适合该档案（✓ 能吃 / ⚠ 问清楚
  再吃 / ✗ 避开），每档案一个“能吃什么 / 避开什么”小节，含点餐俄语和
  已核实的餐厅（清真：Halal Doner、Ramiz、Iskender；中餐：Yangtze、
  Tan Chao、Gu Xiang；印度：Taj；清真寺：Minsk Cathedral Mosque,
  Griboyedov St 29）。
- 景点三页：轻量提示（祈祷场所、教堂着装与拍照礼仪等）。
- FAQ：新增 1 条“我是中国 / 穆斯林国家 / 印度游客，这个指南适合我吗？”。
- 现有文字一字未动，只新增内容块；首页 8 个栏目结构不变；金字塔链路
  不变，两个金字塔之间仍零交叉链接（档案内容块里不放跨页链接）。
- 代码在 `generate.py` 的 `PROFILES`、`PROFILE_WELCOME`、
  `PROFILE_FOOD`、`PROFILE_SIGHTS`、`FOOD_FIT` 数据区，
  `JS_PROFILE`（切换逻辑）与 `render_profile_welcome()` /
  `render_profile_food()` / `render_profile_sights()` 渲染函数里；
  选择器在 `render_nav()`，每页都加载 `JS_PROFILE`。

演示给老师：打开首页 → 导航栏选 “Muslim-majority country” →
首页出现穆斯林欢迎框、美食卡片出现 ✓/⚠/✗ 标注 → 点进 Food guide，
同一档案的“能吃什么”小节还在（localStorage 跨页保持）→
再选 “China” 或 “India”，内容跟着变；选回 “Europe / elsewhere”
回到默认版。

## 访问计数器（2026-11-20，按老师新要求）

老师要求加两个计数器，都已加上：

1. **自己写的 JavaScript 计数器**：用浏览器 `localStorage` 记访问次数，
   每次打开页面加 1，显示在页脚（"Visits from this browser: N"）。
   代码在 `generate.py` 的 `JS_COUNTER` 里，只记当前浏览器里的次数，
   换浏览器或清缓存会重新计数。
2. **Yandex Metrica 计数器**（知名 API）：Yandex 官方标准代码在页面 `<head>` 里，
   统计全站访问量（访问、来源、点击热图等），数据在 Metrica 后台看。

**Metrica 已启用：** 计数器 "Minsk City Guide" 已在
<https://metrica.yandex.com/> 创建，编号 **114398400**，
网站地址 `chengxiangsun21-rgb.github.io`，已填进 `generate.py` 的
`YANDEX_METRIKA_ID` 并重新生成了 `index.html`。
上传后在 Metrica 里点 "Check tag" 可验证计数器是否被检测到；
数据在 Metrica 后台查看。换计数器时改 `YANDEX_METRIKA_ID`，
重新运行脚本、重新上传即可。

## 发布到 GitHub Pages（免费，不用敲命令行）

1. 打开 <https://github.com>，注册并登录账号（免费）。
2. 点右上角 `+` → `New repository`，仓库名填 `minsk-guide`，
   选 Public（公开），点 `Create repository`。
3. 空仓库没有 `Add file` 按钮：在页面中间深蓝色 `Quick setup` 框里点
   `uploading an existing file`，把文件夹里的网站文件
   （`index.html`、`faq.html`、`checklist.html`、`blog.html`、
   `sights-guide.html`、`sights-old-town.html`、`sights-landmarks.html`、
   `foods-guide.html`、`foods-dishes.html`、`foods-eating-out.html`、
   `sitemap.xml`、`generate.py`、`README.md`）
   一起拖进去，点 `Commit changes`。
   （`keyword-report.md` 和两张 Trends 截图是课堂展示材料，不用上传。）
   （传完之后仓库里有文件了，以后才会出现 `Add file` 按钮。）
   已有仓库要更新时：打开仓库点 `Add file` → `Upload files`，
   重新上传改过的文件即可。
4. 点仓库上方的 `Settings` → 左侧 `Pages`。
5. `Build and deployment` 下的 Source 选 `Deploy from a branch`，
   Branch 选 `main`，文件夹选 `/ (root)`，点 `Save`。
6. 等 1–2 分钟，刷新 Pages 页面，会看到一行绿色提示和你的网址：
   `https://chengxiangsun21-rgb.github.io/minsk-guide/`
   把这个链接交给老师就可以了。

## 备选免费平台

- **Netlify Drop**：打开 <https://app.netlify.com/drop>，
  把装有 `index.html` 的文件夹拖进去，立刻得到一个网址（需要注册账号）。
- **Vercel**：<https://vercel.com> 注册后导入项目或直接拖文件夹部署，
  同样免费，步骤和 Netlify 类似。

## 页面功能

- 响应式布局：电脑和手机打开都正常显示。
- 景点卡片带星标收藏按钮，点一下收藏，刷新页面后还在
  （用浏览器 localStorage 记住选择）。
- 行程规划器：勾选景点/美食 + 天数/乘车次数，自动算总花费（BYN 与 CNY），
  选择存浏览器里，刷新后还在。
- 中国游客生存工具包：俄语常用语点按复制、BYN ↔ CNY 换算器、
  交通票价、紧急电话。
- 在哪买中国菜：4 家中国食品店（地址、营业时间、电话、最近地铁）
  加 4 条买菜提醒。
- 访客档案：导航栏选国家 / 地区，首页、美食页、景点页的内容跟着变
  （吃什么、避开什么、禁忌、祈祷场所），选择存浏览器里，换页后保持。
- 页脚有访问计数器：自己写的 JavaScript 计数器，显示当前浏览器的访问次数。
- Yandex Metrica 计数器代码在页面 `<head>` 里（填入自己的计数器编号后生效）。
- 单文件、无外部图片或字体：离线也能完整显示（Metrica 脚本加载不到时
  只是不统计，不影响页面显示）。
