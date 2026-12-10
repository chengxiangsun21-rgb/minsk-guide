#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
明斯克城市漫游指南 —— 网页生成器（英文版）

作业说明：用 Python 生成一个主题网页（静态 HTML），再发布到免费平台。
运行方式（无需安装任何第三方库，Python 3 自带环境即可）：
    python generate.py
运行后会在同目录生成 index.html，直接用浏览器打开即可查看，
也可以把 index.html 上传到 GitHub Pages 等免费平台发布。

关键词优化（2026-11-19 晚，按老师分享会的要求）：
    先用 Google Trends 查热度，筛选出短尾组（Minsk / Belarus travel /
    Minsk travel / Minsk guide）和长尾组（best places in Minsk /
    things to do in Minsk / Minsk city guide），再自然布置到标题、描述、
    H2 和正文里；全部可见布置，无隐藏文字、无堆砌。详见 keyword-report.md。

访问计数器（2026-11-20，按老师新要求）：
    两个计数器：① 自己写的 JavaScript 计数器（localStorage 记当前浏览器
    的访问次数，显示在页脚）；② Yandex Metrica 计数器（知名 API，
    统计全站访问量）。Metrica 需要自己的计数器编号，见 YANDEX_METRIKA_ID。

两个新功能（2026-11-26，同类型旅游网站没有的功能）：
    ① “我的行程规划器”：勾选景点和美食、选天数与每天乘车次数，
    自动算出总花费（BYN 与 CNY），选择存 localStorage，刷新后还在。
    ② “中国游客生存工具包”：俄语常用语（拉丁字母读音、点按复制）、
    BYN ↔ CNY 换算器、交通票价、紧急电话。数据在文件的数据区里。

三个新栏目（2026-12-03，老师黑板上的新任务）：
    ① FAQ + Feedback page：常见问题（可折叠）+ 留言反馈表，
    反馈存在 localStorage 里，本页直接显示（静态站，没有服务器）。
    ② CheckList：行前准备清单，分证件 / 钱 / 衣服 / 电子产品 /
    健康杂物五组，勾选进度实时显示，同样存 localStorage。
    ③ Blog：三篇明斯克游记短文，可展开阅读。

基石内容金字塔（2026-12-04，老师录音新任务）：
    每个主题一个三级内容金字塔：1 级是总述性的基石文章，2 级是更具体
    的支撑文章，3 级是详细的支撑文章，逐级往下链、逐级链回上一级；
    两个主题的金字塔互相独立，之间不加链接。选了景点和美食两个主题，
    各 1 篇基石 + 2 篇支撑，共 6 个新页面；基石页进导航栏，2、3 级页
    面包屑显示三级位置。

实现思路：
    内容（景点 / 美食 / 行程 / 贴士）全部写成 Python 的列表和字典，
    再由 render_* 函数拼成 HTML，最后由 build_page() 组装成完整页面。
    想改内容时只改下面的数据区，不用动 HTML 模板。
