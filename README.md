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

## 访客个性化大升级：按国家代码的地区组合配置（2026-12-10 晚，老师要求的第 3 点）

上一版（同日白天）只有 4 个档案、内容较少，换了选项在 checklist / blog
两页上完全看不出变化。这次升级只加法、不改现有内容：

- **地区组（国家代码写死）**：东欧区 BY + RU + UA + PL + LT + LV + EE；
  西欧区是 38 国免签名单的其余 34 国（DE、FR、GB、IT、ES、NL、AT、CH、
  SE、NO、DK、FI、BE、IE、PT、GR、CZ、HU、SK、HR、RO、BG、SI、MT、LU、
  IS、LI、MC、AD、SM、VA、BA、MK、CY；PL、LT、LV、EE 在东欧区）；美洲区
  US + CA + BR + MX + AR + CL + UY + PE + CO + VE + EC；中东区 TR + SA +
  AE + EG + IL + QA + KW + BH + JO + LB + OM + IQ + IR + YE + AZ；亚洲区
  CN + JP + KR + IN + SG + TH + ID + MY + VN + PH + KZ + UZ + KG + TJ +
  TM + MN + PK + AF + BD。
  再加一个跨地区的**穆斯林国家组**（TR、SA、AE、EG、ID、MY、KZ、UZ、
  KG、TJ、TM、QA、KW、BH、JO、LB、OM、IQ、IR、AZ、PK、AF、BD），用于清真内容。
- **选择器改成国家下拉框**：按地区分组（optgroup）列出 33 个常见国家，
  每个国家带代码；选后导航栏选择器旁边显示徽章，如 `CN · 亚洲区`、
  `TR · 中东区 + 穆斯林组`，默认项显示 `默认版 · Europe / elsewhere`。
  仍用手动选择，**没有加 IP 自动识别**。
- **切换逻辑**：内容块按地区组（`data-region`）和文化组（`data-profile`）
  打标签，JS 按所选国家映射到地区组再控制显隐；一个国家可同时属于一个
  地区组和一个文化组（如 TR = 中东区 + 穆斯林组），两组内容块都显示；
  默认项什么额外块都不显示。localStorage 里存国家代码（key 不变，
  仍是 `minsk-visitor-profile`）；旧存值 china / muslim / india 映射到
  CN / TR / IN，非法值回落默认。刷新、换页后恢复。
- **内容大幅增加**：首页每个地区/文化组各一个欢迎框（签证、语言、货币
  支付、交通、紧急电话，5–6 条；中国/穆斯林/印度三组在旧框基础上各加
  2 条）；美食三页每组一个“能吃什么 / 避开什么”小节（共 8 组），每道菜
  对 8 组都打 ✓/⚠/✗ 标注（4 道菜 × 8 组 = 32 条）；景点三页每组提示
  4–5 条（共 8 组）；checklist 页新增“出发前按你的地区准备”（8 组，
  每组 3–4 条）；blog 页每组一段访客提示（8 组）；FAQ 从 9 条加到 12 条
  （新增签证、清真/素食、支付各 1 条）。现在 10 个页面换了选项都有变化。
- **事实核实（2026-12-10 web search）**：38 个欧洲国家 30 天免签至
  2027-12-31（PL/LT/LV 90 天，需 €10,000 医疗保险、住满 10 天要登记、
  免签不可续去俄罗斯）——白俄罗斯外交部 mfa.gov.by；中国 30 天/次、
  每年 90 天（FAQ 第 1 条已有说法）；俄罗斯自由流动；土耳其 30 天；
  加拿大/日本/韩国/新加坡/印尼/马来西亚/沙特/阿联酋经机场 30 天免签；
  巴西 90 天、墨西哥经机场 30 天；美国不在免签名单内，需提前办电子签
  （2025 年 3 月起对 67 国开放）；印度/埃及经机场免签须另持有效多次
  申根签；哈萨克斯坦/乌兹别克斯坦 90 天；泰国、越南写的是“出行前确认
  是否需要签证或电子签”。不确定的政策一律没写死天数。
  来源：mfa.gov.by/en/visa/freemove/europe/、
  en.wikipedia.org/wiki/Visa_policy_of_Belarus、
  blog.wego.com/belarus-visa-free-countries/。