"""

import html
from pathlib import Path

# ---------------------------------------------------------------- 网站信息
# 标题标签：就是长尾关键词 Minsk city guide 本身（上周原版标题，今晚任务直接沿用）。
PAGE_TITLE = "Minsk City Guide"
# meta 描述：143 个字符，自然包含长尾词 things to do in Minsk（老师清单里“描述”是关键词布置位置之一）。
META_DESCRIPTION = (
    "Planning a trip to Minsk? Discover the best things to do in Minsk: "
    "Independence Square, the National Library, local food and a 3-day itinerary."
)

# ---------------------------------------------------------------- 计数器
# Yandex Metrica 计数器编号：2026-11-20 在 metrica.yandex.com 创建，
# 计数器名 "Minsk City Guide"，网站地址 chengxiangsun21-rgb.github.io，
# 编号 114398400。换计数器时改这里，重新运行脚本、重新上传 index.html 即可。
YANDEX_METRIKA_ID = "114398400"

# ---------------------------------------------------------------- 数据区
# 页面基本信息（页面内容为英文，页脚保留一行中文城市名作为点缀）
CITY = {
    "name": "Minsk",
    "name_zh": "明斯克",
    "tagline": "The capital of Belarus · A green city on the Svislach River",
    "intro": (
        "Minsk is the capital and largest city of Belarus, home to nearly "
        "two million people on the banks of the Svislach River. Wide Stalinist "
        "avenues, Soviet-era metro stations, post-war memorial squares and old "
        "churches tucked into the lanes of the Upper Town give the city its "
        "unusual character — and make it a natural first stop for Belarus travel. "
        "For most Minsk travel plans, two or three days is enough to see the best of it."
    ),
}

# 城市速览（事实卡片）
FACTS = [
    ("Population", "Around 2 million"),
    ("Currency", "Belarusian Ruble (BYN)"),
    ("Languages", "Russian, Belarusian"),
    ("Metro", "3 lines"),
    ("Best season", "May – September"),
    ("Time zone", "UTC+3"),
]

# 必去景点：英文名 / 当地名 / 标签 / 简介 / 地铁
SIGHTS = [
    {
        "name": "Independence Square & the Red Church",
        "name_local": "Ploshcha Niezalezhnastsi",
        "tag": "City landmark",
        "desc": (
            "One of the largest squares in Europe, flanked by the House of "
            "Government from the early 1930s and the main building of Belarusian "
            "State University. On its western corner stands the Church of Saints "
            "Simon and Helena, built of dark red brick in 1905–1910 — the most "
            "photographed building in Minsk."
        ),
        "metro": "Metro Line 1 · Ploshcha Lenina station",
        "price": 0,
    },
    {
        "name": "Victory Square",
        "name_local": "Ploshcha Peramohi",
        "tag": "Memorial",
        "desc": (
            "Minsk's main WWII memorial: a tall granite obelisk crowned with the "
            "Order of Victory, an eternal flame burning at its foot, and an "
            "underground hall of memory whose walls carry the names of decorated "
            "soldiers and partisans."
        ),
        "metro": "Metro Line 1 · Ploshcha Peramohi station",
        "price": 0,
    },
    {
        "name": "Island of Tears",
        "name_local": "Ostrov Slyoz",
        "tag": "Memorial",
        "desc": (
            "A small artificial island in the Svislach, reached by a footbridge "
            "from Trinity Suburb. Its memorial complex honours the Belarusian "
            "soldiers who died in the Soviet–Afghan War of 1979–1989; the weeping "
            "angel statue is the island's most moving sight."
        ),
        "metro": "On foot: footbridge from Trinity Suburb",
        "price": 0,
    },
    {
        "name": "National Library of Belarus",
        "name_local": "Natsionalnaya Biblioteka",
        "tag": "Architectural wonder",
        "desc": (
            "A glass rhombicuboctahedron opened in 2006, rising more than twenty "
            "storeys high and changing colour after dark — Minsk's most futuristic "
            "landmark. The top-floor observation deck gives a panoramic view over "
            "the whole city."
        ),
        "metro": "Metro Line 1 · Uschod station",
        "price": 10,
    },
    {
        "name": "Upper Town & Freedom Square",
        "name_local": "Verkhni Gorod",
        "tag": "Old town walk",
        "desc": (
            "The closest Minsk comes to an old town: the medieval market square, "
            "the city hall, and the blue-and-white Holy Spirit Cathedral, part of "
            "a 17th-century monastery. One of the few pockets of pre-war Minsk "
            "still standing — best wandered at dusk."
        ),
        "metro": "Metro Line 2 · Nyamiha station",
        "price": 0,
    },
    {
        "name": "Minsk Gate",
        "name_local": "Minskaya Brama",
        "tag": "City landmark",
        "desc": (
            "Twin eleven-storey towers in Stalinist Empire style, completed in "
            "1953 to greet every traveller arriving by train. One tower carries "
            "the largest clock in Belarus — many visitors take their first Minsk "
            "photo right here."
        ),
        "metro": "Metro Line 1 · Ploshcha Lenina station",
        "price": 0,
    },
]

# 必吃美食：名字 / 简介
FOODS = [
    (
        "Draniki (Potato Pancakes)",
        "The national dish: grated potato fried until golden and crisp outside, "
        "soft inside. Always with a spoonful of sour cream.",
        12,
    ),
    (
        "Borscht",
        "A deep-red beetroot soup served with sour cream and dark bread — "
        "the warmest thing you can eat on a cold day.",
        9,
    ),
    (
        "Kvass",
        "A lightly sweet, slightly fizzy drink fermented from dark bread. "
        "Sold on street corners in summer for a couple of rubles a cup.",
        3,
    ),
    (
        "Kolduny (Belarusian Dumplings)",
        "Hearty meat-filled dumplings served with butter and sour cream. "
        "Made for the end of a long day of walking.",
        14,
    ),
]

# 三日行程：每天的标题与安排
ITINERARY = [
    (
        "Day 1 · The main axis",
        "Independence Square → the Red Church → a walk down Independence Avenue "
        "→ Victory Square → sunset in Gorky Park",
    ),
    (
        "Day 2 · History & the old town",
        "Museum of the Great Patriotic War → Island of Tears → Trinity Suburb "
        "→ the Upper Town → dinner on Freedom Square",
    ),
    (
        "Day 3 · Views & souvenirs",
        "National Library observation deck → a stroll around the Opera Theatre "
        "→ the central market for souvenirs → draniki at a local restaurant",
    ),
]

# 实用贴士
TIPS = [
    "The metro has 3 lines covering the centre and is cheap; Line 1 runs under "
    "Independence Avenue, which makes it the easiest way to explore the main axis.",
    "The currency is the Belarusian ruble (BYN). Cards are widely accepted in "
    "malls, but keep some cash for small shops and museum tickets.",
    "Plugs are type C / F, 220V — bring an adapter if your devices use a different plug.",
    "May to September is the best time for walking; winters are long and cold, "
    "so dress warmly.",
    "Russian is the everyday language; younger people speak some English. "
    "A couple of Russian phrases for directions go a long way.",
]

# ---------------------------------------------------------------- 两个新功能（2026-11-26）
# 功能一“我的行程规划器”与功能二“中国游客生存工具包”共用的数据。
# 价格均为 2026 年 11 月的约数，仅供行程预算参考，出行前请以现场标价为准。
# 汇率：1 BYN ≈ 2.23 CNY（2026-11-25，exchange-rates.org / Wise 中间价约 2.22–2.23）。
EXCHANGE_RATE = 2.23  # 1 BYN = 2.23 CNY（约数，2026-11-25）
METRO_FARE = 1.25   # 地铁单程票价（2026-11-25 起调价）
GROUND_FARE = 1.20  # 公交 / 电车 / 无轨电车单程票价（2026-11-25 起调价）

# 俄语常用语：俄文 / 拉丁字母读音 / 中文意思
PHRASES = [
    ("Здравствуйте", "Zdravstvuyte", "你好（正式）"),
    ("Спасибо", "Spasibo", "谢谢"),
    ("Пожалуйста", "Pozhalusta", "请 / 不客气"),
    ("Сколько это стоит?", "Skol'ko eto stoit?", "这个多少钱？"),
    ("Где находится…?", "Gde nakhoditsya…?", "……在哪里？"),
    ("Счёт, пожалуйста", "Schyot, pozhalusta", "请买单"),
    ("Я не понимаю", "Ya ne ponimayu", "我听不懂"),
    ("Вы говорите по-английски?", "Vy govorite po-angliyski?", "你会说英语吗？"),
    ("Помогите!", "Pomogite!", "救命！/ 帮帮我！"),
    ("До свидания", "Do svidaniya", "再见"),
]

# 交通票价（2026-11-25 起）
FARES = [
    ("Metro — single ride", "1.25 BYN"),
    ("Bus / tram / trolleybus — single ride", "1.20 BYN"),
]

# 紧急电话：名称 / 号码 / 备注
# 中国大使馆信息来自中国驻白俄罗斯大使馆官网（by.china-embassy.gov.cn，
# 2025-06-06 更新）：新馆址 67A Pobediteley Avenue，领保电话 24 小时开通。
EMERGENCY = [
    ("Police", "102", ""),
    ("Ambulance", "103", ""),
    ("Fire", "101", ""),
    ("Chinese Embassy — consular protection (24h)", "+375-29-6286868", "Call first in an emergency"),
    ("Chinese Embassy — consular inquiries (Chinese)", "+375-17-3117555", "Mon–Fri 14:00–18:00 Minsk time"),
    ("Chinese Embassy address", "67A Pobediteley Avenue, Minsk", "Consular office: Mon / Wed / Fri 09:00–11:30"),
]

# 在哪买中国菜：店名 / 地址 / 营业时间 / 电话 / 卖什么 / 最近地铁
# 信息来自 hogo.by、2ГИС、Yandex Maps 与 koko.by（2026-11-26 核查）；
# 小店的营业时间以现场为准，出行前最好先打电话确认。
CHINESE_STORES = [
    {
        "name": "HoGo （好购）",
        "tag": "Biggest Chinese grocery",
        "address": "ul. Oktyabrskaya, 6",
        "hours": "Daily 10:00–22:00",
        "phone": "+375 29 566-61-11 (Russian) · +375 29 883-86-66 (Chinese)",
        "desc": (
            "Minsk's biggest Chinese grocery: sauces, vinegar, chilli oil, "
            "hot pot bases, noodles, rice, tofu, snacks, tea and tableware. "
            "Chinese-speaking helpline and delivery available. Website: hogo.by."
        ),
        "metro": "Metro: Ploshcha Lenina (10-min walk)",
    },
    {
        "name": "Китайский фонарик (Chinese Lantern)",
        "tag": "Inside Komarovka market",
        "address": "ul. Very Kharuzhey, 8, pavilion 127, 1st floor",
        "hours": "Open until 19:00",
        "phone": "+375 29 315-10-45",
        "desc": (
            "A Chinese grocery stall in the Komarovka covered market, plus "
            "bubble tea. Cards accepted, delivery available."
        ),
        "metro": "Metro: Ploshcha Yakuba Kolasa (530 m)",
    },
    {
        "name": "Китайские продукты (Zhdanovichi market)",
        "tag": "Wholesale prices",
        "address": "ul. Timiryazeva, 129/1, pavilion 10, 2nd floor",
        "hours": "Tue–Sun ~09:00–17:00 (Mon closed)",
        "phone": "+375 33 385-05-93",
        "desc": (
            "A big stall at the Zhdanovichi market: instant noodles, snacks, "
            "rice, soy sauce, seasonings, flour and beans — often cheaper "
            "than in the city centre, in larger packs."
        ),
        "metro": "Metro: Kamennaya Gorka, then a bus",
    },
    {
        "name": "Джунь Юэ (Jun Yue)",
        "tag": "Hidden basement shop",
        "address": "ul. Mogilevskaya, 5, building 2 (Belinvestbank courtyard)",
        "hours": "Open from 10:00",
        "phone": "—",
        "desc": (
            "The TikTok-famous hidden shop in a basement: look for the "
            "«Всё для кондитера» sign in the courtyard. Small, but full of "
            "Chinese snacks and everyday goods."
        ),
        "metro": "Metro: Instytut Kultury",
    },
]

# 买中国菜的实用提醒
CHINESE_FOOD_TIPS = [
    "What you can find: soy sauce, black vinegar, chilli oil, hot pot base, dried noodles, rice, tofu, Lao Gan Ma, instant noodles, Chinese snacks and tea.",
    "Prices are higher than in China — one local review notes the same goods cost about 3× less on Pinduoduo. Bring your favourite spices from home if you can.",
    "Fresh Chinese greens are the hardest to find — check the stalls at Komarovka market first.",
    "HoGo takes cards and delivers; most shops take cards too. Hours at the smaller shops change — call before you go.",
]

# ---------------------------------------------------------------- 三个新栏目（2026-12-03）
# FAQ：问题 / 回答。答案里的数字和政策以 2026 年 12 月为准，出行前请再核对。
FAQS = [
    (
        "Do I need a visa to visit Belarus?",
        "Chinese passport holders can stay in Belarus visa-free for up to 30 days "
        "per visit (90 days a year) under the China–Belarus agreement. Bring a "
        "valid passport, a return ticket and proof of funds. Visa rules change — "
        "check the latest requirements before you travel.",
    ),
    (
        "What currency should I bring?",
        "The Belarusian ruble (BYN). Cards are widely accepted in malls, "
        "restaurants and metro stations, but keep some cash for small shops, "
        "markets and museum tickets. Exchange cash at banks or official "
        "exchange offices — the rate is about 2.23 CNY per BYN (Nov 2026).",
    ),
    (
        "Is Minsk safe for visitors?",
        "Yes — Minsk is one of the safest capitals in Europe, day and night. "
        "Normal common sense applies: watch your belongings in crowded places "
        "and avoid unlit streets late at night.",
    ),
    (
        "What language do people speak?",
        "Russian is the everyday language (Belarusian is the other official "
        "language). English is limited outside hotels and big museums, so a few "
        "Russian phrases go a long way — see the Survival Kit below.",
    ),
    (
        "How do I get from the airport to the city?",
        "Bus 300Э runs regularly between Minsk National Airport (MSQ) and the "
        "Central Bus Station, about 40 minutes. Taxis and ride-hailing apps are "
        "also available at the terminal.",
    ),
    (
        "When is the best time to visit?",
        "May to September is the best time for walking — long days, green parks "
        "and open-air cafés. Winters are long and cold, but the city is beautiful "
        "in snow, with Christmas markets in December and an ice rink by the "
        "Palace of Sports.",
    ),
    (
        "Can I drink the tap water?",
        "Better to buy bottled water. Most locals drink bottled or filtered water, "
        "and it is cheap and sold everywhere.",
    ),
    (
        "Is there free Wi-Fi?",
        "In malls, cafés and hotels, yes. For data on the go, buy a local SIM "
        "(A1, MTS or life:)) at the airport or any phone shop — cheap and quick "
        "to set up with your passport.",
    ),
    (
        "I'm visiting from China / a Muslim-majority country / India — does this guide work for me?",
        "Yes. Use the “Where are you from?” picker in the navigation bar at the "
        "top of every page, and the guide will show tips for your trip: what you "
        "can eat and what to avoid, halal and vegetarian options, prayer places "
        "and useful phrases. Your choice is saved in your browser, so it stays "
        "on when you change pages. If you pick nothing, you see the standard version.",
    ),
    (
        "I'm not from China or Europe — do I need a visa?",
        "It depends on your passport. Citizens of 38 European states can enter "
        "visa-free for up to 30 days (until 31 December 2027); Russians travel "
        "freely; Turks for 30 days; Chinese for 30 days per visit. Citizens of "
        "Canada, Japan, South Korea, Singapore, Indonesia, Malaysia, Saudi Arabia "
        "and the UAE can enter visa-free for up to 30 days when arriving by air — "
        "Indians and Egyptians only with a valid multiple-entry EU/Schengen visa "
        "that has already been used. US passport holders need an e-visa or a visa "
        "in advance. Visa rules change — check the latest requirements before you travel.",
    ),
    (
        "I'm Muslim / vegetarian — can I eat well in Minsk?",
        "Yes, with a little planning. Formal halal certification is rare, so "
        "Turkish doner shops and Central Asian restaurants are the reliable "
        "choice — Halal Doner (Griboyedova 30), Ramiz (Galleria Minsk, 6th floor), "
        "Iskender (Komsomolskaya 34). Draniki (potato pancakes) are usually fine "
        "— ask whether they are fried in lard. Borscht is often made with meat "
        "broth — ask for a meat-free version. Kolduny are meat-filled, usually "
        "pork. Vegetarians: ask “U vas yest' vegetarianskie blyuda?” (Do you "
        "have vegetarian dishes?). The food pages mark every dish with a tick, a "
        "warning or a cross for your trip — pick your country in the navigation "
        "bar and the marks appear.",
    ),
    (
        "How should I pay — do cards work, or do I need cash?",
        "Cards (Visa/Mastercard) are widely accepted in malls, restaurants and "
        "metro stations, but keep some BYN cash for small shops, markets and "
        "museum tickets. WeChat Pay and Alipay are almost never accepted. Tell "
        "your bank you are travelling so your card is not blocked, and exchange "
        "cash at banks or official exchange offices. The rate is about 2.23 CNY "
        "per BYN (Nov 2026).",
    ),
]

# 行前准备清单：分组 / 每一项。冬天去明斯克，保暖的几项最重要。
CHECKLIST = [
    (
        "📄 Documents",
        [
            "Passport (valid for at least 6 months after your trip)",
            "Return ticket and hotel booking confirmation",
            "Travel insurance",
            "Visa — if your passport needs one (Chinese passport: visa-free up to 30 days)",
            "Paper + phone copies of passport, tickets and insurance",
        ],
    ),
    (
        "💵 Money",
        [
            "Some Belarusian rubles (BYN) in cash",
            "Bank card (Visa / Mastercard) — check it works abroad",
            "Small change for buses and market stalls",
        ],
    ),
    (
        "🧥 Clothes",
        [
            "Warm jacket — winters are well below zero",
            "Comfortable walking shoes (you will walk a lot)",
            "Rain jacket or umbrella",
            "Layers: thermal top, sweater, scarf, gloves, hat",
        ],
    ),
    (
        "🔌 Electronics",
        [
            "Phone + charger",
            "Power bank",
            "Plug adapter — Belarus uses type C / F, 220V",
            "Headphones for the flight",
        ],
    ),
    (
        "🩹 Health & extras",
        [
            "Any medicines you take regularly",
            "Sunscreen (summer) / lip balm (winter)",
            "Water bottle",
            "Snacks for the flight",
        ],
    ),
]

# 博客：标题 / 日期 / 摘要 / 正文（两到三段短文）。
BLOG_POSTS = [
    {
        "title": "My first evening in Minsk",
        "date": "28 November 2026",
        "excerpt": "Wide avenues, a quiet metro, and the best potato pancakes I have ever had.",
        "body": (
            "I arrived on a cold evening and walked straight down Independence "
            "Avenue. It is hard to describe how wide it is — eight lanes, "
            "Stalinist buildings on both sides, and almost no traffic. The metro "
            "was spotless and cheap, and the escalators seemed to go on forever.\n\n"
            "Dinner was draniki at a small place near Victory Square: golden, "
            "crisp potato pancakes with a big spoonful of sour cream. Twelve "
            "rubles, and I was full. That was the moment Minsk stopped being a "
            "name on a map and became a place I liked."
        ),
    },
    {
        "title": "The National Library at night: a diamond over the city",
        "date": "30 November 2026",
        "excerpt": "A glass rhombicuboctahedron that changes colour after dark — and the best view in town.",
        "body": (
            "By day the National Library looks like a giant glass diamond. After "
            "dark it lights up and slowly changes colour — blue, green, red — "
            "and you can see it from half the city. It is strange and wonderful "
            "at the same time.\n\n"
            "The observation deck on the top floor is worth the ten rubles. From "
            "up there Minsk looks flat, green and endless, with the Svislach "
            "river cutting through it. Go just before sunset and stay for the "
            "lights coming on."
        ),
    },
    {
        "title": "Winter is coming: what Minsk looks like in December",
        "date": "3 December 2026",
        "excerpt": "Christmas markets, an ice rink, and borscht that tastes better in the cold.",
        "body": (
            "December in Minsk is properly cold — well below zero, snow on the "
            "pavements, breath in the air. Dress for it and the city pays you "
            "back: the Christmas fair by the Palace of Sports, wooden chalets "
            "selling handmade ornaments, and the big tree on October Square.\n\n"
            "My advice: warm up with a bowl of borscht, buy a pair of felt "
            "souvenirs at the market, and skate at the outdoor rink if you dare. "
            "Winter here is not something to survive — it is half the reason to come."
        ),
    },
]

# ---------------------------------------------------------------- 访客档案（2026-12-10，老师新要求）
# 老师的要求：网页要根据访客的国籍 / 文化背景呈现不同内容（比如穆斯林
# 访客怎么呈现、有哪些禁忌），按访客的地理位置动态更改。实现：页面打开
# 时先自动检测（浏览器端 fetch 调免费 IP 接口查国家代码，无服务器也能
# 跑），访客也可以在导航栏手动选国家 / 地区；选择存 localStorage，
# 换页后保持；默认版（Europe / elsewhere）就是现有内容，不加额外块。
# 优先级：地址栏 ?country=XX 参数 > localStorage 手动选择 > IP 自动检测
# > 默认版；手动改选择器会覆盖自动结果。接口失败、超时（3 秒）、限流时
# 静默回落默认版，页面不受影响。localStorage 里除国家代码外还存一个
# 来源标记（minsk-visitor-source：manual / auto），用来区分手动选择和
# 自动检测结果；旧版没有来源标记的存值一律当作手动选择保留。
# 分组：default（欧洲 / 其他，现有内容即默认版）、china、muslim、india。
# 餐厅与清真寺名字都经过 2026-12-10 的 web search 核实（见 README）；
# 没核实的名字、地址、价格一律不写，只给通用的可操作建议（怎么问、点菜
# 时确认什么）。内容块里不放跨页 <a> 链接：金字塔页面只链本金字塔内部，
# 两个金字塔之间零交叉链接；首页欢迎框里的锚点（#kit / #chinese-food）
# 是同页跳转，不算跨页。
# 内容是作者写的 HTML 片段（和基石文章正文一样），渲染时直接插入、不转义。
# 2026-12-10 升级（老师要求的第 3 点：按国家代码的地区组合配置）：
# 地区组用国家代码写死；再加一个跨地区的穆斯林国家组（清真内容用）。
# 选择器现在是按地区分组的国家下拉框（33 个常见国家），选后导航栏旁边
# 显示国家代码 + 地区组徽章（如 CN · 亚洲区）。内容块按地区组
# （data-region）和文化组（data-profile）打标签，JS 按所选国家映射到
# 地区组再控制显隐；一个国家可以同时属于一个地区组和一个文化组
# （如 TR = 中东区 + 穆斯林组），两组的内容块都显示。默认项不显示任何
# 额外块。localStorage 里存国家代码；旧的存值 china / muslim / india
# 映射到 CN / TR / IN，非法值回落默认。签证说法以 2026-12-10 核实为准
# （来源见 README）：38 个欧洲国家 30 天免签至 2027-12-31（PL/LT/LV 90 天）；
# 中国 30 天/次、每年 90 天；俄罗斯自由流动；土耳其 30 天；美国需提前办
# 电子签；印度/埃及经机场免签须另持有效多次申根签；不确定的只写“出行前确认最新政策”。

# 地区组：地区代码 -> （中文名，[国家代码…]）。西欧区列出 38 国免签名单中除东欧四国（PL/LT/LV/EE）外的 34 国。
REGION_GROUPS = {
    "eastern-europe": ("东欧区", ["BY", "RU", "UA", "PL", "LT", "LV", "EE"]),
    "western-europe": ("西欧区", ["DE", "FR", "GB", "IT", "ES", "NL", "AT", "CH", "SE", "NO", "DK", "FI", "BE", "IE", "PT", "GR", "CZ", "HU", "SK", "HR", "RO", "BG", "SI", "MT", "LU", "IS", "LI", "MC", "AD", "SM", "VA", "BA", "MK", "CY"]),
    "americas": ("美洲区", ["US", "CA", "BR", "MX", "AR", "CL", "UY", "PE", "CO", "VE", "EC"]),
    "middle-east": ("中东区", ["TR", "SA", "AE", "EG", "IL", "QA", "KW", "BH", "JO", "LB", "OM", "IQ", "IR", "YE", "AZ"]),
    "asia": ("亚洲区", ["CN", "JP", "KR", "IN", "SG", "TH", "ID", "MY", "VN", "PH", "KZ", "UZ", "KG", "TJ", "TM", "MN", "PK", "AF", "BD"]),
}

# 跨地区文化组：穆斯林国家（用于清真内容）。成员国同时属于上面某个地区组。
MUSLIM_GROUP = ["TR", "SA", "AE", "EG", "ID", "MY", "KZ", "UZ", "KG", "TJ", "TM", "QA", "KW", "BH", "JO", "LB", "OM", "IQ", "IR", "AZ", "PK", "AF", "BD"]

# 文化组：文化代码 -> 成员国家代码。china / india 是单国文化组（内容针对性强，单独成组）。
CULTURE_GROUPS = {
    "muslim": MUSLIM_GROUP,
    "china": ["CN"],
    "india": ["IN"],
}

# 选择器里的国家下拉框：按地区分组，每组列常见国家（共 33 个）。
COUNTRY_OPTIONS = [
    ("eastern-europe", [("BY", "Belarus"), ("RU", "Russia"), ("UA", "Ukraine"), ("PL", "Poland"), ("LT", "Lithuania"), ("LV", "Latvia"), ("EE", "Estonia")]),
    ("western-europe", [("DE", "Germany"), ("FR", "France"), ("GB", "United Kingdom"), ("IT", "Italy"), ("ES", "Spain"), ("NL", "Netherlands"), ("CH", "Switzerland"), ("SE", "Sweden")]),
    ("americas", [("US", "United States"), ("CA", "Canada"), ("BR", "Brazil"), ("MX", "Mexico")]),
    ("middle-east", [("TR", "Türkiye"), ("SA", "Saudi Arabia"), ("AE", "United Arab Emirates"), ("EG", "Egypt")]),
    ("asia", [("CN", "China"), ("JP", "Japan"), ("KR", "South Korea"), ("IN", "India"), ("SG", "Singapore"), ("TH", "Thailand"), ("ID", "Indonesia"), ("MY", "Malaysia"), ("KZ", "Kazakhstan"), ("UZ", "Uzbekistan")]),
]

# 旧版 localStorage 存值（2026-12-10 第一版的档案名）-> 新版国家代码。
LEGACY_PROFILE_MAP = {"china": "CN", "muslim": "TR", "india": "IN"}

# 首页访客提示框：档案 -> （标题，[要点…]）。默认版没有提示框。
PROFILE_WELCOME = {
    "china": (
        "🇨🇳 Visiting from China? A few things made for you",
        [
            "Hot water: ask <b>Горячая вода, пожалуйста</b> (Goryachaya voda, pozhalusta) — most restaurants and hotels will bring boiled water. Buy bottled water rather than drinking from the tap.",
            "Chopsticks: ask <b>Можно палочки?</b> (Mozhno palochki?) — some restaurants have them; if not, a fork works fine.",
            "This guide already has a <b>Survival Kit for Chinese Visitors</b> below — Russian phrases, a BYN ↔ CNY converter and emergency numbers — and a list of Chinese grocery shops under <b>Where to Buy Chinese Food</b>.",
            "Hungry for a taste of home? Chinese restaurants in the centre: <b>Yangtze</b> (Ploshchad Svobody 8, 11:00–23:00), <b>Tan Chao</b> (Oktyabrskaya 19, 11:00–23:00), <b>Gu Xiang</b> (Yakuba Kolasa 37, 11:00–01:00).",
            "Payment: WeChat Pay and Alipay are almost never accepted in Minsk — bring a Visa/Mastercard or cash in BYN.",
            "Visa: Chinese passport holders can stay visa-free for up to 30 days per visit (90 days a year). Bring a valid passport, a return ticket and proof of funds — and check the latest rules before you travel.",
            "Staying connected: buy a local SIM (A1, MTS or life:)) at the airport with your passport — cheap data beats roaming. Emergency numbers: police 102, ambulance 103, fire 101; the Chinese Embassy's 24-hour consular line is +375-29-6286868.",
        ],
    ),
    "muslim": (
        "☪️ Visiting from a Muslim-majority country? Welcome — here's what to know",
        [
            "Halal food: formal halal certification is rare in Minsk. The reliable options are Turkish doner shops and Central Asian restaurants — try <b>Halal Doner</b> (Griboyedova 30, 10:00–23:00), <b>Ramiz</b> (6th floor, Galleria Minsk, Pobediteley Ave 9, 11:00–23:00) or <b>Iskender</b> (Turkish, Komsomolskaya 34).",
            "Ask before you order: <b>Это халяль?</b> (Eto halal'?) — Is this halal? <b>Здесь есть свинина?</b> (Zdes' yest' svinina?) — Is there pork in this?",
            "Prayer: <b>Minsk Cathedral Mosque</b> (29 Griboyedov St) is the city's main mosque, a short walk north of Maladzyozhnaya metro station.",
            "The four local dishes: draniki (potato — usually fine, but ask — some cafés fry in lard or serve it with meat), borscht (often made with meat broth — ask for a meat-free version), kvass (a fermented drink with a little alcohol — many visitors skip it), kolduny (meat-filled, usually pork — skip unless a halal version is offered).",
            "Alcohol is served in most restaurants and bars. In churches, dress modestly — women cover their heads inside Orthodox churches — and ask before taking photos.",
            "Money & payment: cards are widely accepted in malls and restaurants, but keep some BYN cash for small shops and markets. ATMs are easy to find in the centre.",
            "Getting around: the metro has 3 lines and a ride costs 1.25 BYN; Line 1 runs under Independence Avenue, the city's main axis. Emergency numbers: police 102, ambulance 103, fire 101.",
        ],
    ),
    "india": (
        "🇮🇳 Visiting from India? A few things made for you",
        [
            "Vegetarian food: draniki (potato pancakes) are vegetarian-friendly — ask them to confirm no meat or lard. Borscht is often made with meat broth — ask for a vegetarian version. Kolduny are meat-filled, so skip them.",
            "No beef worries here: beef is rarely in these dishes — kolduny are usually pork.",
            "Spice: Belarusian food is very mild — “spicy” here means a little black pepper. If you like heat, bring your own chilli or ask for hot sauce.",
            "Missing Indian food? <b>Taj</b> is a North Indian restaurant with a tandoor and vegetarian options (Romanovskaya Sloboda 26, 12:00–24:00, English menu available).",
            "Language: English is understood by younger people; Hindi is not spoken. A few Russian phrases help — the food pages list the ones you need to order.",
            "Visa: Indian passport holders can enter visa-free for up to 30 days only when arriving by air — and only with a valid multiple-entry EU/Schengen visa that has already been used. Otherwise apply for a visa or an e-visa before you travel, and check the latest rules.",
            "Money: cards are widely accepted, but keep some BYN cash for small shops and markets. The metro costs 1.25 BYN a ride.",
        ],
    ),
}

# 首页访客提示框（按地区组）：每个地区组一个更丰富的欢迎框（签证、语言、
# 货币支付、交通、紧急电话等实用信息）。地区组框和文化组框同时显示
# （如 CN 同时看到亚洲区框 + 中国组框）。
REGION_WELCOME = {
    "eastern-europe": (
        "🇧🇾 Visiting from Eastern Europe? Welcome — you're almost home",
        [
            "Visa: Russians travel freely under the Union State; Ukrainians can stay visa-free for up to 90 days; Poles, Lithuanians and Latvians for up to 90 days per entry; Estonians for up to 30 days per entry (90 days a year) — under the 38-country scheme, in force until 31 December 2027. Check the latest rules before you travel.",
            "Language: Russian is the everyday language here, so you will feel at home — street signs, menus and metro announcements are in Russian (and Belarusian).",
            "Getting here: Minsk is a short hop from Moscow, Kyiv, Warsaw, Vilnius and Riga by train, bus or plane — check current border crossings before you go, as they open and close.",
            "Money: the Belarusian ruble (BYN) — cards are widely accepted, but keep some cash for small shops and markets. Prices are lower than in Poland or Lithuania.",
            "Getting around: the metro has 3 lines, a ride costs 1.25 BYN, and Line 1 runs under Independence Avenue — the city's main axis.",
            "Emergency: police 102, ambulance 103, fire 101 — they work from any phone, no SIM balance needed.",
        ],
    ),
    "western-europe": (
        "🇪🇺 Visiting from Western Europe? Here's what to know",
        [
            "Visa: citizens of 38 European states can enter visa-free for up to 30 days per entry (90 days in a calendar year) through any border crossing — road, rail or air. The scheme runs until 31 December 2027. Bring medical insurance with at least €10,000 cover, valid in Belarus — border guards can ask for it.",
            "Register: if you stay more than 10 days, you must register your stay — your hotel usually does it for you; ask at check-in.",
            "Getting here: there are no direct flights from the EU or the UK, so most visitors connect via Istanbul or Dubai — check the latest routes before booking. Note the visa-free stay does not cover onward travel to Russia.",
            "Money: the Belarusian ruble (BYN). Cards are widely accepted in malls and restaurants, but keep some cash for small shops and markets. Your bank may charge for foreign transactions — check before you travel.",
            "Language: Russian is the everyday language; younger people speak some English. A few Russian phrases go a long way — the home page has a Survival Kit with the ones you need.",
            "Getting around: the metro has 3 lines and costs 1.25 BYN a ride; buses, trams and trolleybuses 1.20 BYN. Emergency: police 102, ambulance 103, fire 101.",
        ],
    ),
    "americas": (
        "🌎 Visiting from the Americas? Here's what to know",
        [
            "Visa: Canadians can enter visa-free for up to 30 days when arriving by air; Brazilians for up to 90 days; Mexicans for up to 30 days by air. US passport holders are not covered by the visa-free schemes — apply for an e-visa (available since 2025) or a visa before you travel, and check the latest rules.",
            "Getting here: fly via Istanbul, Dubai or another hub — there are no direct flights from North or South America. Allow extra time for connections.",
            "Money: the Belarusian ruble (BYN). Cards are widely accepted in malls and restaurants, but keep some BYN cash for small shops and markets — and tell your bank you are travelling so your card is not blocked.",
            "Language: Russian is the everyday language; English is understood by younger people and in hotels. The home page has a Survival Kit with Russian phrases.",
            "Getting around: the metro has 3 lines, a ride costs 1.25 BYN. Emergency: police 102, ambulance 103, fire 101 — they work from any phone.",
            "Time zone: Minsk is UTC+3 — 7–8 hours ahead of the US East Coast, so expect jet lag on day one.",
        ],
    ),
    "middle-east": (
        "🌍 Visiting from the Middle East? Here's what to know",
        [
            "Visa: Turkish passport holders can stay visa-free for up to 30 days. Citizens of Saudi Arabia and the UAE can enter visa-free for up to 30 days when arriving by air. Egyptians can enter visa-free by air only with a valid multiple-entry EU/Schengen visa that has already been used — otherwise apply for a visa or an e-visa first, and check the latest rules.",
            "Halal food: formal halal certification is rare in Minsk — Turkish doner shops and Central Asian restaurants are the reliable choice: Halal Doner (Griboyedova 30), Ramiz (Galleria Minsk, 6th floor), Iskender (Komsomolskaya 34).",
            "Prayer: Minsk Cathedral Mosque (29 Griboyedov St) is the city's main mosque, a short walk north of Maladzyozhnaya metro station.",
            "Getting here: direct flights from Istanbul and Dubai make Minsk an easy trip — check the latest routes before booking.",
            "Money: the Belarusian ruble (BYN). Cards are widely accepted, but keep some cash for small shops and markets.",
            "Language & dress: Russian is the everyday language; English is understood by younger people. In Orthodox churches, dress modestly — women cover their heads inside — and ask before taking photos.",
        ],
    ),
    "asia": (
        "🌏 Visiting from Asia? Here's what to know",
        [
            "Visa: Chinese passport holders can stay visa-free for up to 30 days per visit (90 days a year). Japanese, South Korean, Singaporean, Indonesian and Malaysian passport holders can enter visa-free for up to 30 days when arriving by air. Indians can enter visa-free by air only with a valid multiple-entry EU/Schengen visa that has already been used. Kazakhs and Uzbeks can stay visa-free for up to 90 days. Thais and Vietnamese — check whether you need a visa or an e-visa before you travel. Visa rules change — confirm the latest requirements.",
            "Getting here: fly via Istanbul, Dubai or Beijing — check the latest routes before booking.",
            "Money: the Belarusian ruble (BYN). Cards are widely accepted, but keep some cash for small shops and markets. WeChat Pay and Alipay are almost never accepted — bring a Visa/Mastercard or cash in BYN.",
            "Food: draniki (potato pancakes) suit most diets — ask whether they are fried with meat or lard. Borscht is often made with meat broth — ask for a meat-free version. Kolduny are meat-filled, usually pork.",
            "Language: Russian is the everyday language; English is understood by younger people. The home page has a Survival Kit with Russian phrases and a BYN ↔ CNY converter.",
            "Getting around: the metro has 3 lines, a ride costs 1.25 BYN. Emergency: police 102, ambulance 103, fire 101.",
        ],
    ),
}

# 美食三页的档案内容块：档案 -> （标题，[要点…]）。每页都显示同一块。
PROFILE_FOOD = {
    "china": (
        "🇨🇳 Eating in Minsk — if you're visiting from China",
        [
            "What you can eat: draniki ✓ (ask whether it is fried with meat or lard) · borscht ✓ (ask for no meat if you prefer) · kvass ✓ (lightly sweet, slightly fizzy) · kolduny ⚠ (meat-filled, usually pork — ask before you order).",
            "Hot water: ask <b>Горячая вода, пожалуйста</b> (Goryachaya voda, pozhalusta). Chopsticks: <b>Можно палочки?</b> (Mozhno palochki?).",
            "Chinese restaurants in the centre: <b>Yangtze</b> (Ploshchad Svobody 8, 11:00–23:00), <b>Tan Chao</b> (Oktyabrskaya 19, 11:00–23:00), <b>Gu Xiang</b> (Yakuba Kolasa 37, 11:00–01:00).",
            "Payment: WeChat Pay and Alipay are almost never accepted — bring a Visa/Mastercard or cash in BYN.",
            "Vegetarian or no pork? Ask <b>Без мяса, пожалуйста</b> (Bez myasa, pozhalusta) — Without meat, please. <b>Без свинины, пожалуйста</b> (Bez svininy, pozhalusta) — Without pork, please.",
        ],
    ),
    "muslim": (
        "☪️ Eating in Minsk — halal notes",
        [
            "What you can eat: draniki ✓ (usually fine — potato-based; ask: some cafés fry in lard or serve it with meat) · borscht ⚠ (often made with meat broth — ask for a meat-free version) · kvass ⚠ (a fermented drink with a little alcohol — many visitors skip it) · kolduny ✗ (meat-filled, usually pork — skip unless a halal version is offered).",
            "Where to eat halal: <b>Halal Doner</b> (Griboyedova 30, 10:00–23:00), <b>Ramiz</b> (6th floor, Galleria Minsk, Pobediteley Ave 9, 11:00–23:00), <b>Iskender</b> (Turkish, Komsomolskaya 34). Formal halal certification is rare in Minsk — Turkish doner shops and Central Asian restaurants are the usual reliable choice.",
            "Useful phrases: <b>Это халяль?</b> (Eto halal'?) — Is this halal? <b>Здесь есть свинина?</b> (Zdes' yest' svinina?) — Is there pork in this? <b>Без свинины, пожалуйста</b> (Bez svininy, pozhalusta) — Without pork, please.",
            "Vegetarian dishes: ask <b>У вас есть вегетарианские блюда?</b> (U vas yest' vegetarianskie blyuda?) — Do you have vegetarian dishes? Draniki without meat is the easiest safe order.",
        ],
    ),
    "india": (
        "🇮🇳 Eating in Minsk — vegetarian notes",
        [
            "What you can eat: draniki ✓ (vegetarian-friendly potato pancakes — ask them to confirm no meat or lard) · borscht ⚠ (often made with meat broth — ask for a vegetarian version) · kvass ✓ (no meat — lightly sweet, slightly fizzy, made from dark bread) · kolduny ✗ (meat-filled — skip; ask if they have potato or mushroom dumplings).",
            "Spice: Belarusian food is very mild — “spicy” here means a little black pepper. Bring your own chilli or ask for hot sauce if you like heat.",
            "Missing Indian food? <b>Taj</b> (North Indian, tandoor, vegetarian options, English menu) — Romanovskaya Sloboda 26, 12:00–24:00.",
            "Useful phrase: <b>У вас есть вегетарианские блюда?</b> (U vas yest' vegetarianskie blyuda?) — Do you have vegetarian dishes?",
            "No beef worries here: beef is rarely in these dishes — kolduny are usually pork. Paneer and dal are not on local menus — Taj (above) is the place for Indian food.",
        ],
    ),
}

# 美食三页的档案内容块（按地区组）：每组一个“能吃什么 / 避开什么”小节。
REGION_FOOD = {
    "eastern-europe": (
        "🇧🇾 Eating in Minsk — if you're visiting from Eastern Europe",
        [
            "What you can eat: everything on this page — draniki ✓, borscht ✓, kvass ✓, kolduny ✓. These are your neighbours' dishes too, so nothing here will surprise you.",
            "What to watch: kolduny are usually pork — fine unless you avoid pork. Kvass is a fermented drink with a little alcohol.",
            "Prices: a main dish plus a drink is roughly 12–20 BYN — cheaper than in Poland or Lithuania.",
            "Ordering: Russian is the everyday language, so you can order in Russian. Useful phrases are on the “Eating Out” page.",
        ],
    ),
    "western-europe": (
        "🇪🇺 Eating in Minsk — if you're visiting from Western Europe",
        [
            "What you can eat: draniki ✓ (potato pancakes with sour cream) · borscht ✓ (beetroot soup — ask if it is made with meat broth) · kvass ✓ (lightly sweet, slightly fizzy) · kolduny ✓ (meat dumplings, usually pork).",
            "What to watch: portions are hearty — one main dish is a full meal. Kvass contains a little alcohol. Vegetarian? Ask for a meat-free borscht or potato draniki without meat.",
            "Allergies: tell the waiter — <b>У меня аллергия на…</b> (U menya allergiya na…) — I am allergic to…",
            "Paying: cards are widely accepted in restaurants; keep some cash for small cafés and markets.",
        ],
    ),
    "americas": (
        "🌎 Eating in Minsk — if you're visiting from the Americas",
        [
            "What you can eat: draniki ✓ · borscht ✓ · kvass ✓ · kolduny ✓ (usually pork — ask if you avoid it). Belarusian food is hearty and mild — “spicy” here means a little black pepper.",
            "What to watch: kvass is fermented and contains a little alcohol. Sour cream comes with almost everything — ask for it on the side if you prefer.",
            "Tipping: not expected the way it is at home — rounding up the bill is plenty.",
            "Paying: cards are widely accepted; tell your bank you are travelling so your card is not blocked.",
        ],
    ),
    "middle-east": (
        "🌍 Eating in Minsk — halal notes",
        [
            "What you can eat: draniki ✓ (potato-based — ask: some cafés fry in lard or serve it with meat) · borscht ⚠ (often made with meat broth — ask for a meat-free version) · kvass ⚠ (fermented, a little alcohol — many visitors skip it) · kolduny ✗ (meat-filled, usually pork — skip unless a halal version is offered).",
            "Where to eat halal: Halal Doner (Griboyedova 30, 10:00–23:00), Ramiz (6th floor, Galleria Minsk, Pobediteley Ave 9, 11:00–23:00), Iskender (Turkish, Komsomolskaya 34). Formal halal certification is rare in Minsk.",
            "Useful phrases: <b>Это халяль?</b> (Eto halal'?) — Is this halal? <b>Здесь есть свинина?</b> (Zdes' yest' svinina?) — Is there pork in this?",
            "Alcohol is served in most restaurants and bars — ask for a table away from the bar if you prefer.",
        ],
    ),
    "asia": (
        "🌏 Eating in Minsk — if you're visiting from Asia",
        [
            "What you can eat: draniki ✓ (ask whether it is fried with meat or lard) · borscht ✓ (ask for no meat if you prefer) · kvass ✓ (lightly sweet, slightly fizzy) · kolduny ⚠ (meat-filled, usually pork — ask before you order).",
            "What to watch: Belarusian food is very mild — “spicy” here means a little black pepper. Bring your own chilli or ask for hot sauce if you like heat.",
            "Chinese restaurants in the centre: Yangtze (Ploshchad Svobody 8, 11:00–23:00), Tan Chao (Oktyabrskaya 19, 11:00–23:00), Gu Xiang (Yakuba Kolasa 37, 11:00–01:00). Indian: Taj (Romanovskaya Sloboda 26, 12:00–24:00, vegetarian options, English menu).",
            "Payment: WeChat Pay and Alipay are almost never accepted — bring a Visa/Mastercard or cash in BYN.",
        ],
    ),
}

# 景点三页的档案内容块（轻量提示）：档案 -> （标题，[要点…]）。
PROFILE_SIGHTS = {
    "china": (
        "🇨🇳 Visiting from China? At the sights",
        [
            "Most sights in this guide are free and outdoors — the only ticket is the National Library observation deck (about 10 BYN).",
            "Inside churches, be quiet and ask before taking photos. Photography outdoors is fine everywhere.",
            "Russian is the everyday language; younger people speak some English. The home page has a Survival Kit with Russian phrases and the Chinese Embassy's emergency numbers.",
            "Emergency: police 102, ambulance 103, fire 101. The Chinese Embassy's 24-hour consular line is +375-29-6286868.",
        ],
    ),
    "muslim": (
        "☪️ Visiting from a Muslim-majority country? At the sights",
        [
            "Minsk Cathedral Mosque (29 Griboyedov St) is the city's main mosque, a short walk north of Maladzyozhnaya metro station.",
            "In Orthodox churches, dress modestly — women cover their heads inside — and ask before taking photos.",
            "Memorials like Victory Square and the Island of Tears are places to be quiet and respectful.",
            "Friday prayers: the Cathedral Mosque (29 Griboyedov St) is the main place — arrive early, as it fills up.",
        ],
    ),
    "india": (
        "🇮🇳 Visiting from India? At the sights",
        [
            "You don't need to remove your shoes in churches or museums here — that custom doesn't apply in Belarus.",
            "In Orthodox churches, dress modestly and ask before taking photos inside.",
            "Most sights are free and outdoors; the only ticket in this guide is the National Library observation deck (about 10 BYN).",
            "Emergency: police 102, ambulance 103, fire 101 — they work from any phone, no SIM balance needed.",
        ],
    ),
}

# 景点三页的档案内容块（按地区组）：每组提示 4–5 条。
REGION_SIGHTS = {
    "eastern-europe": (
        "🇧🇾 Visiting from Eastern Europe? At the sights",
        [
            "You know the history: Victory Square and the Island of Tears are memorials to the same war your grandparents remember — they are places to be quiet in.",
            "The National Library observation deck (about 10 BYN) is the only ticket in this guide — everything else is free and outdoors.",
            "Russian is the everyday language — you can read the signs and ask the way in Russian.",
            "In Orthodox churches, dress modestly and ask before taking photos inside.",
        ],
    ),
    "western-europe": (
        "🇪🇺 Visiting from Western Europe? At the sights",
        [
            "Most sights in this guide are free and outdoors — the only ticket is the National Library observation deck (about 10 BYN).",
            "Register if you stay more than 10 days — your hotel usually does it; ask at check-in.",
            "Inside churches, be quiet, dress modestly and ask before taking photos. Photography outdoors is fine everywhere.",
            "Memorials like Victory Square and the Island of Tears are places to be quiet and respectful.",
            "The metro is the easiest way between sights — Line 1 runs under Independence Avenue, 1.25 BYN a ride.",
        ],
    ),
    "americas": (
        "🌎 Visiting from the Americas? At the sights",
        [
            "Most sights in this guide are free and outdoors — the only ticket is the National Library observation deck (about 10 BYN).",
            "Jet lag tip: Minsk is UTC+3 — 7–8 hours ahead of the US East Coast. Start with the open-air sights on day one and save the museums for when you are rested.",
            "Inside churches, dress modestly and ask before taking photos. Photography outdoors is fine everywhere.",
            "The metro is spotless, cheap (1.25 BYN a ride) and easy — Line 1 runs under Independence Avenue.",
        ],
    ),
    "middle-east": (
        "🌍 Visiting from the Middle East? At the sights",
        [
            "Minsk Cathedral Mosque (29 Griboyedov St) is the city's main mosque, a short walk north of Maladzyozhnaya metro station.",
            "In Orthodox churches, dress modestly — women cover their heads inside — and ask before taking photos.",
            "Memorials like Victory Square and the Island of Tears are places to be quiet and respectful.",
            "Most sights are free and outdoors; the only ticket in this guide is the National Library observation deck (about 10 BYN).",
            "Summer days are long — sunset is late, so you can sightsee well into the evening.",
        ],
    ),
    "asia": (
        "🌏 Visiting from Asia? At the sights",
        [
            "Most sights in this guide are free and outdoors — the only ticket is the National Library observation deck (about 10 BYN).",
            "Inside churches, be quiet and ask before taking photos. Photography outdoors is fine everywhere.",
            "You don't need to remove your shoes in churches or museums here — that custom doesn't apply in Belarus.",
            "Russian is the everyday language; younger people speak some English. The home page has a Survival Kit with Russian phrases.",
            "The metro has 3 lines and costs 1.25 BYN a ride — Line 1 runs under Independence Avenue, the city's main axis.",
        ],
    ),
}

# 首页美食卡片上的 per-dish 适配标注：FOODS 下标 -> {档案: 标注}。
# ✓ 能吃 / ⚠ 问清楚再吃 / ✗ 避开。只出现在首页美食卡片里，不动原有文字。
FOOD_FIT = {
    0: {  # Draniki
        "eastern-europe": "✓ The national dish — potato pancakes with sour cream. Nothing to watch out for.",
        "western-europe": "✓ Potato pancakes with sour cream — vegetarian-friendly. Ask them to confirm no meat or lard if it matters to you.",
        "americas": "✓ Potato pancakes with sour cream — the safest first order in Minsk.",
        "middle-east": "✓ Usually fine — potato-based. Ask: some cafés fry in lard or serve it with meat.",
        "asia": "✓ Fine for most visitors. Ask if it is fried with meat or lard.",
        "muslim": "✓ Usually fine — potato-based. Ask: some cafés fry in lard or serve it with meat.",
        "india": "✓ Vegetarian-friendly — potato pancakes. Ask them to confirm no meat or lard.",
        "china": "✓ Fine for most visitors. Ask if it is fried with meat or lard.",
    },
    1: {  # Borscht
        "eastern-europe": "✓ Beetroot soup with sour cream and dark bread — the classic.",
        "western-europe": "✓ Beetroot soup — ask if it is made with meat broth.",
        "americas": "✓ Beetroot soup with sour cream — the warmest thing on a cold day.",
        "middle-east": "⚠ Often cooked with meat broth — ask for a meat-free version.",
        "asia": "✓ Usually fine. Ask for no meat if you prefer.",
        "muslim": "⚠ Often cooked with meat broth — ask for a meat-free version.",
        "india": "⚠ Often cooked with meat broth — ask for a vegetarian version.",
        "china": "✓ Usually fine. Ask for no meat if you prefer.",
    },
    2: {  # Kvass
        "eastern-europe": "✓ The local summer drink — lightly sweet, slightly fizzy.",
        "western-europe": "✓ A local favourite — lightly sweet, slightly fizzy, made from dark bread.",
        "americas": "✓ Lightly sweet and fizzy, made from dark bread — try a cup on a warm day.",
        "middle-east": "⚠ Fermented drink — contains a little alcohol. Many visitors skip it.",
        "asia": "✓ A local favourite — lightly sweet, slightly fizzy.",
        "muslim": "⚠ Fermented drink — contains a little alcohol. Many visitors skip it.",
        "india": "✓ No meat. Lightly sweet and fizzy, made from dark bread.",
        "china": "✓ A local favourite — lightly sweet, slightly fizzy.",
    },
    3: {  # Kolduny
        "eastern-europe": "✓ Meat dumplings with butter and sour cream — the hearty classic.",
        "western-europe": "✓ Meat-filled dumplings — usually pork. Ask if you avoid pork.",
        "americas": "✓ Meat-filled dumplings — usually pork. Order them when you are properly hungry.",
        "middle-east": "✗ Meat-filled, usually pork — skip unless a halal version is offered.",
        "asia": "⚠ Meat-filled, usually pork — ask before you order.",
        "muslim": "✗ Meat-filled, usually pork — skip unless a halal version is offered.",
        "india": "✗ Meat-filled — skip. Ask if they have potato or mushroom dumplings.",
        "china": "⚠ Meat-filled, usually pork — ask before you order.",
    },
}

# 清单页的按组内容块：“出发前按你的地区准备”。键是地区代码（data-region）
# 或文化组代码（data-profile）。放在清单页 <main> 最前面（profile_top）。
CHECKLIST_BOXES = {
    "eastern-europe": (
        "🧳 Before you go — for visitors from Eastern Europe",
        [
            "Passport — Russians can travel on an internal passport; everyone else bring a valid international passport.",
            "Check the border crossing you plan to use before you go — crossings with Poland, Lithuania and Latvia open and close.",
            "Medical insurance with at least €10,000 cover — border guards can ask for it.",
            "Warm clothes in winter — Minsk winters are well below zero, colder than Warsaw or Vilnius.",
        ],
    ),
    "western-europe": (
        "🧳 Before you go — for visitors from Western Europe",
        [
            "Passport (valid for at least 6 months after your trip) and medical insurance with at least €10,000 cover, valid in Belarus.",
            "Return ticket and hotel booking confirmation — and remember to register if you stay more than 10 days (your hotel usually does it).",
            "Check your flight connections — there are no direct flights from the EU or the UK; most visitors connect via Istanbul or Dubai.",
            "Some BYN cash for small shops and markets — and tell your bank you are travelling.",
        ],
    ),
    "americas": (
        "🧳 Before you go — for visitors from the Americas",
        [
            "US passport: apply for an e-visa or a visa before you travel. Canadians, Brazilians and Mexicans: check the visa-free rules for your passport.",
            "Passport valid for at least 6 months after your trip, plus travel insurance.",
            "Tell your bank you are travelling, so your card is not blocked — and bring some BYN cash.",
            "Pack for jet lag: Minsk is UTC+3, 7–8 hours ahead of the US East Coast.",
        ],
    ),
    "middle-east": (
        "🧳 Before you go — for visitors from the Middle East",
        [
            "Passport and — for Egyptians travelling visa-free by air — a valid multiple-entry EU/Schengen visa that has already been used, plus your onward ticket.",
            "Check halal options before you go: save the addresses of Halal Doner (Griboyedova 30), Ramiz (Galleria Minsk) and Iskender (Komsomolskaya 34).",
            "A prayer mat and a compass app if you pray on the go — the Cathedral Mosque is at 29 Griboyedov St.",
            "Modest clothes for visiting churches — women cover their heads inside Orthodox churches.",
        ],
    ),
    "asia": (
        "🧳 Before you go — for visitors from Asia",
        [
            "Passport — Chinese passport holders are visa-free for 30 days per visit; Japanese, Korean, Singaporean, Indonesian and Malaysian for 30 days by air; Indians need a valid multiple-entry Schengen visa for the airport scheme, otherwise a visa or e-visa.",
            "Some BYN cash — WeChat Pay and Alipay are almost never accepted in Minsk.",
            "Chilli or your favourite sauce if you like heat — Belarusian food is very mild.",
            "A plug adapter — Belarus uses type C / F, 220V.",
        ],
    ),
    "muslim": (
        "🧳 Before you go — for Muslim visitors",
        [
            "Check halal options before you go — save the addresses of Halal Doner, Ramiz and Iskender, and the phrase <b>Это халяль?</b> (Eto halal'?) — Is this halal?",
            "A prayer mat and a compass app if you pray on the go — the Cathedral Mosque is at 29 Griboyedov St.",
            "Modest clothes for visiting churches — women cover their heads inside Orthodox churches.",
        ],
    ),
    "china": (
        "🧳 Before you go — for visitors from China",
        [
            "Passport (visa-free 30 days per visit, 90 days a year) and a return ticket.",
            "A Visa/Mastercard or BYN cash — WeChat Pay and Alipay are almost never accepted.",
            "Your favourite chilli or sauce — Belarusian food is very mild, and Chinese greens are hard to find (HoGo at Oktyabrskaya 6 is the big Chinese grocery).",
            "A plug adapter — Belarus uses type C / F, 220V.",
        ],
    ),
    "india": (
        "🧳 Before you go — for visitors from India",
        [
            "Passport and — if you are using the airport visa-free scheme — a valid multiple-entry EU/Schengen visa that has already been used, plus your onward ticket. Otherwise apply for a visa or an e-visa first.",
            "Chilli or your favourite spice — Belarusian food is very mild.",
            "Save the address of Taj (Romanovskaya Sloboda 26) for North Indian food and vegetarian options.",
            "A plug adapter — Belarus uses type C / F, 220V.",
        ],
    ),
}

# 博客页的按组内容块：每组一段访客提示（段落，不是列表）。
# 放在博客页 <main> 最前面（profile_top）。
BLOG_BOXES = {
    "eastern-europe": (
        "🇧🇾 Visiting from Eastern Europe?",
        [
            "You will feel at home fast: the language, the food and the history are shared — but Minsk still surprises: the avenues are wider, the metro is spotless, and the National Library changes colour after dark. Give the city two days and it stops feeling like a neighbour and starts feeling like a place of its own.",
        ],
    ),
    "western-europe": (
        "🇪🇺 Visiting from Western Europe?",
        [
            "Minsk is the Europe you don't know yet: Stalinist avenues, a glass diamond of a library, and memorials that are still part of daily life. Come before the 38-country visa-free scheme ends — and remember to register if you stay more than 10 days.",
        ],
    ),
    "americas": (
        "🌎 Visiting from the Americas?",
        [
            "The flight is long and the time difference is real (UTC+3), so take day one slowly: walk Independence Avenue, eat draniki, and let the city come to you. By day two the jet lag fades — and Minsk starts to feel small, green and easy.",
        ],
    ),
    "middle-east": (
        "🌍 Visiting from the Middle East?",
        [
            "Minsk is closer than you think — a short flight from Istanbul or Dubai — and the halal doner shops and the Cathedral Mosque make it easy to settle in. Summer evenings are long here: the light lasts well past dinner.",
        ],
    ),
    "asia": (
        "🌏 Visiting from Asia?",
        [
            "Minsk is a different kind of trip: no crowds, no haggling, just wide avenues, potato pancakes and a library that lights up at night. Bring cash in BYN — WeChat Pay and Alipay don't work here — and ask for hot water in any restaurant.",
        ],
    ),
    "muslim": (
        "☪️ Visiting from a Muslim-majority country?",
        [
            "Halal food takes a little planning in Minsk, but the Turkish doner shops and Central Asian restaurants have you covered — and the Cathedral Mosque on Griboyedov St is the place to start your first day.",
        ],
    ),
    "china": (
        "🇨🇳 Visiting from China?",
        [
            "Minsk is visa-free for 30 days, the metro costs about 3 CNY a ride, and HoGo (Oktyabrskaya 6) sells the sauces and hot pot bases you will miss. The Survival Kit on the home page has the Russian phrases — start with <b>Спасибо</b> (Spasibo).",
        ],
    ),
    "india": (
        "🇮🇳 Visiting from India?",
        [
            "Draniki are your friend — potato pancakes, vegetarian-friendly, about 12 BYN a plate. Taj (Romanovskaya Sloboda 26) has the tandoor and the vegetarian options when you want a taste of home.",
        ],
    ),
}

# 合并字典：地区组框 + 文化组框一起渲染（一个国家同时看到两组）。
WELCOME_BOXES = {**REGION_WELCOME, **PROFILE_WELCOME}
FOOD_BOXES = {**REGION_FOOD, **PROFILE_FOOD}
SIGHTS_BOXES = {**REGION_SIGHTS, **PROFILE_SIGHTS}

# ---------------------------------------------------------------- 样式区
# 纯 CSS，不依赖任何外部图片或字体文件，单文件就能完整显示。
CSS = """
:root {
    --navy: #1e3a5f;
    --navy-light: #2c5282;
    --gold: #e8a33d;
    --ink: #22303c;
    --muted: #66788a;
    --line: #e3e9ef;
    --bg: #f6f8fa;
    --card: #ffffff;
}
* { box-sizing: border-box; margin: 0; padding: 0; }
body {
    font-family: "Segoe UI", "Helvetica Neue", Arial,
                 "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif;
    color: var(--ink);
    background: var(--bg);
    line-height: 1.7;
}
a { color: var(--navy-light); }
header.hero {
    background: linear-gradient(135deg, #16283f 0%, #1e3a5f 55%, #2c5282 100%);
    color: #fff;
    padding: 72px 20px 56px;
    text-align: center;
}
.hero .kicker { letter-spacing: .35em; font-size: 13px; color: var(--gold); }
.hero h1 { font-size: 44px; margin: 12px 0 8px; letter-spacing: .04em; }
.hero .tagline { font-size: 18px; opacity: .92; }
.hero .intro {
    max-width: 720px; margin: 20px auto 0;
    font-size: 15px; opacity: .85; text-align: left;
}
nav {
    position: sticky; top: 0; z-index: 10;
    background: #fff; border-bottom: 1px solid var(--line);
    display: flex; justify-content: center; gap: 4px; flex-wrap: wrap;
    padding: 10px;
}
nav a {
    text-decoration: none; color: var(--ink); font-size: 14px;
    padding: 6px 14px; border-radius: 999px;
}
nav a:hover { background: #eef3f8; }
nav a.active { background: #eef3f8; font-weight: 700; }
main { max-width: 960px; margin: 0 auto; padding: 8px 20px 64px; }
section { padding-top: 44px; }
h2 { font-size: 24px; margin-bottom: 6px; }
.lead { color: var(--muted); font-size: 14px; margin-bottom: 20px; }
.facts {
    display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px;
}
.fact {
    background: var(--card); border: 1px solid var(--line); border-radius: 12px;
    padding: 16px; text-align: center;
}
.fact b { display: block; font-size: 18px; color: var(--navy); }
.fact span { font-size: 13px; color: var(--muted); }
.cards {
    display: grid; grid-template-columns: repeat(2, 1fr); gap: 16px;
}
.card {
    background: var(--card); border: 1px solid var(--line); border-radius: 14px;
    padding: 20px; border-top: 4px solid var(--gold);
    display: flex; flex-direction: column; gap: 8px;
}
.card h3 { font-size: 18px; }
.card .local { font-size: 12px; color: var(--muted); font-style: italic; }
.card .tag {
    display: inline-block; font-size: 12px; color: var(--navy-light);
    background: #eaf1f8; border-radius: 999px; padding: 2px 10px; width: fit-content;
}
.card p { font-size: 14px; color: #3d4e5e; flex: 1; }
.card .metro { font-size: 13px; color: var(--muted); }
.star {
    align-self: flex-start; cursor: pointer; border: 1px solid var(--line);
    background: #fff; border-radius: 999px; padding: 4px 12px; font-size: 13px;
}
.star.on { background: #fdf3e0; border-color: var(--gold); }
.food-list { display: grid; grid-template-columns: repeat(2, 1fr); gap: 12px; }
.food {
    background: var(--card); border: 1px solid var(--line); border-radius: 12px;
    padding: 16px 18px;
}
.food b { color: var(--navy); }
.food p { font-size: 14px; color: #3d4e5e; margin-top: 4px; }
.days { display: flex; flex-direction: column; gap: 12px; }
.day {
    display: flex; gap: 16px; background: var(--card);
    border: 1px solid var(--line); border-radius: 12px; padding: 16px 18px;
}
.day b { white-space: nowrap; color: var(--navy); }
.day span { font-size: 14px; color: #3d4e5e; }
.tips { background: #fff8ec; border: 1px solid #f3e2b8; border-radius: 14px; padding: 20px 24px; }
.tips li { font-size: 14px; margin: 6px 0 6px 18px; }
footer {
    text-align: center; color: var(--muted); font-size: 13px;
    padding: 28px 16px 40px;
}
footer .counter { margin-top: 8px; font-size: 12px; }
@media (max-width: 640px) {
    .hero h1 { font-size: 32px; }
    .facts, .cards, .food-list, .kit-grid { grid-template-columns: 1fr; }
    .day { flex-direction: column; gap: 4px; }
}
/* ---- My Minsk Planner ---- */
.planner { background: var(--card); border: 1px solid var(--line); border-radius: 14px; padding: 20px 22px; }
.planner h3 { font-size: 16px; color: var(--navy); margin: 16px 0 6px; }
.planner h3:first-child { margin-top: 0; }
.pick { display: flex; align-items: center; gap: 10px; padding: 8px 0; border-bottom: 1px dashed var(--line); font-size: 14px; cursor: pointer; }
.pick:last-child { border-bottom: none; }
.pick input { width: 18px; height: 18px; accent-color: var(--navy); flex-shrink: 0; }
.pick .p-name { flex: 1; }
.pick .p-price { color: var(--muted); white-space: nowrap; }
.plan-controls { display: flex; gap: 20px; flex-wrap: wrap; margin-top: 4px; }
.plan-controls label { font-size: 14px; }
.plan-controls select { font-size: 14px; padding: 4px 8px; border: 1px solid var(--line); border-radius: 8px; background: #fff; }
.plan-total { margin-top: 16px; background: #fff8ec; border: 1px solid #f3e2b8; border-radius: 12px; padding: 14px 18px; font-size: 15px; }
.plan-total b { color: var(--navy); font-size: 18px; }
.plan-note { font-size: 12px; color: var(--muted); margin-top: 8px; }
.plan-clear { margin-top: 12px; cursor: pointer; border: 1px solid var(--line); background: #fff; border-radius: 999px; padding: 6px 16px; font-size: 13px; }
.plan-clear:hover { background: #eef3f8; }
/* ---- Survival kit for Chinese visitors ---- */
.kit-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
.kit-box { background: var(--card); border: 1px solid var(--line); border-radius: 14px; padding: 18px 20px; }
.kit-box h3 { font-size: 16px; color: var(--navy); margin-bottom: 10px; }
.kit-box h3:not(:first-child) { margin-top: 18px; }
.kit-box p { font-size: 14px; color: #3d4e5e; }
.phrase { display: flex; align-items: baseline; gap: 10px; padding: 7px 0; border-bottom: 1px dashed var(--line); font-size: 14px; }
.phrase:last-child { border-bottom: none; }
.phrase .ru { font-weight: 700; }
.phrase .lat { color: var(--muted); font-size: 13px; }
.phrase .zh { margin-left: auto; white-space: nowrap; }
.copy { cursor: pointer; border: 1px solid var(--line); background: #fff; border-radius: 999px; padding: 2px 10px; font-size: 12px; white-space: nowrap; }
.copy:hover { background: #eef3f8; }
.conv { display: flex; gap: 10px; align-items: center; flex-wrap: wrap; }
.conv input { width: 130px; font-size: 15px; padding: 6px 10px; border: 1px solid var(--line); border-radius: 8px; }
.conv .eq { font-size: 18px; color: var(--muted); }
.fare-row, .emg-row { display: flex; justify-content: space-between; gap: 10px; padding: 7px 0; border-bottom: 1px dashed var(--line); font-size: 14px; }
.fare-row:last-child, .emg-row:last-child { border-bottom: none; }
.fare-row b, .emg-row b { color: var(--navy); white-space: nowrap; }
.emg-row small { display: block; color: var(--muted); font-size: 12px; }
.price { font-size: 13px; color: var(--muted); }
/* ---- FAQ + Feedback ---- */
.faq details {
    background: var(--card); border: 1px solid var(--line); border-radius: 12px;
    padding: 14px 18px; margin-bottom: 10px;
}
.faq summary { cursor: pointer; font-weight: 700; color: var(--navy); font-size: 15px; }
.faq summary:hover { color: var(--navy-light); }
.faq p { font-size: 14px; color: #3d4e5e; margin-top: 8px; }
.feedback-form { background: var(--card); border: 1px solid var(--line); border-radius: 14px; padding: 20px 22px; margin-top: 24px; }
.feedback-form h3 { font-size: 16px; color: var(--navy); margin-bottom: 12px; }
.feedback-form label { display: block; font-size: 14px; margin: 10px 0 4px; }
.feedback-form input, .feedback-form select, .feedback-form textarea {
    width: 100%; font-size: 14px; padding: 8px 10px;
    border: 1px solid var(--line); border-radius: 8px; font-family: inherit;
}
.feedback-form textarea { min-height: 90px; resize: vertical; }
.feedback-form button {
    margin-top: 14px; cursor: pointer; border: none; background: var(--navy);
    color: #fff; border-radius: 999px; padding: 8px 22px; font-size: 14px;
}
.feedback-form button:hover { background: var(--navy-light); }
.fb-item { background: #fff8ec; border: 1px solid #f3e2b8; border-radius: 12px; padding: 12px 16px; margin-top: 10px; font-size: 14px; }
.fb-item .fb-meta { font-size: 12px; color: var(--muted); margin-bottom: 4px; }
/* ---- CheckList ---- */
.check-progress { background: #eef3f8; border-radius: 999px; height: 14px; overflow: hidden; margin: 6px 0 4px; }
.check-progress i { display: block; height: 100%; background: var(--gold); width: 0; transition: width .3s; }
.check-count { font-size: 14px; color: var(--muted); }
.check-group { background: var(--card); border: 1px solid var(--line); border-radius: 14px; padding: 16px 20px; margin-top: 14px; }
.check-group h3 { font-size: 16px; color: var(--navy); margin-bottom: 6px; }
.check-item { display: flex; align-items: center; gap: 10px; padding: 7px 0; border-bottom: 1px dashed var(--line); font-size: 14px; cursor: pointer; }
.check-item:last-child { border-bottom: none; }
.check-item input { width: 18px; height: 18px; accent-color: var(--navy); flex-shrink: 0; }
.check-item.done span { text-decoration: line-through; color: var(--muted); }
/* ---- Blog ---- */
.blog-card { background: var(--card); border: 1px solid var(--line); border-radius: 14px; padding: 20px 22px; margin-bottom: 16px; border-top: 4px solid var(--gold); }
.blog-card h3 { font-size: 18px; color: var(--navy); }
.blog-card .blog-date { font-size: 12px; color: var(--muted); margin: 2px 0 8px; }
.blog-card .blog-excerpt { font-size: 14px; color: #3d4e5e; font-style: italic; }
.blog-card details { margin-top: 10px; }
.blog-card summary { cursor: pointer; color: var(--navy-light); font-size: 14px; font-weight: 700; }
.blog-card .blog-body { font-size: 14px; color: #3d4e5e; margin-top: 10px; white-space: pre-line; }
/* ---- Cornerstone pyramids ---- */
.article p { font-size: 15px; color: #3d4e5e; margin: 0 0 14px; }
.article h3 { font-size: 18px; color: var(--navy); margin: 22px 0 8px; }
.article h3:first-child { margin-top: 0; }
.pyramid { background: #fff8ec; border: 1px solid #f3e2b8; border-radius: 12px; padding: 14px 18px; margin-top: 20px; font-size: 14px; }
.pyramid b { color: var(--navy); }
.pyramid ul { margin: 8px 0 0 18px; }
.pyramid li { margin: 4px 0; }
.crumb { font-size: 13px; color: var(--muted); margin-bottom: 14px; }
.crumb a { color: var(--navy-light); }
.article ul { margin: 0 0 14px 20px; }
.article li { margin: 5px 0; font-size: 15px; color: #3d4e5e; }
/* ---- Visitor profile picker (2026-12-10) ---- */
.visitor-pick { display: flex; align-items: center; gap: 8px; font-size: 14px; padding: 6px 10px; white-space: nowrap; }
.visitor-pick select { font-size: 14px; padding: 4px 8px; border: 1px solid var(--line); border-radius: 8px; background: #fff; }
.visitor-badge { display: inline-block; font-size: 12px; font-weight: 700; color: var(--navy); background: #fdf3e0; border: 1px solid var(--gold); border-radius: 999px; padding: 2px 10px; white-space: nowrap; }
.profile-box { display: none; background: #eef6f0; border: 1px solid #cfe4d4; border-radius: 14px; padding: 20px 22px; margin-top: 20px; }
.profile-box h3 { font-size: 17px; color: var(--navy); margin-bottom: 8px; }
.profile-box p { font-size: 14px; color: #3d4e5e; margin: 6px 0; }
.profile-box ul { margin: 6px 0 6px 20px; }
.profile-box li { font-size: 14px; color: #3d4e5e; margin: 4px 0; }
.food .fit { display: none; font-size: 12px; color: #3d4e5e; margin-top: 6px; }
"""


# 收藏功能：点星标收藏景点，数量实时显示，用 localStorage 记住选择。
JS = """
const stars = document.querySelectorAll('.star');
const counter = document.getElementById('fav-count');
const saved = JSON.parse(localStorage.getItem('minsk-favs') || '[]');
function refresh() {
    const on = document.querySelectorAll('.star.on').length;
    counter.textContent = on > 0
        ? 'Saved ' + on + ' sight' + (on === 1 ? '' : 's')
        : 'Tap the star to save sights you want to visit';
}
stars.forEach(btn => {
    const key = btn.dataset.key;
    if (saved.includes(key)) btn.classList.add('on');
    btn.textContent = btn.classList.contains('on') ? '★ Saved' : '☆ Save';
    btn.addEventListener('click', () => {
        btn.classList.toggle('on');
        btn.textContent = btn.classList.contains('on') ? '★ Saved' : '☆ Save';
        const keys = [...document.querySelectorAll('.star.on')].map(b => b.dataset.key);
        localStorage.setItem('minsk-favs', JSON.stringify(keys));
        refresh();
    });
});
refresh();
"""

# 访问计数器（自己写的 JavaScript 计数器）：每次打开页面，localStorage 里的
# 次数加 1，再显示到页脚。注意：localStorage 只记当前浏览器里的访问次数，
# 换浏览器或清缓存会重新计数；全站总访问量由 Yandex Metrica 计数器统计。
JS_COUNTER = """
(function () {
    var key = 'minsk-guide-visits';
    var visits = parseInt(localStorage.getItem(key) || '0', 10) + 1;
    localStorage.setItem(key, visits);
    var el = document.getElementById('visit-count');
    if (el) {
        el.textContent = visits;
    }
})();
"""

# 行程规划器：勾选景点和美食、选天数与每天乘车次数，算出总花费（BYN 与 CNY）。
# 选择存在 localStorage（minsk-planner）里，刷新页面后还在；点 Clear 清空。
JS_PLANNER = """
(function () {
    var RATE = 2.23, METRO = 1.25, KEY = 'minsk-planner';
    var saved = {};
    try { saved = JSON.parse(localStorage.getItem(KEY) || '{}'); } catch (e) { saved = {}; }
    var boxes = document.querySelectorAll('.pick input[type="checkbox"]');
    var daysSel = document.getElementById('plan-days');
    var ridesSel = document.getElementById('plan-rides');
    var out = document.getElementById('plan-total');
    var clearBtn = document.getElementById('plan-clear');
    if (!out || !daysSel || !ridesSel) return;
    boxes.forEach(function (b) {
        if (saved.items && saved.items.indexOf(b.value) !== -1) b.checked = true;
    });
    if (saved.days) daysSel.value = saved.days;
    if (saved.rides) ridesSel.value = saved.rides;
    function calc() {
        var sights = 0, dishes = 0, sightCost = 0, foodCost = 0;
        boxes.forEach(function (b) {
            if (!b.checked) return;
            var p = parseFloat(b.getAttribute('data-price') || '0');
            if (b.getAttribute('data-kind') === 'sight') { sights++; sightCost += p; }
            else { dishes++; foodCost += p; }
        });
        var days = parseInt(daysSel.value, 10);
        var rides = parseInt(ridesSel.value, 10);
        var transport = days * rides * METRO;
        var total = sightCost + foodCost + transport;
        out.innerHTML = 'Your plan: <b>' + sights + ' sight' + (sights === 1 ? '' : 's')
            + ' · ' + dishes + ' dish' + (dishes === 1 ? '' : 'es')
            + ' · ' + days + ' day' + (days === 1 ? '' : 's') + '</b><br>'
            + 'Sights ' + sightCost.toFixed(2) + ' + food ' + foodCost.toFixed(2)
            + ' + transport ' + transport.toFixed(2)
            + ' = <b>' + total.toFixed(2) + ' BYN (≈ ' + (total * RATE).toFixed(0) + ' CNY)</b>';
        var items = [];
        boxes.forEach(function (b) { if (b.checked) items.push(b.value); });
        try {
            localStorage.setItem(KEY, JSON.stringify({ items: items, days: daysSel.value, rides: ridesSel.value }));
        } catch (e) {}
    }
    boxes.forEach(function (b) { b.addEventListener('change', calc); });
    daysSel.addEventListener('change', calc);
    ridesSel.addEventListener('change', calc);
    if (clearBtn) clearBtn.addEventListener('click', function () {
        boxes.forEach(function (b) { b.checked = false; });
        daysSel.value = '3';
        ridesSel.value = '4';
        calc();
        try { localStorage.removeItem(KEY); } catch (e) {}
    });
    calc();
})();
"""

# 生存工具包：BYN ↔ CNY 双向换算 + 俄语常用语点按复制。
JS_KIT = """
(function () {
    var RATE = 2.23;
    var byn = document.getElementById('conv-byn');
    var cny = document.getElementById('conv-cny');
    if (byn && cny) {
        byn.addEventListener('input', function () {
            var v = parseFloat(byn.value);
            cny.value = isNaN(v) ? '' : (v * RATE).toFixed(2);
        });
        cny.addEventListener('input', function () {
            var v = parseFloat(cny.value);
            byn.value = isNaN(v) ? '' : (v / RATE).toFixed(2);
        });
    }
    document.querySelectorAll('.copy').forEach(function (btn) {
        btn.addEventListener('click', function () {
            var text = btn.getAttribute('data-copy') || '';
            function done() {
                btn.textContent = 'Copied ✓';
                setTimeout(function () { btn.textContent = 'Copy'; }, 1200);
            }
            function fallback() {
                var ta = document.createElement('textarea');
                ta.value = text;
                document.body.appendChild(ta);
                ta.select();
                try { document.execCommand('copy'); } catch (e) {}
                document.body.removeChild(ta);
                done();
            }
            if (navigator.clipboard && navigator.clipboard.writeText) {
                navigator.clipboard.writeText(text).then(done, fallback);
            } else {
                fallback();
            }
        });
    });
})();
"""

# 行前清单：勾选存 localStorage（minsk-checklist），进度条实时更新。
JS_CHECKLIST = """
(function () {
    var KEY = 'minsk-checklist';
    var saved = {};
    try { saved = JSON.parse(localStorage.getItem(KEY) || '{}'); } catch (e) { saved = {}; }
    var boxes = document.querySelectorAll('.check-item input[type="checkbox"]');
    var bar = document.getElementById('check-bar');
    var count = document.getElementById('check-count');
    var clearBtn = document.getElementById('check-clear');
    if (!boxes.length || !bar || !count) return;
    boxes.forEach(function (b) {
        if (saved[b.value]) {
            b.checked = true;
            b.closest('.check-item').classList.add('done');
        }
    });
    function update() {
        var done = 0;
        var state = {};
        boxes.forEach(function (b) {
            state[b.value] = b.checked;
            b.closest('.check-item').classList.toggle('done', b.checked);
            if (b.checked) done++;
        });
        var total = boxes.length;
        bar.style.width = (total ? Math.round(done / total * 100) : 0) + '%';
        count.textContent = 'Packed ' + done + ' of ' + total + ' items'
            + (done === total && total > 0 ? ' — all set! 🎒' : '');
        try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) {}
    }
    boxes.forEach(function (b) { b.addEventListener('change', update); });
    if (clearBtn) clearBtn.addEventListener('click', function () {
        boxes.forEach(function (b) { b.checked = false; });
        update();
        try { localStorage.removeItem(KEY); } catch (e) {}
    });
    update();
})();
"""

# 反馈表：提交后存 localStorage（minsk-feedback），直接显示在本页下方。
# 静态站没有服务器，所以反馈只保存在访客自己的浏览器里。
JS_FEEDBACK = """
(function () {
    var KEY = 'minsk-feedback';
    var form = document.getElementById('fb-form');
    var list = document.getElementById('fb-list');
    var empty = document.getElementById('fb-empty');
    if (!form || !list) return;
    var items = [];
    try { items = JSON.parse(localStorage.getItem(KEY) || '[]'); } catch (e) { items = []; }
    function esc(s) {
        return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;')
            .replace(/>/g, '&gt;').replace(/"/g, '&quot;');
    }
    function render() {
        if (!items.length) {
            list.innerHTML = '';
            if (empty) empty.style.display = '';
            return;
        }
        if (empty) empty.style.display = 'none';
        list.innerHTML = items.map(function (it) {
            var stars = '★'.repeat(it.rating) + '☆'.repeat(5 - it.rating);
            return '<div class="fb-item"><div class="fb-meta">' + esc(it.name || 'Anonymous')
                + ' · ' + esc(it.date) + ' · ' + stars + '</div>'
                + esc(it.message) + '</div>';
        }).join('');
    }
    form.addEventListener('submit', function (e) {
        e.preventDefault();
        var name = document.getElementById('fb-name').value.trim();
        var rating = parseInt(document.getElementById('fb-rating').value, 10) || 5;
        var message = document.getElementById('fb-message').value.trim();
        if (!message) return;
        items.unshift({
            name: name || 'Anonymous',
            rating: rating,
            message: message,
            date: new Date().toLocaleDateString()
        });
        try { localStorage.setItem(KEY, JSON.stringify(items)); } catch (err) {}
        form.reset();
        render();
    });
    render();
})();
"""

# 访客档案切换（2026-12-10 升级：按国家代码的地区组合配置）：
# 导航栏是按地区分组的国家下拉框；选择存 localStorage
# （minsk-visitor-profile），存的是国家代码（如 CN），换页、刷新后保持；
# 旧存值 china / muslim / india 映射到 CN / TR / IN，非法值回落默认。
# JS 按所选国家查地区组（REGIONS）和文化组（CULTURES），再控制内容块显隐：
# 带 data-region 的块在所选国家属于该地区组时显示，带 data-profile 的块
# 在所选国家属于该文化组时显示；一个国家可以同时属于一个地区组和一个
# 文化组（如 TR = 中东区 + 穆斯林组），两组的内容块都显示。默认版什么
# 额外块都不显示。徽章（#visitor-badge）显示国家代码 + 地区组，如 CN · 亚洲区；
# 自动检测到的前面加“已自动检测：”。页面打开时先自动检测 IP 国家代码
# （主接口 ipwho.is，备用 ipapi.co，3 秒超时，失败静默回落）；优先级：
# ?country=XX 参数 > localStorage 手动选择 > IP 自动检测 > 默认版。
# 检测到的国家不在下拉框 33 国里时，JS 会动态加一个选项；来源标记
# （minsk-visitor-source）区分手动选择和自动检测结果。
JS_PROFILE = """
(function () {
    var KEY = 'minsk-visitor-profile';
    var SRC_KEY = 'minsk-visitor-source';
    var LEGACY = { china: 'CN', muslim: 'TR', india: 'IN' };
    var REGIONS = {
        'eastern-europe': { label: '东欧区', countries: ['BY', 'RU', 'UA', 'PL', 'LT', 'LV', 'EE'] },
        'western-europe': { label: '西欧区', countries: ['DE', 'FR', 'GB', 'IT', 'ES', 'NL', 'AT', 'CH', 'SE', 'NO', 'DK', 'FI', 'BE', 'IE', 'PT', 'GR', 'CZ', 'HU', 'SK', 'HR', 'RO', 'BG', 'SI', 'MT', 'LU', 'IS', 'LI', 'MC', 'AD', 'SM', 'VA', 'BA', 'MK', 'CY'] },
        'americas': { label: '美洲区', countries: ['US', 'CA', 'BR', 'MX', 'AR', 'CL', 'UY', 'PE', 'CO', 'VE', 'EC'] },
        'middle-east': { label: '中东区', countries: ['TR', 'SA', 'AE', 'EG', 'IL', 'QA', 'KW', 'BH', 'JO', 'LB', 'OM', 'IQ', 'IR', 'YE', 'AZ'] },
        'asia': { label: '亚洲区', countries: ['CN', 'JP', 'KR', 'IN', 'SG', 'TH', 'ID', 'MY', 'VN', 'PH', 'KZ', 'UZ', 'KG', 'TJ', 'TM', 'MN', 'PK', 'AF', 'BD'] }
    };
    var CULTURES = {
        muslim: ['TR', 'SA', 'AE', 'EG', 'ID', 'MY', 'KZ', 'UZ', 'KG', 'TJ', 'TM', 'QA', 'KW', 'BH', 'JO', 'LB', 'OM', 'IQ', 'IR', 'AZ', 'PK', 'AF', 'BD'],
        china: ['CN'],
        india: ['IN']
    };
    var select = document.getElementById('visitor-profile');
    var badge = document.getElementById('visitor-badge');
    var saved = 'default';
    var src = null;
    try {
        saved = localStorage.getItem(KEY) || 'default';
        src = localStorage.getItem(SRC_KEY);
    } catch (e) { saved = 'default'; src = null; }
    if (LEGACY[saved]) {
        saved = LEGACY[saved];
        if (!src) {
            src = 'manual';
            try { localStorage.setItem(KEY, saved); localStorage.setItem(SRC_KEY, 'manual'); } catch (e) {}
        }
    }
    function lookup(code) {
        for (var r in REGIONS) {
            if (REGIONS[r].countries.indexOf(code) !== -1) return r;
        }
        return null;
    }
    function culturesFor(code) {
        var out = [];
        for (var c in CULTURES) {
            if (CULTURES[c].indexOf(code) !== -1) out.push(c);
        }
        return out;
    }
    function valid(code) {
        return code === 'default' || !!lookup(code);
    }
    if (!valid(saved)) saved = 'default';
    // ?country=XX 参数：演示用，优先级最高，不写入 localStorage。
    function paramCode() {
        var m = /[?&]country=([A-Za-z]{2})(?:&|$)/.exec(location.search || '');
        if (!m) return null;
        var c = m[1].toUpperCase();
        return valid(c) ? c : null;
    }
    function store(code, source) {
        try {
            localStorage.setItem(KEY, code);
            localStorage.setItem(SRC_KEY, source);
        } catch (e) {}
    }
    function apply(code, source) {
        var region = code === 'default' ? null : lookup(code);
        var cultures = code === 'default' ? [] : culturesFor(code);
        var blocks = document.querySelectorAll('[data-region], [data-profile]');
        for (var i = 0; i < blocks.length; i++) {
            var show = false;
            var dr = blocks[i].getAttribute('data-region');
            if (dr && region && dr.split(' ').indexOf(region) !== -1) show = true;
            var dp = blocks[i].getAttribute('data-profile');
            if (dp) {
                var want = dp.split(' ');
                for (var j = 0; j < want.length; j++) {
                    if (cultures.indexOf(want[j]) !== -1) show = true;
                }
            }
            blocks[i].style.display = show ? 'block' : 'none';
        }
        if (badge) {
            if (code === 'default' || !region) {
                badge.textContent = '默认版 · Europe / elsewhere';
            } else {
                var label = code + ' · ' + REGIONS[region].label
                    + (cultures.indexOf('muslim') !== -1 ? ' + 穆斯林组' : '');
                badge.textContent = source === 'auto' ? '已自动检测：' + label : label;
            }
        }
        if (select) {
            // 检测到的国家可能不在下拉框的 33 国里（如 AR、CL）：动态加一个选项。
            var has = false;
            for (var k = 0; k < select.options.length; k++) {
                if (select.options[k].value === code) { has = true; break; }
            }
            if (!has && code !== 'default') {
                var opt = document.createElement('option');
                opt.value = code; opt.textContent = code;
                select.appendChild(opt);
            }
            select.value = code;
        }
    }
    if (select) {
        select.addEventListener('change', function () {
            var c = select.value;
            store(c, 'manual');
            apply(c, 'manual');
        });
    }
    // IP 自动检测：主接口 ipwho.is，备用 ipapi.co（均 HTTPS、免 key）；
    // 3 秒总超时；失败、超时、限流都静默回落，页面不受影响。
    function detectCountry(timeoutMs, cb) {
        var done = false;
        var timer = null;
        function finish(code) {
            if (done) return;
            done = true;
            if (timer) clearTimeout(timer);
            cb(code);
        }
        timer = setTimeout(function () { finish(null); }, timeoutMs);
        function parseIpwho(d) {
            return (d && d.success !== false && typeof d.country_code === 'string')
                ? d.country_code.toUpperCase() : null;
        }
        function parseIpapi(d) {
            return (d && !d.error && typeof d.country_code === 'string')
                ? d.country_code.toUpperCase() : null;
        }
        function tryUrl(url, parse, next) {
            if (typeof fetch === 'undefined') { finish(null); return; }
            fetch(url).then(function (resp) {
                if (!resp.ok) throw new Error('http ' + resp.status);
                return resp.json();
            }).then(function (data) {
                if (done) return;
                var code = parse(data);
                if (code && valid(code)) finish(code);
                else next();
            }).catch(function () { if (!done) next(); });
        }
        tryUrl('https://ipwho.is/', parseIpwho, function () {
            tryUrl('https://ipapi.co/json/', parseIpapi, function () { finish(null); });
        });
    }
    // 优先级：?country= 参数 > localStorage 手动选择 > IP 自动检测 > 默认版。
    var param = paramCode();
    if (param) {
        apply(param, 'param');
    } else if (src === 'manual') {
        apply(saved, 'manual');
    } else {
        // 旧版存值（没有 source 标记）一律当作手动选择保留，不被自动检测覆盖。
        if (!src && saved !== 'default') {
            try { localStorage.setItem(SRC_KEY, 'manual'); } catch (e) {}
            apply(saved, 'manual');
        } else {
            // 先按已存值（上次自动检测结果或默认版）显示，再在后台检测更新。
            apply(saved, src === 'auto' ? 'auto' : 'manual');
            detectCountry(3000, function (code) {
                if (code && code !== saved) {
                    saved = code;
                    store(code, 'auto');
                    apply(code, 'auto');
                }
            });
        }
    }
})();
"""

# Yandex Metrica 计数器代码（Yandex 官方标准代码，编号由 YANDEX_METRIKA_ID 填入）。
METRIKA_SNIPPET = """
<!-- Yandex.Metrika counter -->
<script type="text/javascript">
   (function(m,e,t,r,i,k,a){m[i]=m[i]||function(){(m[i].a=m[i].a||[]).push(arguments)};
   m[i].l=1*new Date();k=e.createElement(t),a=e.getElementsByTagName(t)[0],k.async=1,k.src=r,a.parentNode.insertBefore(k,a)})
   (window, document, "script", "https://mc.yandex.ru/metrika/tag.js", "ym");
   ym(__METRIKA_ID__, "init", {
        clickmap:true,
        trackLinks:true,
        accurateTrackBounce:true
   });
</script>
<noscript><div><img src="https://mc.yandex.ru/watch/__METRIKA_ID__" style="position:absolute; left:-9999px;" alt="" /></div></noscript>
<!-- /Yandex.Metrika counter -->
""".replace("__METRIKA_ID__", YANDEX_METRIKA_ID)

# ---------------------------------------------------------------- 渲染区
def esc(text: str) -> str:
    """转义 HTML 特殊字符，避免内容里的 < > & 破坏页面结构。"""
    return html.escape(text)


def render_facts() -> str:
    """城市速览：事实卡片网格。"""
    cards = "".join(
        f'<div class="fact"><b>{esc(value)}</b><span>{esc(label)}</span></div>'
        for label, value in FACTS
    )
    return f'<div class="facts">{cards}</div>'


def render_sights() -> str:
    """必去景点：每处景点一张卡片，带星标收藏按钮和门票价。"""
    cards = []
    for i, s in enumerate(SIGHTS):
        price = "Free entry" if s["price"] == 0 else f"≈ {s['price']} BYN entry"
        cards.append(
            f"""<article class="card">
      <span class="tag">{esc(s["tag"])}</span>
      <h3>{esc(s["name"])}</h3>
      <div class="local">{esc(s["name_local"])}</div>
      <p>{esc(s["desc"])}</p>
      <div class="metro">🚇 {esc(s["metro"])}</div>
      <div class="price">{price}</div>
      <button class="star" data-key="sight-{i}">☆ Save</button>
    </article>"""
        )
    return '<div class="cards">' + "".join(cards) + "</div>"


def render_foods() -> str:
    """必吃美食：两列小卡片，带约价；每道菜下面按访客档案加一行适配标注
    （✓ 能吃 / ⚠ 问清楚 / ✗ 避开），默认版不显示。原有文字不动。"""
    cards = []
    for i, (name, desc, price) in enumerate(FOODS):
        fits = "".join(
            f'<span class="fit" data-{"region" if g in REGION_GROUPS else "profile"}="{g}">{esc(note)}</span>'
            for g, note in FOOD_FIT.get(i, {}).items()
        )
        cards.append(
            f'<div class="food"><b>{esc(name)}</b> <span class="price">≈ {price} BYN</span>'
            f"<p>{esc(desc)}</p>{fits}</div>"
        )
    return f'<div class="food-list">{"".join(cards)}</div>'


def render_itinerary() -> str:
    """三日行程：每天一行。"""
    rows = "".join(
        f'<div class="day"><b>{esc(day)}</b><span>{esc(plan)}</span></div>'
        for day, plan in ITINERARY
    )
    return f'<div class="days">{rows}</div>'


def render_tips() -> str:
    """实用贴士：黄色提示框里的列表。"""
    items = "".join(f"<li>{esc(t)}</li>" for t in TIPS)
    return f'<ul class="tips">{items}</ul>'


def render_planner() -> str:
    """行程规划器：勾选景点 / 美食 + 天数 / 每天乘车次数，算出总花费（BYN 与 CNY）。"""
    sight_rows = "".join(
        f'<label class="pick"><input type="checkbox" data-kind="sight" data-price="{s["price"]}" value="sight-{i}">'
        f'<span class="p-name">{esc(s["name"])}</span>'
        f'<span class="p-price">{"Free" if s["price"] == 0 else "≈ " + str(s["price"]) + " BYN"}</span></label>'
        for i, s in enumerate(SIGHTS)
    )
    food_rows = "".join(
        f'<label class="pick"><input type="checkbox" data-kind="food" data-price="{price}" value="food-{i}">'
        f'<span class="p-name">{esc(name)}</span>'
        f'<span class="p-price">≈ {price} BYN</span></label>'
        for i, (name, _desc, price) in enumerate(FOODS)
    )
    return f"""<div class="planner">
      <h3>1 · Pick your sights</h3>
      {sight_rows}
      <h3>2 · Pick dishes to try</h3>
      {food_rows}
      <h3>3 · How long are you staying?</h3>
      <div class="plan-controls">
        <label>Days: <select id="plan-days"><option value="1">1 day</option><option value="2">2 days</option><option value="3" selected>3 days</option></select></label>
        <label>Metro rides per day: <select id="plan-rides"><option value="0">0</option><option value="2">2</option><option value="4" selected>4</option><option value="6">6</option><option value="8">8</option></select></label>
      </div>
      <div class="plan-total" id="plan-total"></div>
      <p class="plan-note">Prices are approximate (Nov 2026) — sights are mostly free, food is one serving each. Transport is charged at the metro fare of {METRO_FARE} BYN a ride (since 25 Nov 2026). CNY uses ≈ {EXCHANGE_RATE} CNY per BYN. Staying overnight? A hostel bed is ≈ 60 BYN/night, a mid-range hotel ≈ 150 BYN/night — add it to your total.</p>
      <button class="plan-clear" id="plan-clear" type="button">Clear my plan</button>
    </div>"""


def render_kit() -> str:
    """中国游客生存工具包：俄语常用语（点按复制）、汇率换算、交通票价、紧急电话。"""
    phrases = "".join(
        f'<div class="phrase"><span class="ru">{esc(ru)}</span><span class="lat">{esc(lat)}</span>'
        f'<span class="zh">{esc(zh)}</span><button class="copy" type="button" data-copy="{esc(ru)}">Copy</button></div>'
        for ru, lat, zh in PHRASES
    )
    fares = "".join(
        f'<div class="fare-row"><span>{esc(label)}</span><b>{esc(price)}</b></div>'
        for label, price in FARES
    )
    emg = "".join(
        f'<div class="emg-row"><span>{esc(label)}<small>{esc(note)}</small></span><b>{esc(number)}</b></div>'
        for label, number, note in EMERGENCY
    )
    return f"""<div class="kit-grid">
      <div class="kit-box">
        <h3>🗣️ Russian phrases — tap Copy</h3>
        {phrases}
        <p class="plan-note">Read the middle column out loud — it is how the Russian sounds in Latin letters.</p>
      </div>
      <div class="kit-box">
        <h3>💱 BYN ↔ CNY converter</h3>
        <div class="conv"><input id="conv-byn" type="number" min="0" step="0.01" placeholder="BYN"><span class="eq">⇄</span><input id="conv-cny" type="number" min="0" step="0.01" placeholder="CNY"></div>
        <p class="plan-note">Rate ≈ {EXCHANGE_RATE} CNY per BYN (25 Nov 2026) — indicative only; bank and card rates differ.</p>
        <h3>🚇 Transport fares</h3>
        {fares}
        <p class="plan-note">Fares rose on 25 Nov 2026 — check locally, they change often. Buy metro tokens at station counters or tap a bank card at the turnstile.</p>
      </div>
      <div class="kit-box">
        <h3>🆘 Emergency numbers</h3>
        {emg}
        <p class="plan-note">102 / 103 / 101 work from any phone in Belarus, no SIM balance needed.</p>
      </div>
      <div class="kit-box">
        <h3>🇨🇳 Good to know for Chinese visitors</h3>
        <p>WeChat Pay and Alipay are almost never accepted in Minsk — bring a Visa/Mastercard or cash in BYN. Russian is the everyday language; younger people speak some English. Plugs are type C / F, 220V. The Chinese Embassy's consular office is open Mon / Wed / Fri 09:00–11:30 at 67A Pobediteley Avenue.</p>
      </div>
    </div>"""


def render_chinese_food() -> str:
    """在哪买中国菜：四家中国食品店卡片 + 实用提醒。"""
    cards = []
    for s in CHINESE_STORES:
        cards.append(
            f"""<article class="card">
      <span class="tag">{esc(s["tag"])}</span>
      <h3>{esc(s["name"])}</h3>
      <div class="local">{esc(s["address"])}</div>
      <p>{esc(s["desc"])}</p>
      <div class="metro">🕙 {esc(s["hours"])}</div>
      <div class="metro">📞 {esc(s["phone"])}</div>
      <div class="metro">🚇 {esc(s["metro"])}</div>
    </article>"""
        )
    tips = "".join(f"<li>{esc(t)}</li>" for t in CHINESE_FOOD_TIPS)
    return '<div class="cards">' + "".join(cards) + "</div>" + f'<ul class="tips" style="margin-top:16px">{tips}</ul>'


def render_faq() -> str:
    """FAQ：可折叠的问答（<details>）+ 反馈表（存 localStorage，本页显示）。"""
    items = "".join(
        f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>"
        for q, a in FAQS
    )
    return f"""<div class="faq">{items}</div>
    <form class="feedback-form" id="fb-form">
      <h3>💬 Leave feedback</h3>
      <p class="lead" style="margin-bottom:0">Found a mistake, or have a tip of your own? Tell us — it helps the next visitor.</p>
      <label for="fb-name">Your name (optional)</label>
      <input id="fb-name" type="text" maxlength="40" placeholder="Anonymous">
      <label for="fb-rating">How was this guide?</label>
      <select id="fb-rating">
        <option value="5" selected>★★★★★ — Excellent</option>
        <option value="4">★★★★☆ — Good</option>
        <option value="3">★★★☆☆ — OK</option>
        <option value="2">★★☆☆☆ — Could be better</option>
        <option value="1">★☆☆☆☆ — Not helpful</option>
      </select>
      <label for="fb-message">Your message</label>
      <textarea id="fb-message" maxlength="500" placeholder="Write your feedback here…" required></textarea>
      <button type="submit">Send feedback</button>
      <p class="plan-note">This is a static page with no server — your feedback is saved in this browser only and shown below.</p>
    </form>
    <div id="fb-list"></div>
    <p class="plan-note" id="fb-empty">No feedback yet — be the first to leave one!</p>"""


def render_checklist() -> str:
    """行前准备清单：五组勾选项 + 进度条，勾选存 localStorage。"""
    groups = []
    idx = 0
    for group, items in CHECKLIST:
        rows = []
        for item in items:
            idx += 1
            rows.append(
                f'<label class="check-item"><input type="checkbox" value="item-{idx}">'
                f"<span>{esc(item)}</span></label>"
            )
        groups.append(
            f'<div class="check-group"><h3>{esc(group)}</h3>' + "".join(rows) + "</div>"
        )
    return f"""<div class="check-progress"><i id="check-bar"></i></div>
    <p class="check-count" id="check-count"></p>
    {''.join(groups)}
    <button class="plan-clear" id="check-clear" type="button">Clear my checklist</button>
    <p class="plan-note">Ticked items are saved in this browser, so you can close the page and come back to your list.</p>"""


def render_blog() -> str:
    """博客：三篇游记短文，点 Read more 展开全文。"""
    cards = []
    for post in BLOG_POSTS:
        cards.append(
            f"""<article class="blog-card">
      <h3>{esc(post["title"])}</h3>
      <div class="blog-date">{esc(post["date"])}</div>
      <p class="blog-excerpt">{esc(post["excerpt"])}</p>
      <details><summary>Read more</summary>
      <p class="blog-body">{esc(post["body"])}</p>
      </details>
    </article>"""
        )
    return "".join(cards)


def render_group_boxes(data: dict, as_list: bool = True) -> str:
    """按组渲染访客内容块：键是地区代码时打 data-region，键是文化组代码时
    打 data-profile，JS 按所选国家映射到地区组 / 文化组再控制显隐。
    默认版没有块。as_list=False 时内容是段落（博客页用），否则是列表。"""
    boxes = []
    for group, (title, lines) in data.items():
        attr = "region" if group in REGION_GROUPS else "profile"
        if as_list:
            inner = "<ul>" + "".join(f"<li>{line}</li>" for line in lines) + "</ul>"
        else:
            inner = "".join(f"<p>{line}</p>" for line in lines)
        boxes.append(
            f'<div class="profile-box" data-{attr}="{group}">'
            f"<h3>{title}</h3>{inner}</div>"
        )
    return "".join(boxes)


def render_profile_welcome() -> str:
    """首页访客提示框：地区组框 + 文化组框（放在 <main> 最前面）。"""
    return render_group_boxes(WELCOME_BOXES)


def render_profile_food() -> str:
    """美食三页的档案内容块：地区组 + 文化组，能吃什么 / 避开什么 + 点餐提示（放在正文后面）。"""
    return render_group_boxes(FOOD_BOXES)


def render_profile_sights() -> str:
    """景点三页的档案内容块：地区组 + 文化组提示（放在正文后面）。"""
    return render_group_boxes(SIGHTS_BOXES)


def profile_top(page: str) -> str:
    """页面顶部的档案块：首页是欢迎框；清单页是“出发前按你的地区准备”；
    博客页是每组一段访客提示。其余页面没有。"""
    if page == "index":
        return render_profile_welcome()
    if page == "checklist":
        return render_group_boxes(CHECKLIST_BOXES)
    if page == "blog":
        return render_group_boxes(BLOG_BOXES, as_list=False)
    return ""


def profile_bottom(page: str) -> str:
    """页面底部的档案块：美食三页 / 景点三页各一块；其余页面没有。"""
    if page in ("foods-guide", "foods-dishes", "foods-eating-out"):
        return render_profile_food()
    if page in ("sights-guide", "sights-old-town", "sights-landmarks"):
        return render_profile_sights()
    return ""


# ---------------------------------------------------------------- 基石内容金字塔（2026-12-04，老师录音新任务）
# 老师的要求：每个主题做一个三级内容金字塔 —— 1 级是总述性的基石文章
# （cornerstone），2 级是更具体的支撑文章，3 级是详细的支撑文章，
# 逐级往下链、逐级链回上一级；两个主题的金字塔互相独立，之间不加链接。
# 选了站里内容最丰富的两个主题：景点（Best Places）和美食（What to Eat），
# 各 1 篇基石 + 2 篇支撑。基石页进导航栏（全站可见）；支撑页只从上一级
# 链入，不进导航；2、3 级页面顶部有面包屑，显示三级位置。
# 正文只用站里已有的数据（SIGHTS / FOODS / ITINERARY / TIPS / PHRASES），
# 不编新事实；门票与餐价是 2026 年 11 月的约数。

def render_pyramid_up(href: str, title: str, label: str) -> str:
    """支撑文章底部的上行链接盒：链回上一级（基石或第二级），不链向另一个金字塔。"""
    return (
        f'<div class="pyramid"><b>{label}</b><br>'
        f'back to <a href="{href}">{esc(title)}</a>.</div>'
    )


def render_crumb(levels) -> str:
    """金字塔面包屑：levels 是 [(链接或 None, 标题), ...]，最后一级是当前页。"""
    parts = []
    for href, title in levels:
        if href:
            parts.append(f'<a href="{href}">{esc(title)}</a>')
        else:
            parts.append(esc(title))
    return '<p class="crumb">' + " &rsaquo; ".join(parts) + "</p>"


def render_pyramid_down(items) -> str:
    """基石文章底部的链接盒：链向本主题的两篇支撑文章。"""
    links = "".join(
        f'<li><a href="{href}">{esc(title)}</a> — {esc(note)}</li>'
        for href, title, note in items
    )
    return (
        f'<div class="pyramid"><b>Go deeper &darr;</b>'
        f'<ul>{links}</ul></div>'
    )


def render_sights_guide() -> str:
    """景点金字塔的基石文章：总述（general）—— 六处景点分三组，一句话一个。"""
    return """<div class="article">
      <p>Minsk's sights fall into three groups, and two or three days is enough to see the best of all three. This is the general picture — the cornerstone guide. The levels below go deeper: first a closer walk through the old town, then the great landmarks in full detail.</p>
      <h3>1 · Grand squares and memorials</h3>
      <p>The city's ceremonial axis runs along Independence Avenue. Two places carry it:</p>
      <ul>
        <li><b>Independence Square &amp; the Red Church</b> — city landmark; one of the largest squares in Europe; Metro Line 1, Ploshcha Lenina station.</li>
        <li><b>Victory Square</b> — memorial; the main WWII memorial, with its tall granite obelisk and eternal flame; Metro Line 1, Ploshcha Peramohi station.</li>
      </ul>
      <h3>2 · The old town</h3>
      <p>The Upper Town &amp; Freedom Square is the closest Minsk comes to an old town — the medieval market square, the city hall, and the blue-and-white Holy Spirit Cathedral from a 17th-century monastery. Across the river, Trinity Suburb and the Island of Tears keep the city's quieter, older side. This is the part of Minsk to wander on foot, and best at dusk.</p>
      <ul>
        <li><b>Upper Town &amp; Freedom Square</b> — old town walk; Metro Line 2, Nyamiha station.</li>
        <li><b>Island of Tears</b> — memorial; reached by footbridge from Trinity Suburb.</li>
      </ul>
      <h3>3 · The modern landmarks</h3>
      <p>Two buildings define the newer city:</p>
      <ul>
        <li><b>National Library of Belarus</b> — architectural wonder; a glass rhombicuboctahedron that changes colour after dark, with a panoramic observation deck (about 10 BYN); Metro Line 1, Uschod station.</li>
        <li><b>Minsk Gate</b> — city landmark; twin eleven-storey towers from 1953 that greet every traveller arriving by train; Metro Line 1, Ploshcha Lenina station.</li>
      </ul>
      <h3>How to see them</h3>
      <p>Almost everything above is free to see from the outside — the only ticket in this guide is the library's observation deck, about 10 BYN. The metro has 3 lines and is cheap; Line 1 runs under Independence Avenue, which makes it the easiest way to explore the main axis, and a ride costs 1.25 BYN. May to September is the best time for walking.</p>
    </div>""" + render_pyramid_down([
        ("sights-old-town.html", "Upper Town & Trinity Suburb: Minsk's Old Town Walk",
         "the old town, street by street — level 2, then the landmarks in detail at level 3"),
    ])


def render_sights_old_town() -> str:
    """景点金字塔的支撑文章 1：更具体（more precise）—— 老城区步行路线。"""
    return '<div class="article">' + render_crumb([("sights-guide.html", "Best Places in Minsk: The Essential Guide"), (None, "Upper Town & Trinity Suburb: Minsk's Old Town Walk")]) + """
      <p>The old town is small enough to cover on foot — but it is the part of Minsk where the city's age actually shows. Start at Nyamiha station on Metro Line 2 and walk up to Freedom Square, then on to Trinity Suburb and the Island of Tears.</p>
      <h3>Stop 1 · Upper Town &amp; Freedom Square</h3>
      <p>The medieval market square, the city hall, and the blue-and-white Holy Spirit Cathedral, part of a 17th-century monastery. One of the few pockets of pre-war Minsk still standing. Come at dusk, when the square empties and the cathedral turns pale blue in the evening light.</p>
      <p>What to look for: the cathedral first — its blue-and-white front is the landmark of the square — then the city hall, and the square itself, which was the city's medieval market. Everything here is free, and it is all on foot.</p>
      <h3>Stop 2 · Trinity Suburb</h3>
      <p>A short walk from the Upper Town, across the Svislach: low 19th-century houses in pastel colours, cafés on the ground floor, and the river on your right. This is the quietest corner of the centre — and the start of the footbridge to the Island of Tears.</p>
      <h3>Stop 3 · Island of Tears</h3>
      <p>A small artificial island in the Svislach, reached by the footbridge from Trinity Suburb. Its memorial complex honours the Belarusian soldiers who died in the Soviet–Afghan War of 1979–1989; the weeping angel statue is the island's most moving sight. It is a place to be quiet in, not a place to rush through.</p>
      <h3>Getting there &amp; practical</h3>
      <p>Get off at Nyamiha station (Metro Line 2) for the Upper Town, then walk — the whole route is on foot and free. It pairs with day 2 of the 3-day plan: the Museum of the Great Patriotic War in the morning, then the Island of Tears, Trinity Suburb and the Upper Town, and dinner on Freedom Square.</p>
    </div>""" + render_pyramid_down([
        ("sights-landmarks.html", "Minsk's Great Landmarks in Detail",
         "the great squares and the library, up close — level 3"),
    ]) + render_pyramid_up("sights-guide.html", "Best Places in Minsk: The Essential Guide", "&uarr; Back to the cornerstone")


def render_sights_landmarks() -> str:
    """景点金字塔的支撑文章 2：详细（detailed）—— 三处大地标 + 火车站门户。"""
    return '<div class="article">' + render_crumb([("sights-guide.html", "Best Places in Minsk: The Essential Guide"), ("sights-old-town.html", "Upper Town & Trinity Suburb: Minsk's Old Town Walk"), (None, "Minsk's Great Landmarks in Detail")]) + """
      <p>Three places carry the weight of Minsk's history, and a fourth greets you when you arrive. Here they are in detail — what each one is, what to look for, and how to get there.</p>
      <h3>Independence Square &amp; the Red Church</h3>
      <p>One of the largest squares in Europe, flanked by the House of Government from the early 1930s and the main building of Belarusian State University. On its western corner stands the Church of Saints Simon and Helena, built of dark red brick in 1905–1910 — the most photographed building in Minsk.</p>
      <p>What to look for: the red church first — its dark brick stands out against the pale stone of the square — then the long facade of the House of Government. Free to walk around; Metro Line 1, Ploshcha Lenina station.</p>
      <h3>Victory Square</h3>
      <p>Minsk's main WWII memorial: a tall granite obelisk crowned with the Order of Victory, an eternal flame burning at its foot, and an underground hall of memory whose walls carry the names of decorated soldiers and partisans.</p>
      <p>What to look for: the obelisk and the flame above ground, then go down into the hall of memory — the names on the walls are the point of the place. Free; Metro Line 1, Ploshcha Peramohi station.</p>
      <h3>National Library of Belarus</h3>
      <p>A glass rhombicuboctahedron opened in 2006, rising more than twenty storeys high and changing colour after dark — Minsk's most futuristic landmark. The top-floor observation deck gives a panoramic view over the whole city.</p>
      <p>What to look for: the building itself by day, then the colours after dark — blue, green, red — visible from half the city. The observation deck costs about 10 BYN; Metro Line 1, Uschod station. Go just before sunset and stay for the lights coming on.</p>
      <h3>Minsk Gate</h3>
      <p>Twin eleven-storey towers in Stalinist Empire style, completed in 1953 to greet every traveller arriving by train. One tower carries the largest clock in Belarus — many visitors take their first Minsk photo right here.</p>
      <p>What to look for: the two towers framing the station square, and the clock — the largest in the country. Free; Metro Line 1, Ploshcha Lenina station, right outside the railway station.</p>
      <h3>Putting them together</h3>
      <p>All four sit on Metro Line 1, along Independence Avenue — Line 1 runs under the avenue, which makes it the easiest way to explore the main axis, at 1.25 BYN a ride. Day 1 of the 3-day plan walks this axis: Independence Square, the Red Church, a walk down Independence Avenue, Victory Square, and sunset in Gorky Park. The only ticket among the four is the library's observation deck, about 10 BYN; everything else is free.</p>
    </div>""" + render_pyramid_up("sights-old-town.html", "Upper Town & Trinity Suburb: Minsk's Old Town Walk", "&uarr; Back one level")


def render_foods_guide() -> str:
    """美食金字塔的基石文章：总述（general）—— 四样必吃，一句话一样。"""
    return """<div class="article">
      <p>Belarusian food is hearty and warming — built for cold winters and long walks. This is the general picture — the cornerstone guide. Four things to try, and they cost very little: the most expensive dish on this page is about 14 BYN.</p>
      <h3>The four essentials</h3>
      <p><b>Draniki</b> (about 12 BYN) — the national dish: potato pancakes, golden and crisp outside, soft inside, always with sour cream.</p>
      <p><b>Borscht</b> (about 9 BYN) — deep-red beetroot soup with sour cream and dark bread, the warmest thing you can eat on a cold day.</p>
      <p><b>Kvass</b> (about 3 BYN) — a lightly sweet, slightly fizzy drink fermented from dark bread, sold on street corners in summer.</p>
      <p><b>Kolduny</b> (about 14 BYN) — hearty meat-filled dumplings with butter and sour cream, made for the end of a long day of walking.</p>
      <h3>What a meal costs</h3>
      <p>A main dish plus a drink is roughly 12–20 BYN. Prices are 2026 approximate — one serving each.</p>
      <h3>Where to try them</h3>
      <p>Any local restaurant in the centre serves all four — the 3-day plan ends day 2 with dinner on Freedom Square and day 3 with draniki at a local restaurant. Order in Russian if you can; a few words go a long way, and younger staff speak some English.</p>
    </div>""" + render_pyramid_down([
        ("foods-dishes.html", "Belarusian Classics on the Plate",
         "the three dishes, up close — level 2, then the practical detail at level 3"),
    ])


def render_foods_dishes() -> str:
    """美食金字塔的支撑文章 1：更具体（more precise）—— 三道主菜 + 饮品，逐个细说。"""
    return '<div class="article">' + render_crumb([("foods-guide.html", "What to Eat in Minsk: The Essential Guide"), (None, "Belarusian Classics on the Plate")]) + """
      <p>Three dishes and one drink. Here is what each one actually is — what goes into it, how it arrives at the table, and when to order it.</p>
      <h3>Draniki — potato pancakes (about 12 BYN)</h3>
      <p>Grated potato, fried until golden and crisp outside and soft inside. Always with a spoonful of sour cream on top. It is the national dish, and every restaurant has its own version — order it as your main, and expect to be full afterwards.</p>
      <h3>Borscht — beetroot soup (about 9 BYN)</h3>
      <p>A deep-red beetroot soup served with sour cream and dark bread. It is the warmest thing you can eat on a cold day, and the cheapest hot meal in this guide — a good lunch when you come in from the cold.</p>
      <h3>Kolduny — meat dumplings (about 14 BYN)</h3>
      <p>Hearty meat-filled dumplings served with butter and sour cream. Made for the end of a long day of walking — order them when you are properly hungry, not as a snack. They are the most expensive dish in this guide, and still about 14 BYN.</p>
      <h3>Kvass — the drink (about 3 BYN a cup)</h3>
      <p>A lightly sweet, slightly fizzy drink fermented from dark bread. Sold on street corners in summer for a couple of rubles a cup — the cheapest taste of Minsk there is, and the right drink with draniki on a warm day.</p>
    </div>""" + render_pyramid_down([
        ("foods-eating-out.html", "Eating Out in Minsk: Prices, Places & How to Order",
         "the practical detail — level 3"),
    ]) + render_pyramid_up("foods-guide.html", "What to Eat in Minsk: The Essential Guide", "&uarr; Back to the cornerstone")


def render_foods_eating_out() -> str:
    """美食金字塔的支撑文章 2：详细（detailed）—— 价格、地点、点餐用语、付款。"""
    return '<div class="article">' + render_crumb([("foods-guide.html", "What to Eat in Minsk: The Essential Guide"), ("foods-dishes.html", "Belarusian Classics on the Plate"), (None, "Eating Out in Minsk: Prices, Places & How to Order")]) + """
      <p>Eating out in Minsk is simple and cheap. The detail that matters: what things cost, where to go, and the words to order with.</p>
      <h3>What things cost</h3>
      <ul>
        <li><b>Draniki</b> — about 12 BYN</li>
        <li><b>Borscht</b> — about 9 BYN</li>
        <li><b>Kolduny</b> — about 14 BYN</li>
        <li><b>Kvass</b> — about 3 BYN a cup</li>
      </ul>
      <p>A main dish plus a drink is roughly 12–20 BYN. Prices are 2026 approximate — one serving each.</p>
      <h3>Where to eat</h3>
      <p>Local restaurants in the centre serve all four dishes. The 3-day plan suggests the rhythm: dinner on Freedom Square on day 2, and draniki at a local restaurant on day 3. In summer, look for kvass sold on street corners.</p>
      <h3>How to order</h3>
      <p>Russian is the everyday language. These phrases cover most meals:</p>
      <ul>
        <li><b>Здравствуйте</b> (Zdravstvuyte) — Hello</li>
        <li><b>Сколько это стоит?</b> (Skol'ko eto stoit?) — How much is this?</li>
        <li><b>Пожалуйста</b> (Pozhalusta) — Please</li>
        <li><b>Счёт, пожалуйста</b> (Schyot, pozhalusta) — The bill, please</li>
        <li><b>Спасибо</b> (Spasibo) — Thank you</li>
        <li><b>Я не понимаю</b> (Ya ne ponimayu) — I don't understand</li>
        <li><b>Вы говорите по-английски?</b> (Vy govorite po-angliyski?) — Do you speak English?</li>
      </ul>
      <p>Younger people speak some English, and pointing at the menu always works.</p>
      <h3>Paying</h3>
      <p>Cards are widely accepted in restaurants, but keep some cash for small shops and market stalls. WeChat Pay and Alipay are almost never accepted in Minsk — bring a Visa or Mastercard, or cash in BYN.</p>
    </div>""" + render_pyramid_up("foods-dishes.html", "Belarusian Classics on the Plate", "&uarr; Back one level")


# ---------------------------------------------------------------- 多页面
# 老师要求（2026-12-03，黑板）：FAQ + 反馈、清单、博客各做成独立页面，
# 首页只保留原有栏目，导航栏链接到这三个新页面。
# 每个页面都是完整独立的单文件：同一套页眉 / 导航 / 页脚 / 样式，
# 只加载自己需要的 JS（带星标收藏的 JS 只在首页，因为只有首页有星标）。
NAV_SECTIONS = [
    ("facts", "At a glance"),
    ("sights", "Best places"),
    ("foods", "What to eat"),
    ("plan", "3-day plan"),
    ("planner", "My planner"),
    ("tips", "Good to know"),
    ("kit", "For Chinese visitors"),
    ("chinese-food", "Chinese food"),
]
NAV_PAGES = [
    ("sights-guide", "Sights guide"),
    ("foods-guide", "Food guide"),
    ("faq", "FAQ &amp; Feedback"),
    ("checklist", "Checklist"),
    ("blog", "Blog"),
]

# 首页的 8 个栏目：(锚点, 标题, 导语, 渲染函数)。
INDEX_SECTIONS = [
    ("facts", "At a Glance",
     "A few numbers to know before you arrive in Minsk.", render_facts),
    ("sights", "Best Places in Minsk",
     "The best things to do in Minsk — grand squares, memorials and one very futuristic library. <span id=\"fav-count\"></span> <a href=\"sights-guide.html\">Read the essential guide &rarr;</a>",
     render_sights),
    ("foods", "What to Eat",
     "Belarusian food is hearty and warming — don't miss these four. <a href=\"foods-guide.html\">Read the essential guide &rarr;</a>", render_foods),
    ("plan", "3-Day Plan",
     "At this pace, three days covers all the highlights — unhurried.", render_itinerary),
    ("planner", "My Minsk Planner",
     "Other guides hand you a fixed itinerary. Build your own here — tick what you want to see and eat, and see what the trip costs. Your choices are saved in this browser.",
     render_planner),
    ("tips", "Good to Know",
     "A quick read before you go saves a few wrong turns.", render_tips),
    ("kit", "Survival Kit for Chinese Visitors",
     "Most Minsk guides are written for English speakers. This one is for visitors from China — phrases, money, fares and emergency numbers in one place.",
     render_kit),
    ("chinese-food", "Where to Buy Chinese Food",
     "Craving a taste of home? These shops sell Chinese sauces, hot pot bases, noodles, tofu and snacks — with addresses, hours and phone numbers.",
     render_chinese_food),
]

# 三个独立页面各只有 1 个栏目。
SUB_SECTIONS = {
    "faq": ("faq", "FAQ &amp; Feedback",
            "The questions every visitor asks before coming to Minsk — tap a question to see the answer.",
            render_faq),
    "checklist": ("checklist", "Checklist: Before You Go",
                  "Tick things off as you pack. Winter in Minsk is properly cold — the warm clothes are the ones that matter most.",
                  render_checklist),
    "blog": ("blog", "Blog",
             "Short notes from Minsk — first impressions, the library at night, and winter in the city.",
             render_blog),
    "sights-guide": ("sights-guide", "Best Places in Minsk: The Essential Guide",
                     "The cornerstone guide to Minsk's sights — level 1, the general picture. The articles below go deeper, level by level.",
                     render_sights_guide),
    "sights-old-town": ("sights-old-town", "Upper Town & Trinity Suburb: Minsk's Old Town Walk",
                        "A closer look at Minsk's oldest streets — the second level of the sights pyramid.",
                        render_sights_old_town),
    "sights-landmarks": ("sights-landmarks", "Minsk's Great Landmarks in Detail",
                         "A detailed look at the city's grand squares and its futuristic library — the third level of the sights pyramid.",
                         render_sights_landmarks),
    "foods-guide": ("foods-guide", "What to Eat in Minsk: The Essential Guide",
                    "The cornerstone guide to eating in Minsk — level 1, the general picture. The articles below go deeper, level by level.",
                    render_foods_guide),
    "foods-dishes": ("foods-dishes", "Belarusian Classics on the Plate",
                     "A closer look at the three dishes every visitor should try — the second level of the foods pyramid.",
                     render_foods_dishes),
    "foods-eating-out": ("foods-eating-out", "Eating Out in Minsk: Prices, Places & How to Order",
                         "The practical detail: what things cost, where to eat, and the words to order with — the third level of the foods pyramid.",
                         render_foods_eating_out),
}

PAGE_META = {
    "index": {
        "file": "index.html",
        "title": PAGE_TITLE,
        "description": META_DESCRIPTION,
        "scripts": [JS, JS_COUNTER, JS_PLANNER, JS_KIT],
    },
    "faq": {
        "file": "faq.html",
        "title": "FAQ & Feedback — Minsk City Guide",
        "description": "Frequently asked questions about visiting Minsk — visa, money, safety, transport — plus a feedback form.",
        "scripts": [JS_COUNTER, JS_FEEDBACK],
    },
    "checklist": {
        "file": "checklist.html",
        "title": "Checklist: Before You Go — Minsk City Guide",
        "description": "Packing checklist for a trip to Minsk — documents, money, clothes, electronics and health.",
        "scripts": [JS_COUNTER, JS_CHECKLIST],
    },
    "blog": {
        "file": "blog.html",
        "title": "Blog — Minsk City Guide",
        "description": "Short notes from Minsk — first impressions, the National Library at night, and winter in the city.",
        "scripts": [JS_COUNTER],
    },
    "sights-guide": {
        "file": "sights-guide.html",
        "title": "Best Places in Minsk: The Essential Guide — Minsk City Guide",
        "description": "The essential guide to the best places in Minsk — grand squares, the old town and the National Library, with two deeper guides.",
        "scripts": [JS_COUNTER],
    },
    "sights-old-town": {
        "file": "sights-old-town.html",
        "title": "Upper Town & Trinity Suburb: Minsk's Old Town Walk — Minsk City Guide",
        "description": "A closer look at Minsk's old town — Upper Town, Freedom Square, Trinity Suburb and the Island of Tears, on foot.",
        "scripts": [JS_COUNTER],
    },
    "sights-landmarks": {
        "file": "sights-landmarks.html",
        "title": "Minsk's Great Landmarks in Detail — Minsk City Guide",
        "description": "Independence Square, Victory Square, the National Library and Minsk Gate — the great landmarks of Minsk in detail.",
        "scripts": [JS_COUNTER],
    },
    "foods-guide": {
        "file": "foods-guide.html",
        "title": "What to Eat in Minsk: The Essential Guide — Minsk City Guide",
        "description": "The essential guide to eating in Minsk — draniki, borscht, kvass and kolduny, with two deeper guides.",
        "scripts": [JS_COUNTER],
    },
    "foods-dishes": {
        "file": "foods-dishes.html",
        "title": "Belarusian Classics on the Plate — Minsk City Guide",
        "description": "Draniki, borscht, kolduny and kvass — the classic Belarusian dishes, up close.",
        "scripts": [JS_COUNTER],
    },
    "foods-eating-out": {
        "file": "foods-eating-out.html",
        "title": "Eating Out in Minsk: Prices, Places & How to Order — Minsk City Guide",
        "description": "Eating out in Minsk — what things cost, where to eat, and the Russian phrases to order with.",
        "scripts": [JS_COUNTER],
    },
}

# 访客档案 JS（2026-12-10）：每个页面都加载，选择器在导航栏，选择存 localStorage。
for _meta in PAGE_META.values():
    _meta["scripts"].append(JS_PROFILE)


def render_nav(current: str) -> str:
    """导航栏：首页栏目在首页用锚点，在子页面上指向 index.html#栏目；
    三个新页面互相链接，当前页高亮。"""
    links = []
    for anchor, label in NAV_SECTIONS:
        href = f"#{anchor}" if current == "index" else f"index.html#{anchor}"
        links.append(f'<a href="{href}">{label}</a>')
    for page, label in NAV_PAGES:
        cls = ' class="active"' if page == current else ""
        links.append(f'<a href="{page}.html"{cls}>{label}</a>')
    groups = []
    for region, countries in COUNTRY_OPTIONS:
        label = REGION_GROUPS[region][0]
        opts = "".join(
            f'<option value="{code}">{esc(name)} ({code})</option>'
            for code, name in countries
        )
        groups.append(f'<optgroup label="{esc(label)}">{opts}</optgroup>')
    picker = (
        '<label class="visitor-pick">🌍 Where are you from? '
        '<select id="visitor-profile">'
        '<option value="default">Europe / elsewhere (default)</option>'
        + "".join(groups)
        + "</select>"
        '<span class="visitor-badge" id="visitor-badge">默认版 · Europe / elsewhere</span></label>'
    )
    return "<nav>\n  " + "\n  ".join(links) + "\n  " + picker + "\n</nav>"


def build_page(page: str = "index") -> str:
    """组装一个完整 HTML 页面：index 为首页，faq / checklist / blog 各为独立页面。"""
    meta = PAGE_META[page]
    sections = INDEX_SECTIONS if page == "index" else [SUB_SECTIONS[page]]
    body = "".join(
        f'  <section id="{sid}">\n    <h2>{h2}</h2>\n    <p class="lead">{lead}</p>\n    {fn()}\n  </section>\n'
        for sid, h2, lead, fn in sections
    )
    scripts = "\n".join(f"<script>{js}</script>" for js in meta["scripts"])
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{esc(meta["title"])}</title>
<meta name="description" content="{esc(meta["description"])}">
{METRIKA_SNIPPET}
<style>{CSS}</style>
</head>
<body>
<header class="hero">
  <div class="kicker">MINSK · BELARUS</div>
  <h1>Minsk City Guide</h1>
  <div class="tagline">{esc(CITY["tagline"])}</div>
  <p class="intro">{esc(CITY["intro"])}</p>
</header>
{render_nav(page)}
<main>
{profile_top(page)}{body}{profile_bottom(page)}</main>
<footer>
  {esc(CITY["name_zh"])} · Minsk City Guide — a short Minsk guide generated by the Python script generate.py.
  Edit the data in the script and run it again to update the page.
  <p class="counter">Visits from this browser: <span id="visit-count">…</span></p>
</footer>
{scripts}
</body>
</html>
"""


def main() -> None:
    """生成全部四个页面，放到脚本所在的目录。"""
    base = Path(__file__).resolve().parent
    for page, meta in PAGE_META.items():
        out = base / meta["file"]
        out.write_text(build_page(page), encoding="utf-8")
        print(f"已生成：{out}")
    print(f"标题 {len(PAGE_TITLE)} 字符 · 描述 {len(META_DESCRIPTION)} 字符")
    print(f"景点 {len(SIGHTS)} 个 · 美食 {len(FOODS)} 种 · 行程 {len(ITINERARY)} 天 · 贴士 {len(TIPS)} 条")
    print(f"规划器：景点 {len(SIGHTS)} + 美食 {len(FOODS)} · 生存工具包：常用语 {len(PHRASES)} 条 · 票价 {len(FARES)} 项 · 紧急电话 {len(EMERGENCY)} 条")
    print(f"中国食品店 {len(CHINESE_STORES)} 家 · 买菜提醒 {len(CHINESE_FOOD_TIPS)} 条")
    print(f"FAQ {len(FAQS)} 条 · 清单 {sum(len(items) for _g, items in CHECKLIST)} 项（{len(CHECKLIST)} 组）· 博客 {len(BLOG_POSTS)} 篇")
    print("基石金字塔：景点 1 篇基石 + 2 篇支撑 · 美食 1 篇基石 + 2 篇支撑（共 6 个新页面）")
    print(f"访客档案：{len(REGION_GROUPS)} 个地区组（{sum(len(v[1]) for v in REGION_GROUPS.values())} 个国家代码）+ {len(CULTURE_GROUPS)} 个文化组 · 国家下拉框在导航栏，徽章显示国家代码 + 地区组，选择存 localStorage（国家代码），旧存值 china/muslim/india 映射到 CN/TR/IN · 自动检测：ipwho.is（备用 ipapi.co），优先级 ?country= 参数 > 手动选择 > IP 检测 > 默认版")


if __name__ == "__main__":
    main()