- **验证**：重新生成全部 10 页；`node --check` 验过每页全部内联 JS；
  diff 确认现有文字只增不改（删掉的行只是旧选择器、旧 JS 和被原样重写
  的旧内容块）；用 node + DOM 桩实测 26 项切换逻辑全过（CN → 亚洲区 +
  中国组、BY/RU → 东欧区、TR → 中东区 + 穆斯林组、回默认、非法存值回
  落、刷新恢复、旧存值 china/muslim/india 映射）；两个金字塔正文之间仍
  零交叉链接（新内容块里没有任何跨页链接）。
- 代码在 `generate.py` 的 `REGION_GROUPS`、`CULTURE_GROUPS`、
  `COUNTRY_OPTIONS`、`LEGACY_PROFILE_MAP`、`REGION_WELCOME` /
  `REGION_FOOD` / `REGION_SIGHTS`、`CHECKLIST_BOXES`、`BLOG_BOXES`、
  `WELCOME_BOXES` / `FOOD_BOXES` / `SIGHTS_BOXES`、`JS_PROFILE`、
  `render_group_boxes()`、`profile_top()` / `profile_bottom()`、
  `render_nav()` 里；FAQ 新增 3 条在 `FAQS` 末尾。

演示给老师：打开首页 → 导航栏选 “China (CN)” → 徽章显示 `CN · 亚洲区`，
首页出现亚洲区欢迎框 + 中国组欢迎框，美食卡片出现 8 组标注 → 点进
Food guide，同一国家的“能吃什么”小节还在（localStorage 跨页保持）→
再选 “Türkiye (TR)”，徽章变 `TR · 中东区 + 穆斯林组`，清真内容跟着变；
选回 “Europe / elsewhere (default)” 回到默认版。
- Yandex Metrica 计数器代码在页面 `<head>` 里（填入自己的计数器编号后生效）。
- 单文件、无外部图片或字体：离线也能完整显示（Metrica 脚本加载不到时
  只是不统计，不影响页面显示）。

## 2026-12-10 晚：Geo-IP 自动检测（老师新要求）

- 页面打开时自动通过 IP 判断访客国家代码：浏览器端 `fetch` 调免费
  IP 地理接口（主接口 **ipwho.is**，备用 **ipapi.co**，均 HTTPS、免 key，
  2026-12-10 实测 ipwho.is 正常返回 `country_code`；ipapi.co 在本机
  已被限流——共享出口 IP 额度用完，在访客自己 IP 上一般可用，故只作备用），
  再映射到已有的地区组，自动显示对应内容、自动把选择器和徽章设成检测
  到的国家。静态站没有服务器，全靠浏览器端完成。
- 优先级：地址栏 `?country=XX` 参数 > localStorage 手动选择 >
  IP 自动检测 > 默认版。手动改选择器会覆盖自动结果并存入 localStorage；
  旧版没有来源标记的存值一律当作手动选择保留，不被自动检测覆盖。
- 徽章区分显示：自动检测到的显示“已自动检测：CN · 亚洲区”，手动选的
  只显示“CN · 亚洲区”。检测到的国家不在下拉框 33 国里时，JS 会动态加
  一个选项。来源标记存在 `minsk-visitor-source`（manual / auto）。
- 回落逻辑：接口失败、HTTP 非 200、返回无 `country_code`、国家代码不在
  任何地区组、超时（3 秒总超时，主备共用）时，全部静默回落——先按已存值
  或默认版显示，页面绝不报错、不空白；选择器始终可以手动用。
- 隐私说明：检测只向接口服务发一次普通的 IP 查询请求（IP 本身就是接口
  判断国家所用的依据），不发送姓名、账号等任何个人信息。
- 验证：`node --check` 验过全部 10 页内联 JS；diff 确认现有文字只改了
  JS 块（其余一字未动）；node + DOM 桩 + mock fetch 实测 33 项全过
  （CN/TR 自动应用、接口失败与超时回落、手动选择不被覆盖、
  `?country=US` 覆盖 IP 结果、非法值回落、旧版存值保留、主备切换、
  不在下拉框的国家动态加选项、手动覆盖自动结果）。
- 给老师演示：直接打开首页就会自动检测（徽章显示“已自动检测：XX · 某区”）；
  想演示其他国家，在地址栏后面加参数，例如
  `index.html?country=CN`、`index.html?country=TR`、
  `index.html?country=US`，打开就是对应国家的内容，换页后参数不带走、
  按手动选择/自动检测继续。

## 2026-12-11：多语言切换（英语 / 俄语 / 中文，手动切换）

- 导航栏国家下拉框旁边新增 “🌐 Language / Язык / 语言” 下拉框，
  10 个页面都有。切换是**纯手动**：选国家不会自动换语言，也不按 IP
  判断语言。选择存浏览器 `localStorage`（key `minsk-language`），
  换页、刷新后保持；地址栏支持 `?lang=en|ru|zh` 参数，优先级：
  `?lang=` 参数 > localStorage 手动选择 > 默认英文。切换后更新
  `<html lang>` 属性和页面标题（`<title>`）。2026-12-11 晚修复：
  `?lang=` 参数打开页面时也会把语言存入 localStorage，否则点站内
  链接换页后语言会弹回英文（下拉框切换一直是存的，不受影响）。
- 翻译范围：导航、页脚、首页 hero、首页 8 个栏目、子页标题和导语、
  FAQ 问答、清单分组和条目、生存工具包、美食/景点名称和简介、
  规划器/反馈表/收藏等交互文案、按地区组分的欢迎框和美食标注、
  金字塔面包屑和上下级链接盒、博客标题/摘要/日期。共 **500 条**
  （词典 `I18N`，英/俄/中三种语言都有值，无空值）。
- 专名处理：景点/美食名保留原文并给出常用译名（如 Draniki →
  Драники / 土豆饼）。俄语和中文按旅游指南语气写，检查过占位符
  `{n}`、`{done}` 等和 HTML 标签原样保留。
- 技术路线：客户端词典。`generate.py` 仍是唯一来源，词典嵌进每个页面
  的第一个 `<script>`（`JS_I18N`，`js_i18n_script()` 生成）；页面元素
  打 `data-i18n`（换文字）、`data-i18n-html`（换带标签的内容）、
  `data-i18n-ph`（换输入框提示）标记，切换时 JS 按标记替换；动态文案
  （收藏数、规划器总价、清单进度、反馈列表）由各自脚本在切换后重渲染
  （`window.__refreshFavs` / `__calcPlan` / `__updateCheck` /
  `__renderFeedback`）。国家个性化（`JS_PROFILE`）一字未动，语言选择
  与国家选择互不影响（不同的 localStorage key）。
- **仍显示英文的内容（回落清单）**：3 篇博客正文（`blog_0/1/2_body`，
  长文，只翻了标题/摘要/日期）；6 篇金字塔文章的正文段落
  （`sights-guide`、`sights-old-town`、`sights-landmarks`、
  `foods-guide`、`foods-dishes`、`foods-eating-out` 的 `<h3>`/`<p>`/
  `<ul>` 正文，标题和导语已翻译）；专名与数字本身：景点本地名
  （如 Площадь Победы）、中国食品店名/地址/电话/营业时间、国家下拉框
  里的国家英文名与地区组中文标签（`东欧区` 等，2026-12-10 既有设计，
  未动）、货币代码 BYN/CNY、页眉 `MINSK · BELARUS` 与站名。
- 翻译工作文件在 `../i18n-work/`（不在仓库上传包里）：`extract_i18n.py`
  （从 `generate.py` 抽取 500 条英文进 `src/*.json`）、`out/*.json`
  （俄/中译文）、`merge_i18n.py`（校验占位符与标签后合并进
  `generate.py` 的 `I18N` 词典）、`check_i18n_coverage.py`（对照生成
  的 10 页核查 key 完整性）、`test_i18n_switch.js`（Node + DOM 桩，
  26 项切换逻辑全过：默认英文、localStorage、`?lang=` 优先级、非法值
  回落、下拉框切换存值、语言与国家互不干扰、`<html lang>` 与标题跟随、
  `{n}` 占位符替换）。另有 `node --check` 验过 10 页全部 35 段内联 JS。
- 演示给老师：打开首页 → 导航栏选 “Русский” 或 “中文”，整页跟着变；
  想直接看某语言，在地址栏后面加参数，例如
  `index.html?lang=ru`、`index.html?lang=zh`。
