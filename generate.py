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
import json
from pathlib import Path

# ---------------------------------------------------------------- 网站信息
# 标题标签：就是长尾关键词 Minsk city guide 本身（上周原版标题，今晚任务直接沿用）。
PAGE_TITLE = "Minsk City Guide"
# meta 描述：143 个字符，自然包含长尾词 things to do in Minsk（老师清单里“描述”是关键词布置位置之一）。
META_DESCRIPTION = (
    "Planning a trip to Minsk? Discover the best things to do in Minsk: "
    "Independence Square, the National Library, local food and a 3-day itinerary."
)

# ---------------------------------------------------------------- 多语言（2026-12-11）
# 语言切换：导航栏里的语言下拉框，纯手动 —— 选国家不会自动换语言，
# 也不按 IP 判断语言。选择存 localStorage（minsk-language），换页、刷新
# 后保持；地址栏 ?lang=en|ru|zh 参数优先级最高。切换后更新 <html lang>
# 和 document.title。词典 I18N 由 i18n-work/out/*.json 合并生成，
# 不要手改 —— 改翻译请改 JSON 后重新运行合并脚本。
# BEGIN I18N DICT
I18N = {
    "blog_0_date": {"en": "28 November 2026", "ru": "28 ноября 2026", "zh": "2026年11月28日"},
    "blog_0_excerpt": {"en": "Wide avenues, a quiet metro, and the best potato pancakes I have ever had.", "ru": "Широкие проспекты, тихое метро и лучшие драники, которые я когда-либо пробовал.", "zh": "宽阔的大道、安静的地铁，还有我吃过的最好吃的土豆煎饼。"},
    "blog_0_title": {"en": "My first evening in Minsk", "ru": "Мой первый вечер в Минске", "zh": "我在明斯克的第一个夜晚"},
    "blog_1_date": {"en": "30 November 2026", "ru": "30 ноября 2026", "zh": "2026年11月30日"},
    "blog_1_excerpt": {"en": "A glass rhombicuboctahedron that changes colour after dark — and the best view in town.", "ru": "Стеклянный ромбокубооктаэдр, который меняет цвет после наступления темноты, — и лучший вид в городе.", "zh": "一座玻璃菱形十二面体建筑，入夜后会变换色彩——也是全城最好的观景点。"},
    "blog_1_title": {"en": "The National Library at night: a diamond over the city", "ru": "Национальная библиотека ночью: алмаз над городом", "zh": "夜幕下的国家图书馆：城市上空的一颗钻石"},
    "blog_2_date": {"en": "3 December 2026", "ru": "3 декабря 2026", "zh": "2026年12月3日"},
    "blog_2_excerpt": {"en": "Christmas markets, an ice rink, and borscht that tastes better in the cold.", "ru": "Рождественские ярмарки, каток и борщ, который на морозе вкуснее вдвойне.", "zh": "圣诞集市、溜冰场，还有在寒冷中味道更棒的红菜汤。"},
    "blog_2_title": {"en": "Winter is coming: what Minsk looks like in December", "ru": "Зима близко: как выглядит Минск в декабре", "zh": "冬天来了：十二月的明斯克是什么样子"},
    "blog_readmore": {"en": "Read more", "ru": "Читать дальше", "zh": "阅读更多"},
    "cfood_tip_0": {"en": "What you can find: soy sauce, black vinegar, chilli oil, hot pot base, dried noodles, rice, tofu, Lao Gan Ma, instant noodles, Chinese snacks and tea.", "ru": "Что можно найти: соевый соус, чёрный уксус, чили-масло, основу для хот-пота, сушёную лапшу, рис, тофу, Lao Gan Ma, лапшу быстрого приготовления, китайские снеки и чай.", "zh": "可以买到：酱油、黑醋、辣椒油、火锅底料、干面条、大米、豆腐、老干妈、方便面、中国零食和茶叶。"},
    "cfood_tip_1": {"en": "Prices are higher than in China — one local review notes the same goods cost about 3× less on Pinduoduo. Bring your favourite spices from home if you can.", "ru": "Цены выше, чем в Китае: по одному из местных отзывов, те же товары на Pinduoduo стоят примерно в 3 раза дешевле. Если можете, привезите любимые специи из дома.", "zh": "价格比中国高——据一位当地网友的评价，同样的商品在拼多多上大约便宜 3 倍。如果可以，请从国内带上您喜欢的调味料。"},
    "cfood_tip_2": {"en": "Fresh Chinese greens are the hardest to find — check the stalls at Komarovka market first.", "ru": "Свежая китайская зелень — самое труднодоступное: сначала проверьте прилавки на Комаровском рынке.", "zh": "新鲜的中国绿叶菜最难买到——请先去科马罗夫卡市场的摊位看看。"},
    "cfood_tip_3": {"en": "HoGo takes cards and delivers; most shops take cards too. Hours at the smaller shops change — call before you go.", "ru": "HoGo принимает карты и доставляет заказы; в большинстве магазинов карты тоже принимают. Часы работы маленьких магазинов меняются — позвоните перед визитом.", "zh": "HoGo 支持刷卡并提供送货；大多数商店也支持刷卡。小店的营业时间常有变动——去之前请先打电话确认。"},
    "chk_allset": {"en": " — all set! 🎒", "ru": " — всё готово! 🎒", "zh": " — 全部搞定！🎒"},
    "chk_clear": {"en": "Clear my checklist", "ru": "Очистить мой список", "zh": "清空我的清单"},
    "chk_count": {"en": "Packed {done} of {total} items", "ru": "Собрано {done} из {total} вещей", "zh": "已打包 {done} / {total} 件物品"},
    "chk_group_0": {"en": "📄 Documents", "ru": "📄 Документы", "zh": "📄 证件"},
    "chk_group_1": {"en": "💵 Money", "ru": "💵 Деньги", "zh": "💵 钱"},
    "chk_group_2": {"en": "🧥 Clothes", "ru": "🧥 Одежда", "zh": "🧥 衣服"},
    "chk_group_3": {"en": "🔌 Electronics", "ru": "🔌 Электроника", "zh": "🔌 电子产品"},
    "chk_group_4": {"en": "🩹 Health & extras", "ru": "🩹 Здоровье и прочее", "zh": "🩹 健康与杂物"},
    "chk_item_1": {"en": "Passport (valid for at least 6 months after your trip)", "ru": "Паспорт (действителен ещё минимум 6 месяцев после поездки)", "zh": "护照（行程结束后至少还有6个月有效期）"},
    "chk_item_10": {"en": "Comfortable walking shoes (you will walk a lot)", "ru": "Удобная обувь для ходьбы (ходить придётся много)", "zh": "舒适的步行鞋（要走很多路）"},
    "chk_item_11": {"en": "Rain jacket or umbrella", "ru": "Дождевик или зонт", "zh": "雨衣或雨伞"},
    "chk_item_12": {"en": "Layers: thermal top, sweater, scarf, gloves, hat", "ru": "Слои одежды: термобельё, свитер, шарф, перчатки, шапка", "zh": "分层穿衣：保暖内衣、毛衣、围巾、手套、帽子"},
    "chk_item_13": {"en": "Phone + charger", "ru": "Телефон + зарядка", "zh": "手机 + 充电器"},
    "chk_item_14": {"en": "Power bank", "ru": "Внешний аккумулятор (power bank)", "zh": "充电宝"},
    "chk_item_15": {"en": "Plug adapter — Belarus uses type C / F, 220V", "ru": "Переходник для розетки — в Беларуси розетки типа C / F, 220 В", "zh": "转换插头——白俄罗斯使用C / F型插座，220V"},
    "chk_item_16": {"en": "Headphones for the flight", "ru": "Наушники для перелёта", "zh": "飞行途中用的耳机"},
    "chk_item_17": {"en": "Any medicines you take regularly", "ru": "Лекарства, которые вы принимаете регулярно", "zh": "平时常服的药品"},
    "chk_item_18": {"en": "Sunscreen (summer) / lip balm (winter)", "ru": "Солнцезащитный крем (летом) / бальзам для губ (зимой)", "zh": "防晒霜（夏天）/ 润唇膏（冬天）"},
    "chk_item_19": {"en": "Water bottle", "ru": "Бутылка для воды", "zh": "水杯"},
    "chk_item_2": {"en": "Return ticket and hotel booking confirmation", "ru": "Обратный билет и подтверждение брони отеля", "zh": "返程机票和酒店预订确认单"},
    "chk_item_20": {"en": "Snacks for the flight", "ru": "Перекус в самолёт", "zh": "飞机上的零食"},
    "chk_item_3": {"en": "Travel insurance", "ru": "Туристическая страховка", "zh": "旅行保险"},
    "chk_item_4": {"en": "Visa — if your passport needs one (Chinese passport: visa-free up to 30 days)", "ru": "Виза — если она нужна для вашего паспорта (для паспорта Китая: без визы до 30 дней)", "zh": "签证——如果你的护照需要的话（中国护照：免签最多30天）"},
    "chk_item_5": {"en": "Paper + phone copies of passport, tickets and insurance", "ru": "Бумажные и телефонные копии паспорта, билетов и страховки", "zh": "护照、机票和保险的纸质复印件和手机存档"},
    "chk_item_6": {"en": "Some Belarusian rubles (BYN) in cash", "ru": "Немного наличных белорусских рублей (BYN)", "zh": "一些白俄罗斯卢布（BYN）现金"},
    "chk_item_7": {"en": "Bank card (Visa / Mastercard) — check it works abroad", "ru": "Банковская карта (Visa / Mastercard) — проверьте, что она работает за границей", "zh": "银行卡（Visa / Mastercard）——确认在国外能正常使用"},
    "chk_item_8": {"en": "Small change for buses and market stalls", "ru": "Мелочь для автобусов и рыночных лотков", "zh": "坐公交和逛市场用的零钱"},
    "chk_item_9": {"en": "Warm jacket — winters are well below zero", "ru": "Тёплая куртка — зимой здесь значительно ниже нуля", "zh": "保暖外套——冬天远低于零度"},
    "chk_note": {"en": "Ticked items are saved in this browser, so you can close the page and come back to your list.", "ru": "Отмеченные пункты сохраняются в этом браузере, так что можно закрыть страницу и вернуться к списку позже.", "zh": "勾选的项目会保存在当前浏览器中，关闭页面后回来清单还在。"},
    "copied": {"en": "Copied ✓", "ru": "Скопировано ✓", "zh": "已复制 ✓"},
    "copy_btn": {"en": "Copy", "ru": "Копировать", "zh": "复制"},
    "emg_0_label": {"en": "Police", "ru": "Полиция", "zh": "警察"},
    "emg_1_label": {"en": "Ambulance", "ru": "Скорая помощь", "zh": "救护车"},
    "emg_2_label": {"en": "Fire", "ru": "Пожарная служба", "zh": "消防"},
    "emg_3_label": {"en": "Chinese Embassy — consular protection (24h)", "ru": "Посольство Китая — консульская защита (круглосуточно)", "zh": "中国大使馆——领事保护（24小时）"},
    "emg_3_note": {"en": "Call first in an emergency", "ru": "В экстренной ситуации звоните сначала сюда", "zh": "紧急情况下请先拨打此电话"},
    "emg_4_label": {"en": "Chinese Embassy — consular inquiries (Chinese)", "ru": "Посольство Китая — консульские вопросы (на китайском языке)", "zh": "中国大使馆——领事咨询（中文服务）"},
    "emg_4_note": {"en": "Mon–Fri 14:00–18:00 Minsk time", "ru": "Пн–Пт 14:00–18:00 по минскому времени", "zh": "周一至周五 14:00–18:00（明斯克时间）"},
    "emg_5_label": {"en": "Chinese Embassy address", "ru": "Адрес Посольства Китая", "zh": "中国大使馆地址"},
    "emg_5_note": {"en": "Consular office: Mon / Wed / Fri 09:00–11:30", "ru": "Консульский отдел: пн / ср / пт 09:00–11:30", "zh": "领事部：周一 / 周三 / 周五 09:00–11:30"},
    "fact_0_label": {"en": "Population", "ru": "Население", "zh": "人口"},
    "fact_0_value": {"en": "Around 2 million", "ru": "Около 2 миллионов", "zh": "约200万"},
    "fact_1_label": {"en": "Currency", "ru": "Валюта", "zh": "货币"},
    "fact_1_value": {"en": "Belarusian Ruble (BYN)", "ru": "Белорусский рубль (BYN)", "zh": "白俄罗斯卢布（BYN）"},
    "fact_2_label": {"en": "Languages", "ru": "Языки", "zh": "语言"},
    "fact_2_value": {"en": "Russian, Belarusian", "ru": "Русский, белорусский", "zh": "俄语、白俄罗斯语"},
    "fact_3_label": {"en": "Metro", "ru": "Метро", "zh": "地铁"},
    "fact_3_value": {"en": "3 lines", "ru": "3 линии", "zh": "3条线路"},
    "fact_4_label": {"en": "Best season", "ru": "Лучший сезон", "zh": "最佳季节"},
    "fact_4_value": {"en": "May – September", "ru": "Май — сентябрь", "zh": "5月—9月"},
    "fact_5_label": {"en": "Time zone", "ru": "Часовой пояс", "zh": "时区"},
    "fact_5_value": {"en": "UTC+3", "ru": "UTC+3", "zh": "UTC+3"},
    "faq_a0": {"en": "Chinese passport holders can stay in Belarus visa-free for up to 30 days per visit (90 days a year) under the China–Belarus agreement. Bring a valid passport, a return ticket and proof of funds. Visa rules change — check the latest requirements before you travel.", "ru": "Граждане Китая могут находиться в Беларуси без визы до 30 дней за одну поездку (до 90 дней в году) по соглашению между Китаем и Беларусью. Возьмите с собой действующий паспорт, обратный билет и подтверждение наличия средств. Визовые правила меняются — перед поездкой проверьте актуальные требования.", "zh": "根据中白协议，中国护照持有者每次入境白俄罗斯可免签停留最多30天（每年累计90天）。请携带有效护照、返程机票和资金证明。签证政策可能变化——出行前请确认最新要求。"},
    "faq_a1": {"en": "The Belarusian ruble (BYN). Cards are widely accepted in malls, restaurants and metro stations, but keep some cash for small shops, markets and museum tickets. Exchange cash at banks or official exchange offices — the rate is about 2.23 CNY per BYN (Nov 2026).", "ru": "Белорусский рубль (BYN). В торговых центрах, ресторанах и на станциях метро карты принимают почти везде, но держите при себе наличные для маленьких магазинов, рынков и билетов в музеи. Меняйте деньги в банках или официальных обменных пунктах — курс около 2,23 CNY за 1 BYN (ноябрь 2026 г.).", "zh": "白俄罗斯卢布（BYN）。商场、餐厅和地铁站普遍接受银行卡，但小商店、市场和博物馆门票最好备些现金。请在银行或官方兑换点换钱——汇率约为1白俄罗斯卢布兑2.23元人民币（2026年11月）。"},
    "faq_a10": {"en": "Yes, with a little planning. Formal halal certification is rare, so Turkish doner shops and Central Asian restaurants are the reliable choice — Halal Doner (Griboyedova 30), Ramiz (Galleria Minsk, 6th floor), Iskender (Komsomolskaya 34). Draniki (potato pancakes) are usually fine — ask whether they are fried in lard. Borscht is often made with meat broth — ask for a meat-free version. Kolduny are meat-filled, usually pork. Vegetarians: ask “U vas yest' vegetarianskie blyuda?” (Do you have vegetarian dishes?). The food pages mark every dish with a tick, a warning or a cross for your trip — pick your country in the navigation bar and the marks appear.", "ru": "Да, если немного подготовиться. Официальная халяльная сертификация здесь встречается редко, поэтому надёжный выбор — турецкие донерные и рестораны среднеазиатской кухни: Halal Doner (Griboyedova 30), Ramiz (Galleria Minsk, 6-й этаж), Iskender (Komsomolskaya 34). Драники (картофельные оладьи) обычно подходят — уточните, не жарят ли их на сале. Борщ часто варят на мясном бульоне — попросите версию без мяса. Колдуны — с мясной начинкой, обычно со свининой. Вегетарианцам: спросите «У вас есть вегетарианские блюда?» (Есть ли у вас вегетарианские блюда?). На страницах о еде каждое блюдо отмечено галочкой, предупреждением или крестиком для вашей поездки — выберите свою страну в панели навигации, и отметки появятся.", "zh": "可以，但需要提前做点功课。正式的清真认证很少见，所以土耳其烤肉店和中亚餐厅是最可靠的选择——Halal Doner（Griboyedova 30）、Ramiz（Galleria Minsk，6楼）、Iskender（Komsomolskaya 34）。土豆饼（draniki）通常没问题——但要问一下是不是用猪油煎的。罗宋汤（borscht）常用肉汤熬制——可以要求做无肉版本。土豆肉丸（kolduny）是肉馅的，通常是猪肉。素食者可以问：“U vas yest' vegetarianskie blyuda?”（你们有素食菜吗？）。美食页面会为你的行程给每道菜标注对勾、提醒或叉号——在导航栏选择你的国家，标注就会出现。"},
    "faq_a11": {"en": "Cards (Visa/Mastercard) are widely accepted in malls, restaurants and metro stations, but keep some BYN cash for small shops, markets and museum tickets. WeChat Pay and Alipay are almost never accepted. Tell your bank you are travelling so your card is not blocked, and exchange cash at banks or official exchange offices. The rate is about 2.23 CNY per BYN (Nov 2026).", "ru": "Карты (Visa/Mastercard) принимают почти везде: в торговых центрах, ресторанах и на станциях метро, но держите при себе наличные белорусские рубли для маленьких магазинов, рынков и билетов в музеи. WeChat Pay и Alipay почти нигде не принимают. Предупредите свой банк о поездке, чтобы карту не заблокировали, и меняйте деньги в банках или официальных обменных пунктах. Курс — около 2,23 CNY за 1 BYN (ноябрь 2026 г.).", "zh": "银行卡（Visa/Mastercard）在商场、餐厅和地铁站普遍可用，但小商店、市场和博物馆门票最好备些白俄罗斯卢布现金。微信支付和支付宝几乎都不能用。出国前请告知银行，以免银行卡被冻结；请在银行或官方兑换点换钱。汇率约为1白俄罗斯卢布兑2.23元人民币（2026年11月）。"},
    "faq_a2": {"en": "Yes — Minsk is one of the safest capitals in Europe, day and night. Normal common sense applies: watch your belongings in crowded places and avoid unlit streets late at night.", "ru": "Да — Минск — одна из самых безопасных столиц Европы, днём и ночью. Соблюдайте обычные меры предосторожности: следите за вещами в людных местах и поздно ночью не ходите по неосвещённым улицам.", "zh": "安全——明斯克是欧洲最安全的首都之一，白天夜晚都是如此。当然仍需保持常识性的警惕：在人多的地方看好随身物品，深夜避免走没有路灯的街道。"},
    "faq_a3": {"en": "Russian is the everyday language (Belarusian is the other official language). English is limited outside hotels and big museums, so a few Russian phrases go a long way — see the Survival Kit below.", "ru": "В повседневной жизни — на русском (белорусский — второй государственный язык). За пределами отелей и крупных музеев английский знают не везде, поэтому несколько русских фраз очень пригодятся — см. разговорник ниже.", "zh": "俄语是日常语言（白俄罗斯语是另一门官方语言）。酒店和大型博物馆之外，会说英语的人不多，所以学几句俄语很有帮助——见下面的“生存锦囊”。"},
    "faq_a4": {"en": "Bus 300Э runs regularly between Minsk National Airport (MSQ) and the Central Bus Station, about 40 minutes. Taxis and ride-hailing apps are also available at the terminal.", "ru": "Автобус 300Э регулярно ходит между Национальным аэропортом Минск (MSQ) и Центральным автовокзалом, дорога занимает около 40 минут. У терминала также можно взять такси или вызвать машину через приложение.", "zh": "300Э路公交车往返于明斯克国际机场（MSQ）和中央汽车站之间，车程约40分钟，班次频繁。在航站楼也可以打车或使用网约车。"},
    "faq_a5": {"en": "May to September is the best time for walking — long days, green parks and open-air cafés. Winters are long and cold, but the city is beautiful in snow, with Christmas markets in December and an ice rink by the Palace of Sports.", "ru": "С мая по сентябрь — лучшее время для прогулок: длинные дни, зелёные парки и открытые кафе. Зимы здесь долгие и холодные, но город красив в снегу: в декабре работают рождественские ярмарки, а у Дворца спорта заливают каток.", "zh": "5月到9月最适合步行游览——白天长、公园绿意盎然、露天咖啡馆都开着。冬天漫长寒冷，但雪中的城市很美，12月有圣诞集市，体育宫旁还有溜冰场。"},
    "faq_a6": {"en": "Better to buy bottled water. Most locals drink bottled or filtered water, and it is cheap and sold everywhere.", "ru": "Лучше покупать бутилированную воду. Большинство местных жителей пьют бутилированную или фильтрованную воду — она дешёвая и продаётся повсюду.", "zh": "最好买瓶装水。大多数当地人喝瓶装水或过滤水，价格便宜，到处都能买到。"},
    "faq_a7": {"en": "In malls, cafés and hotels, yes. For data on the go, buy a local SIM (A1, MTS or life:)) at the airport or any phone shop — cheap and quick to set up with your passport.", "ru": "В торговых центрах, кафе и отелях — да. А чтобы интернет был всегда под рукой, купите местную SIM-карту (A1, MTS или life:)) в аэропорту или в любом салоне связи — это дёшево, а для оформления нужен только паспорт.", "zh": "商场、咖啡馆和酒店都有。想随时上网，可以在机场或任意手机店凭护照购买本地SIM卡（A1、MTS或life:))，便宜又快捷。"},
    "faq_a8": {"en": "Yes. Use the “Where are you from?” picker in the navigation bar at the top of every page, and the guide will show tips for your trip: what you can eat and what to avoid, halal and vegetarian options, prayer places and useful phrases. Your choice is saved in your browser, so it stays on when you change pages. If you pick nothing, you see the standard version.", "ru": "Да. Воспользуйтесь выбором «Откуда вы?» в панели навигации вверху каждой страницы — и гид покажет советы именно для вашей поездки: что можно есть, а чего лучше избегать, халяльные и вегетарианские варианты, места для молитвы и полезные фразы. Ваш выбор сохраняется в браузере и действует при переходе между страницами. Если ничего не выбрать, вы увидите стандартную версию.", "zh": "适合。点击每页顶部导航栏中的“你来自哪里？”选择器，指南就会显示针对你的旅行提示：能吃什么、要避开什么、清真和素食选择、祈祷场所和实用短语。你的选择会保存在浏览器中，切换页面后依然有效。如果不选，看到的就是标准版本。"},
    "faq_a9": {"en": "It depends on your passport. Citizens of 38 European states can enter visa-free for up to 30 days (until 31 December 2027); Russians travel freely; Turks for 30 days; Chinese for 30 days per visit. Citizens of Canada, Japan, South Korea, Singapore, Indonesia, Malaysia, Saudi Arabia and the UAE can enter visa-free for up to 30 days when arriving by air — Indians and Egyptians only with a valid multiple-entry EU/Schengen visa that has already been used. US passport holders need an e-visa or a visa in advance. Visa rules change — check the latest requirements before you travel.", "ru": "Это зависит от вашего паспорта. Граждане 38 европейских государств могут въезжать без визы на срок до 30 дней (до 31 декабря 2027 года); россияне путешествуют свободно; граждане Турции — на 30 дней; граждане Китая — на 30 дней за одну поездку. Граждане Канады, Японии, Южной Кореи, Сингапура, Индонезии, Малайзии, Саудовской Аравии и ОАЭ могут въезжать без визы на срок до 30 дней при прилёте самолётом; граждане Индии и Египта — только при наличии действующей многократной визы ЕС/Шенгена, которая уже использовалась. Гражданам США нужна электронная виза или виза, оформленная заранее. Визовые правила меняются — перед поездкой проверьте актуальные требования.", "zh": "这取决于你的护照。38个欧洲国家的公民可免签入境停留最多30天（有效期至2027年12月31日）；俄罗斯公民可自由往来；土耳其公民可停留30天；中国公民每次入境可停留30天。加拿大、日本、韩国、新加坡、印度尼西亚、马来西亚、沙特阿拉伯和阿联酋的公民乘飞机入境时可免签停留最多30天；印度和埃及公民则须持有已使用过的有效多次往返欧盟/申根签证。美国护照持有者需要提前办理电子签证或签证。签证政策可能变化——出行前请确认最新要求。"},
    "faq_q0": {"en": "Do I need a visa to visit Belarus?", "ru": "Нужна ли виза для поездки в Беларусь?", "zh": "去白俄罗斯需要签证吗？"},
    "faq_q1": {"en": "What currency should I bring?", "ru": "Какую валюту брать с собой?", "zh": "应该带什么货币？"},
    "faq_q10": {"en": "I'm Muslim / vegetarian — can I eat well in Minsk?", "ru": "Я мусульманин / вегетарианец — смогу ли я хорошо питаться в Минске?", "zh": "我是穆斯林 / 素食者——在明斯克能吃好吗？"},
    "faq_q11": {"en": "How should I pay — do cards work, or do I need cash?", "ru": "Как платить — работают ли карты или нужны наличные?", "zh": "怎么付款——银行卡能用吗，还是需要现金？"},
    "faq_q2": {"en": "Is Minsk safe for visitors?", "ru": "Безопасно ли в Минске для туристов?", "zh": "明斯克对游客安全吗？"},
    "faq_q3": {"en": "What language do people speak?", "ru": "На каком языке говорят местные жители?", "zh": "当地人说什么语言？"},
    "faq_q4": {"en": "How do I get from the airport to the city?", "ru": "Как добраться из аэропорта в город?", "zh": "怎么从机场到市区？"},
    "faq_q5": {"en": "When is the best time to visit?", "ru": "Когда лучше всего ехать?", "zh": "什么时候去最好？"},
    "faq_q6": {"en": "Can I drink the tap water?", "ru": "Можно ли пить воду из-под крана?", "zh": "自来水能直接喝吗？"},
    "faq_q7": {"en": "Is there free Wi-Fi?", "ru": "Есть ли бесплатный Wi-Fi?", "zh": "有免费Wi-Fi吗？"},
    "faq_q8": {"en": "I'm visiting from China / a Muslim-majority country / India — does this guide work for me?", "ru": "Я приехал(а) из Китая / мусульманской страны / Индии — подойдёт ли мне этот гид?", "zh": "我来自中国 / 穆斯林国家 / 印度——这份指南适合我吗？"},
    "faq_q9": {"en": "I'm not from China or Europe — do I need a visa?", "ru": "Я не из Китая и не из Европы — нужна ли мне виза?", "zh": "我既不是中国人也不是欧洲人——需要签证吗？"},
    "fare_0_label": {"en": "Metro — single ride", "ru": "Метро — одна поездка", "zh": "地铁——单程"},
    "fare_1_label": {"en": "Bus / tram / trolleybus — single ride", "ru": "Автобус / трамвай / троллейбус — одна поездка", "zh": "公交车 / 有轨电车 / 无轨电车——单程"},
    "fav_count": {"en": "Saved sights: {n}", "ru": "Сохранённые места: {n}", "zh": "已收藏景点：{n}"},
    "fav_hint": {"en": "Tap the star to save sights you want to visit", "ru": "Нажмите на звезду, чтобы сохранить места, которые хотите посетить", "zh": "点一下星星，收藏想去的景点"},
    "fb_anon": {"en": "Anonymous", "ru": "Анонимно", "zh": "匿名"},
    "fb_empty": {"en": "No feedback yet — be the first to leave one!", "ru": "Отзывов пока нет — станьте первым!", "zh": "还没有反馈——成为第一个留言的人吧！"},
    "fb_h": {"en": "💬 Leave feedback", "ru": "💬 Оставьте отзыв", "zh": "💬 留下反馈"},
    "fb_lead": {"en": "Found a mistake, or have a tip of your own? Tell us — it helps the next visitor.", "ru": "Нашли ошибку или есть свой совет? Напишите нам — это поможет следующим гостям.", "zh": "发现错误，或有自己的小贴士？告诉我们吧——这能帮助下一位游客。"},
    "fb_msg_label": {"en": "Your message", "ru": "Ваше сообщение", "zh": "你的留言"},
    "fb_msg_ph": {"en": "Write your feedback here…", "ru": "Напишите отзыв здесь…", "zh": "在这里写下你的反馈…"},
    "fb_name_label": {"en": "Your name (optional)", "ru": "Ваше имя (необязательно)", "zh": "你的名字（可选）"},
    "fb_name_ph": {"en": "Anonymous", "ru": "Анонимно", "zh": "匿名"},
    "fb_note": {"en": "This is a static page with no server — your feedback is saved in this browser only and shown below.", "ru": "Это статическая страница без сервера — ваш отзыв сохраняется только в этом браузере и отображается ниже.", "zh": "这是一个没有服务器的静态页面——你的反馈只保存在当前浏览器中，并显示在下方。"},
    "fb_opt_1": {"en": "★☆☆☆☆ — Not helpful", "ru": "★☆☆☆☆ — Не помогло", "zh": "★☆☆☆☆ — 没有帮助"},
    "fb_opt_2": {"en": "★★☆☆☆ — Could be better", "ru": "★★☆☆☆ — Можно лучше", "zh": "★★☆☆☆ — 有待改进"},
    "fb_opt_3": {"en": "★★★☆☆ — OK", "ru": "★★★☆☆ — Нормально", "zh": "★★★☆☆ — 一般"},
    "fb_opt_4": {"en": "★★★★☆ — Good", "ru": "★★★★☆ — Хорошо", "zh": "★★★★☆ — 不错"},
    "fb_opt_5": {"en": "★★★★★ — Excellent", "ru": "★★★★★ — Отлично", "zh": "★★★★★ — 非常棒"},
    "fb_rating_label": {"en": "How was this guide?", "ru": "Как вам этот гид?", "zh": "这份指南怎么样？"},
    "fb_send": {"en": "Send feedback", "ru": "Отправить отзыв", "zh": "提交反馈"},
    "fit_0_americas": {"en": "✓ Potato pancakes with sour cream — the safest first order in Minsk.", "ru": "✓ Драники со сметаной — самый безопасный первый заказ в Минске.", "zh": "✓ 土豆饼配酸奶油——在明斯克最稳妥的第一道菜。"},
    "fit_0_asia": {"en": "✓ Fine for most visitors. Ask if it is fried with meat or lard.", "ru": "✓ Для большинства гостей подходит. Уточните, не жарят ли их с мясом или на сале.", "zh": "✓ 对大多数游客都没问题。问一下是不是用肉或猪油煎的。"},
    "fit_0_china": {"en": "✓ Fine for most visitors. Ask if it is fried with meat or lard.", "ru": "✓ Для большинства гостей подходит. Уточните, не жарят ли их с мясом или на сале.", "zh": "✓ 对大多数游客都没问题。问一下是不是用肉或猪油煎的。"},
    "fit_0_eastern-europe": {"en": "✓ The national dish — potato pancakes with sour cream. Nothing to watch out for.", "ru": "✓ Национальное блюдо — драники со сметаной. Ничего особенного учитывать не нужно.", "zh": "✓ 国民菜——土豆饼配酸奶油。没什么需要注意的。"},
    "fit_0_india": {"en": "✓ Vegetarian-friendly — potato pancakes. Ask them to confirm no meat or lard.", "ru": "✓ Подходит вегетарианцам — картофельные оладьи. Уточните, что в них нет мяса и сала.", "zh": "✓ 适合素食者——土豆饼。确认一下里面没有肉或猪油。"},
    "fit_0_middle-east": {"en": "✓ Usually fine — potato-based. Ask: some cafés fry in lard or serve it with meat.", "ru": "✓ Обычно подходит — блюдо из картофеля. Уточните: в некоторых кафе их жарят на сале или подают с мясом.", "zh": "✓ 通常没问题——以土豆为主。注意：有些咖啡馆用猪油煎，或配肉一起上。"},
    "fit_0_muslim": {"en": "✓ Usually fine — potato-based. Ask: some cafés fry in lard or serve it with meat.", "ru": "✓ Обычно подходит — блюдо из картофеля. Уточните: в некоторых кафе их жарят на сале или подают с мясом.", "zh": "✓ 通常没问题——以土豆为主。注意：有些咖啡馆用猪油煎，或配肉一起上。"},
    "fit_0_western-europe": {"en": "✓ Potato pancakes with sour cream — vegetarian-friendly. Ask them to confirm no meat or lard if it matters to you.", "ru": "✓ Драники со сметаной — подходят вегетарианцам. Если для вас это важно, уточните, что в них нет мяса и сала.", "zh": "✓ 土豆饼配酸奶油，适合素食者。如果你在意，可以确认一下里面没有肉或猪油。"},
    "fit_1_americas": {"en": "✓ Beetroot soup with sour cream — the warmest thing on a cold day.", "ru": "✓ Суп из свёклы со сметаной — самое согревающее блюдо в холодный день.", "zh": "✓ 甜菜根汤配酸奶油——寒冷日子里最暖胃的食物。"},
    "fit_1_asia": {"en": "✓ Usually fine. Ask for no meat if you prefer.", "ru": "✓ Обычно подходит. Если хотите, попросите без мяса.", "zh": "✓ 通常没问题。如果想吃素，可以要求不放肉。"},
    "fit_1_china": {"en": "✓ Usually fine. Ask for no meat if you prefer.", "ru": "✓ Обычно подходит. Если хотите, попросите без мяса.", "zh": "✓ 通常没问题。如果想吃素，可以要求不放肉。"},
    "fit_1_eastern-europe": {"en": "✓ Beetroot soup with sour cream and dark bread — the classic.", "ru": "✓ Суп из свёклы со сметаной и тёмным хлебом — классика.", "zh": "✓ 甜菜根汤配酸奶油和黑面包——经典之选。"},
    "fit_1_india": {"en": "⚠ Often cooked with meat broth — ask for a vegetarian version.", "ru": "⚠ Часто варится на мясном бульоне — попросите вегетарианскую версию.", "zh": "⚠ 常常用肉汤熬制——可以要一份素食版。"},
    "fit_1_middle-east": {"en": "⚠ Often cooked with meat broth — ask for a meat-free version.", "ru": "⚠ Часто варится на мясном бульоне — попросите версию без мяса.", "zh": "⚠ 常常用肉汤熬制——可以要一份不放肉的。"},
    "fit_1_muslim": {"en": "⚠ Often cooked with meat broth — ask for a meat-free version.", "ru": "⚠ Часто варится на мясном бульоне — попросите версию без мяса.", "zh": "⚠ 常常用肉汤熬制——可以要一份不放肉的。"},
    "fit_1_western-europe": {"en": "✓ Beetroot soup — ask if it is made with meat broth.", "ru": "✓ Суп из свёклы — уточните, не на мясном ли бульоне он сварен.", "zh": "✓ 甜菜根汤——问一下是不是用肉汤做的。"},
    "fit_2_americas": {"en": "✓ Lightly sweet and fizzy, made from dark bread — try a cup on a warm day.", "ru": "✓ Слегка сладкий, чуть газированный, из тёмного хлеба — попробуйте стаканчик в тёплый день.", "zh": "✓ 微甜带气，用黑面包制成——暖和的日子来一杯试试。"},
    "fit_2_asia": {"en": "✓ A local favourite — lightly sweet, slightly fizzy.", "ru": "✓ Местный фаворит — слегка сладкий, чуть газированный.", "zh": "✓ 当地人最爱——微甜，带一点气泡。"},
    "fit_2_china": {"en": "✓ A local favourite — lightly sweet, slightly fizzy.", "ru": "✓ Местный фаворит — слегка сладкий, чуть газированный.", "zh": "✓ 当地人最爱——微甜，带一点气泡。"},
    "fit_2_eastern-europe": {"en": "✓ The local summer drink — lightly sweet, slightly fizzy.", "ru": "✓ Местный летний напиток — слегка сладкий, чуть газированный.", "zh": "✓ 当地夏日饮品——微甜，带一点气泡。"},
    "fit_2_india": {"en": "✓ No meat. Lightly sweet and fizzy, made from dark bread.", "ru": "✓ Без мяса. Слегка сладкий, чуть газированный, из тёмного хлеба.", "zh": "✓ 不含肉。微甜带气，用黑面包制成。"},
    "fit_2_middle-east": {"en": "⚠ Fermented drink — contains a little alcohol. Many visitors skip it.", "ru": "⚠ Ферментированный напиток — содержит немного алкоголя. Многие гости его пропускают.", "zh": "⚠ 发酵饮料——含少量酒精。许多游客会跳过它。"},
    "fit_2_muslim": {"en": "⚠ Fermented drink — contains a little alcohol. Many visitors skip it.", "ru": "⚠ Ферментированный напиток — содержит немного алкоголя. Многие гости его пропускают.", "zh": "⚠ 发酵饮料——含少量酒精。许多游客会跳过它。"},
    "fit_2_western-europe": {"en": "✓ A local favourite — lightly sweet, slightly fizzy, made from dark bread.", "ru": "✓ Местный фаворит — слегка сладкий, чуть газированный, из тёмного хлеба.", "zh": "✓ 当地人最爱——微甜带气，用黑面包制成。"},
    "fit_3_americas": {"en": "✓ Meat-filled dumplings — usually pork. Order them when you are properly hungry.", "ru": "✓ Пельмени с мясной начинкой — обычно со свининой. Заказывайте, когда как следует проголодаетесь.", "zh": "✓ 肉馅饺子——通常是猪肉馅。饿的时候再点。"},
    "fit_3_asia": {"en": "⚠ Meat-filled, usually pork — ask before you order.", "ru": "⚠ С мясной начинкой, обычно свинина — уточните перед заказом.", "zh": "⚠ 肉馅，通常是猪肉——点之前先问清楚。"},
    "fit_3_china": {"en": "⚠ Meat-filled, usually pork — ask before you order.", "ru": "⚠ С мясной начинкой, обычно свинина — уточните перед заказом.", "zh": "⚠ 肉馅，通常是猪肉——点之前先问清楚。"},
    "fit_3_eastern-europe": {"en": "✓ Meat dumplings with butter and sour cream — the hearty classic.", "ru": "✓ Пельмени с мясом, с маслом и сметаной — сытная классика.", "zh": "✓ 肉饺子配黄油和酸奶油——丰盛的经典菜。"},
    "fit_3_india": {"en": "✗ Meat-filled — skip. Ask if they have potato or mushroom dumplings.", "ru": "✗ С мясной начинкой — не берите. Спросите, есть ли пельмени с картофелем или грибами.", "zh": "✗ 肉馅——别点。可以问问有没有土豆馅或蘑菇馅的饺子。"},
    "fit_3_middle-east": {"en": "✗ Meat-filled, usually pork — skip unless a halal version is offered.", "ru": "✗ С мясной начинкой, обычно свинина — не берите, если только не предлагают халяльную версию.", "zh": "✗ 肉馅，通常是猪肉——除非有清真版本，否则别点。"},
    "fit_3_muslim": {"en": "✗ Meat-filled, usually pork — skip unless a halal version is offered.", "ru": "✗ С мясной начинкой, обычно свинина — не берите, если только не предлагают халяльную версию.", "zh": "✗ 肉馅，通常是猪肉——除非有清真版本，否则别点。"},
    "fit_3_western-europe": {"en": "✓ Meat-filled dumplings — usually pork. Ask if you avoid pork.", "ru": "✓ Пельмени с мясной начинкой — обычно со свининой. Уточните, если вы не едите свинину.", "zh": "✓ 肉馅饺子——通常是猪肉馅。如果你不吃猪肉，点之前问一下。"},
    "food_0_desc": {"en": "The national dish: grated potato fried until golden and crisp outside, soft inside. Always with a spoonful of sour cream.", "ru": "Национальное блюдо: тёртый картофель, обжаренный до золотистой хрустящей корочки снаружи и мягкий внутри. Всегда с ложкой сметаны.", "zh": "国民菜：磨碎的土豆煎至外皮金黄酥脆、内里柔软。一定要配一勺酸奶油。"},
    "food_0_name": {"en": "Draniki (Potato Pancakes)", "ru": "Draniki (Драники)", "zh": "Draniki（土豆饼）"},
    "food_1_desc": {"en": "A deep-red beetroot soup served with sour cream and dark bread — the warmest thing you can eat on a cold day.", "ru": "Густой тёмно-красный суп из свёклы со сметаной и тёмным хлебом — самое согревающее блюдо в холодный день.", "zh": "深红色的甜菜根汤，配酸奶油和黑面包——寒冷日子里最暖胃的食物。"},
    "food_1_name": {"en": "Borscht", "ru": "Borscht (Борщ)", "zh": "Borscht（红菜汤）"},
    "food_2_desc": {"en": "A lightly sweet, slightly fizzy drink fermented from dark bread. Sold on street corners in summer for a couple of rubles a cup.", "ru": "Слегка сладкий, чуть газированный напиток из тёмного хлеба. Летом его продают на углах улиц — пара рублей за стакан.", "zh": "用黑面包发酵而成的微甜带气饮料。夏天街角就有卖，一杯只要几卢布。"},
    "food_2_name": {"en": "Kvass", "ru": "Kvass (Квас)", "zh": "Kvass（格瓦斯）"},
    "food_3_desc": {"en": "Hearty meat-filled dumplings served with butter and sour cream. Made for the end of a long day of walking.", "ru": "Сытные пельмени с мясной начинкой, которые подают с маслом и сметаной. То, что нужно после долгого дня прогулок.", "zh": "馅料扎实的肉饺子，配黄油和酸奶油。走了一整天后来一份正合适。"},
    "food_3_name": {"en": "Kolduny (Belarusian Dumplings)", "ru": "Kolduny (Колдуны)", "zh": "Kolduny（白俄罗斯饺子）"},
    "food_price": {"en": "≈ {n} BYN", "ru": "≈ {n} BYN", "zh": "约 {n} BYN"},
    "footer_text": {"en": "Minsk City Guide — a short Minsk guide generated by the Python script generate.py. Edit the data in the script and run it again to update the page.", "ru": "Minsk City Guide — краткий путеводитель по Минску, созданный Python-скриптом generate.py. Чтобы обновить страницу, отредактируйте данные в скрипте и запустите его ещё раз.", "zh": "明斯克城市指南——由 Python 脚本 generate.py 生成的明斯克简明指南。如需更新页面，请编辑脚本中的数据并重新运行。"},
    "footer_visits": {"en": "Visits from this browser:", "ru": "Посещений с этого браузера:", "zh": "本浏览器访问次数："},
    "hero_intro": {"en": "Minsk is the capital and largest city of Belarus, home to nearly two million people on the banks of the Svislach River. Wide Stalinist avenues, Soviet-era metro stations, post-war memorial squares and old churches tucked into the lanes of the Upper Town give the city its unusual character — and make it a natural first stop for Belarus travel. For most Minsk travel plans, two or three days is enough to see the best of it.", "ru": "Минск — столица и крупнейший город Беларуси, где на берегах реки Свислочь живут почти два миллиона человек. Широкие сталинские проспекты, станции метро советской эпохи, послевоенные мемориальные площади и старинные церкви в переулках Верхнего города придают городу особый характер — и делают его естественной первой остановкой в путешествии по Беларуси. Чтобы увидеть лучшее в Минске, в большинстве случаев достаточно двух-трёх дней.", "zh": "明斯克是白俄罗斯的首都和最大城市，近两百万人生活在斯维斯洛奇河畔。宽阔的斯大林式大道、苏联时代的地铁站、战后纪念广场，以及上城区小巷中掩映的古老教堂，赋予这座城市独特的气质，也使它成为白俄罗斯之旅的天然第一站。对大多数明斯克旅行计划来说，两三天的时间就足以领略这座城市的精华。"},
    "hero_tagline": {"en": "The capital of Belarus · A green city on the Svislach River", "ru": "Столица Беларуси · Зелёный город на реке Свислочь", "zh": "白俄罗斯首都 · 斯维斯洛奇河畔的绿色之城"},
    "itin_0_day": {"en": "Day 1 · The main axis", "ru": "День 1 · Главная ось города", "zh": "第1天 · 城市主轴线"},
    "itin_0_plan": {"en": "Independence Square → the Red Church → a walk down Independence Avenue → Victory Square → sunset in Gorky Park", "ru": "Площадь Независимости → Красный костёл → прогулка по проспекту Независимости → площадь Победы → закат в парке Горького", "zh": "独立广场 → 红教堂 → 沿独立大街漫步 → 胜利广场 → 在高尔基公园看日落"},
    "itin_1_day": {"en": "Day 2 · History & the old town", "ru": "День 2 · История и старый город", "zh": "第2天 · 历史与老城"},
    "itin_1_plan": {"en": "Museum of the Great Patriotic War → Island of Tears → Trinity Suburb → the Upper Town → dinner on Freedom Square", "ru": "Музей истории Великой Отечественной войны → Остров слёз → Троицкое предместье → Верхний город → ужин на площади Свободы", "zh": "伟大卫国战争博物馆 → 泪岛 → 三一郊区 → 上城区 → 在自由广场吃晚餐"},
    "itin_2_day": {"en": "Day 3 · Views & souvenirs", "ru": "День 3 · Виды и сувениры", "zh": "第3天 · 观景与纪念品"},
    "itin_2_plan": {"en": "National Library observation deck → a stroll around the Opera Theatre → the central market for souvenirs → draniki at a local restaurant", "ru": "Смотровая площадка Национальной библиотеки → прогулка вокруг Оперного театра → центральный рынок за сувенирами → драники в местном ресторане", "zh": "国家图书馆观景台 → 在歌剧院周围散步 → 去中央市场买纪念品 → 在当地餐厅吃土豆饼"},
    "kit_conv_h": {"en": "💱 BYN ↔ CNY converter", "ru": "💱 Конвертер BYN ↔ CNY", "zh": "💱 白卢布 ↔ 人民币换算"},
    "kit_conv_note": {"en": "Rate ≈ 2.23 CNY per BYN (25 Nov 2026) — indicative only; bank and card rates differ.", "ru": "Курс ≈ 2,23 CNY за BYN (25 ноября 2026 г.) — только ориентировочно; курсы банков и карт отличаются.", "zh": "汇率约为 1 白卢布 ≈ 2.23 元人民币（2026年11月25日）——仅供参考；银行和银行卡汇率可能不同。"},
    "kit_emg_h": {"en": "🆘 Emergency numbers", "ru": "🆘 Номера экстренных служб", "zh": "🆘 紧急电话"},
    "kit_emg_note": {"en": "102 / 103 / 101 work from any phone in Belarus, no SIM balance needed.", "ru": "102 / 103 / 101 работают с любого телефона в Беларуси, баланс SIM-карты не нужен.", "zh": "在白俄罗斯，102 / 103 / 101 可从任何电话拨打，无需 SIM 卡余额。"},
    "kit_fares_h": {"en": "🚇 Transport fares", "ru": "🚇 Тарифы на транспорт", "zh": "🚇 交通票价"},
    "kit_fares_note": {"en": "Fares rose on 25 Nov 2026 — check locally, they change often. Buy metro tokens at station counters or tap a bank card at the turnstile.", "ru": "Тарифы выросли 25 ноября 2026 г. — уточняйте на месте, они часто меняются. Жетоны метро продаются в кассах на станциях, а можно просто приложить банковскую карту к турникету.", "zh": "票价已于2026年11月25日上调——请以当地实际价格为准，票价经常变动。地铁代币可在车站售票处购买，也可在闸机处直接刷银行卡。"},
    "kit_know_h": {"en": "🇨🇳 Good to know for Chinese visitors", "ru": "🇨🇳 Полезно знать китайским гостям", "zh": "🇨🇳 中国游客须知"},
    "kit_know_p": {"en": "WeChat Pay and Alipay are almost never accepted in Minsk — bring a Visa/Mastercard or cash in BYN. Russian is the everyday language; younger people speak some English. Plugs are type C / F, 220V. The Chinese Embassy's consular office is open Mon / Wed / Fri 09:00–11:30 at 67A Pobediteley Avenue.", "ru": "WeChat Pay и Alipay в Минске почти нигде не принимают — берите карту Visa/Mastercard или наличные в BYN. Повседневный язык — русский; молодые люди немного говорят по-английски. Розетки типа C / F, 220 В. Консульский отдел Посольства Китая работает по понедельникам, средам и пятницам с 09:00 до 11:30 по адресу: проспект Победителей, 67А.", "zh": "在明斯克，微信支付和支付宝几乎都不能用——请携带 Visa/Mastercard 银行卡或白卢布现金。日常语言是俄语；年轻人会说一些英语。插座为 C / F 型，220V。中国大使馆领事部办公时间为周一、周三、周五 09:00–11:30，地址：胜利者大街 67A号。"},
    "kit_phrases_h": {"en": "🗣️ Russian phrases — tap Copy", "ru": "🗣️ Русские фразы — нажмите «Копировать»", "zh": "🗣️ 俄语常用语 — 点击复制"},
    "kit_phrases_note": {"en": "Read the middle column out loud — it is how the Russian sounds in Latin letters.", "ru": "Читайте вслух средний столбец — так русская фраза звучит латинскими буквами.", "zh": "大声读出中间一栏——那是俄语发音的拉丁字母注音。"},
    "nav_default_option": {"en": "Europe / elsewhere (default)", "ru": "Европа / другие страны (по умолчанию)", "zh": "欧洲 / 其他地区（默认）"},
    "nav_page_blog": {"en": "Blog", "ru": "Блог", "zh": "博客"},
    "nav_page_checklist": {"en": "Checklist", "ru": "Чек-лист", "zh": "出行清单"},
    "nav_page_faq": {"en": "FAQ & Feedback", "ru": "Вопросы и отзывы", "zh": "常见问题与反馈"},
    "nav_page_foods-guide": {"en": "Food guide", "ru": "Гастрономический гид", "zh": "美食指南"},
    "nav_page_sights-guide": {"en": "Sights guide", "ru": "Путеводитель по достопримечательностям", "zh": "景点指南"},
    "nav_sec_chinese-food": {"en": "Chinese food", "ru": "Китайская кухня", "zh": "中餐"},
    "nav_sec_facts": {"en": "At a glance", "ru": "Минск вкратце", "zh": "明斯克概览"},
    "nav_sec_foods": {"en": "What to eat", "ru": "Что попробовать", "zh": "美食推荐"},
    "nav_sec_kit": {"en": "For Chinese visitors", "ru": "Китайским туристам", "zh": "中国游客专区"},
    "nav_sec_plan": {"en": "3-day plan", "ru": "План на 3 дня", "zh": "三日行程"},
    "nav_sec_planner": {"en": "My planner", "ru": "Мой план", "zh": "我的行程规划"},
    "nav_sec_sights": {"en": "Best places", "ru": "Лучшие места", "zh": "必游景点"},
    "nav_sec_tips": {"en": "Good to know", "ru": "Полезно знать", "zh": "实用须知"},
    "nav_where": {"en": "🌍 Where are you from?", "ru": "🌍 Откуда вы?", "zh": "🌍 您来自哪里？"},
    "pblog_americas_0": {"en": "The flight is long and the time difference is real (UTC+3), so take day one slowly: walk Independence Avenue, eat draniki, and let the city come to you. By day two the jet lag fades — and Minsk starts to feel small, green and easy.", "ru": "Перелёт долгий, а разница во времени реальна (UTC+3), поэтому первый день проведите спокойно: прогуляйтесь по проспекту Независимости, попробуйте драники и дайте городу самому подойти к вам. Ко второму дню джетлаг отступит — и Минск покажется маленьким, зелёным и лёгким.", "zh": "航程很长，时差也是实实在在的（UTC+3），所以第一天请放慢脚步：沿独立大街散步，吃一份土豆饼，让这座城市慢慢走近您。到第二天时差就消退了——明斯克会显得小巧、绿意盎然、轻松自在。"},
    "pblog_americas_title": {"en": "🌎 Visiting from the Americas?", "ru": "🌎 Приехали из Америки?", "zh": "🌎 从美洲来？"},
    "pblog_asia_0": {"en": "Minsk is a different kind of trip: no crowds, no haggling, just wide avenues, potato pancakes and a library that lights up at night. Bring cash in BYN — WeChat Pay and Alipay don't work here — and ask for hot water in any restaurant.", "ru": "Минск — это поездка другого рода: без толп, без торга — только широкие проспекты, картофельные оладьи и библиотека, которая светится ночью. Возьмите наличные в BYN — WeChat Pay и Alipay здесь не работают — и просите горячую воду в любом ресторане.", "zh": "明斯克是另一种旅行：没有拥挤的人群，不用讨价还价，只有宽阔的大街、土豆饼和夜晚亮起的图书馆。请带白俄罗斯卢布现金——微信支付和支付宝在这里用不了——在任何餐厅都可以要热水。"},
    "pblog_asia_title": {"en": "🌏 Visiting from Asia?", "ru": "🌏 Приехали из Азии?", "zh": "🌏 从亚洲来？"},
    "pblog_china_0": {"en": "Minsk is visa-free for 30 days, the metro costs about 3 CNY a ride, and HoGo (Oktyabrskaya 6) sells the sauces and hot pot bases you will miss. The Survival Kit on the home page has the Russian phrases — start with <b>Спасибо</b> (Spasibo).", "ru": "В Минск — без визы на 30 дней, метро стоит около 3 CNY за поездку, а в HoGo (Октябрьская, 6) продаются соусы и основы для хот-пота, по которым вы будете скучать. «Набор выживания» на главной странице содержит русские фразы — начните с <b>Спасибо</b> (Spasibo).", "zh": "明斯克免签30天，地铁单程约3元人民币，HoGo（十月街6号）有售您会想念的酱料和火锅底料。首页的“生存锦囊”里有俄语短语——先从<b>Спасибо</b> (Spasibo)（谢谢）开始学吧。"},
    "pblog_china_title": {"en": "🇨🇳 Visiting from China?", "ru": "🇨🇳 Приехали из Китая?", "zh": "🇨🇳 从中国来？"},
    "pblog_eastern-europe_0": {"en": "You will feel at home fast: the language, the food and the history are shared — but Minsk still surprises: the avenues are wider, the metro is spotless, and the National Library changes colour after dark. Give the city two days and it stops feeling like a neighbour and starts feeling like a place of its own.", "ru": "Вы быстро почувствуете себя как дома: язык, еда и история у нас общие — но Минск всё равно удивляет: проспекты шире, метро безупречно чистое, а Национальная библиотека после наступления темноты меняет цвет. Дайте городу два дня — и он перестанет казаться соседом, а станет местом со своим характером.", "zh": "您很快就会有宾至如归的感觉：语言、美食和历史都是共通的——但明斯克仍会给您惊喜：大街更宽阔，地铁一尘不染，国家图书馆入夜后还会变换颜色。给这座城市两天时间，它就不再只是个“邻居”，而会成为一个独具特色的地方。"},
    "pblog_eastern-europe_title": {"en": "🇧🇾 Visiting from Eastern Europe?", "ru": "🇧🇾 Приехали из Восточной Европы?", "zh": "🇧🇾 从东欧来？"},
    "pblog_india_0": {"en": "Draniki are your friend — potato pancakes, vegetarian-friendly, about 12 BYN a plate. Taj (Romanovskaya Sloboda 26) has the tandoor and the vegetarian options when you want a taste of home.", "ru": "Драники — ваши друзья: картофельные оладьи, подходят вегетарианцам, около 12 BYN за порцию. В Taj (Романовская Слобода, 26) есть тандыр и вегетарианские блюда, когда захочется вкуса дома.", "zh": "土豆饼是您的好朋友——素食友好，每份约12白俄罗斯卢布。想吃家乡味时，Taj餐厅（罗曼诺夫斯卡亚·斯洛博达街26号）有烤炉菜和素食选择。"},
    "pblog_india_title": {"en": "🇮🇳 Visiting from India?", "ru": "🇮🇳 Приехали из Индии?", "zh": "🇮🇳 从印度来？"},
    "pblog_middle-east_0": {"en": "Minsk is closer than you think — a short flight from Istanbul or Dubai — and the halal doner shops and the Cathedral Mosque make it easy to settle in. Summer evenings are long here: the light lasts well past dinner.", "ru": "Минск ближе, чем вы думаете: короткий перелёт из Стамбула или Дубая — а халяльные донерные и Соборная мечеть помогут быстро освоиться. Летние вечера здесь длинные: свет держится ещё долго после ужина.", "zh": "明斯克比您想象的更近——从伊斯坦布尔或迪拜飞来只需短途航程，清真烤肉店和大清真寺让您很快安顿下来。这里的夏夜很长：晚饭后天还亮着很久。"},
    "pblog_middle-east_title": {"en": "🌍 Visiting from the Middle East?", "ru": "🌍 Приехали с Ближнего Востока?", "zh": "🌍 从中东来？"},
    "pblog_muslim_0": {"en": "Halal food takes a little planning in Minsk, but the Turkish doner shops and Central Asian restaurants have you covered — and the Cathedral Mosque on Griboyedov St is the place to start your first day.", "ru": "С халяльной едой в Минске нужно немного планирования, но турецкие донерные и среднеазиатские рестораны вас выручат — а Соборная мечеть на ул. Грибоедова — место, с которого стоит начать первый день.", "zh": "在明斯克吃清真餐需要稍作规划，但土耳其烤肉店和中亚餐厅都能满足您——格里博耶多夫街上的大清真寺是开启第一天的好去处。"},
    "pblog_muslim_title": {"en": "☪️ Visiting from a Muslim-majority country?", "ru": "☪️ Приехали из страны с мусульманским большинством?", "zh": "☪️ 从穆斯林国家来？"},
    "pblog_western-europe_0": {"en": "Minsk is the Europe you don't know yet: Stalinist avenues, a glass diamond of a library, and memorials that are still part of daily life. Come before the 38-country visa-free scheme ends — and remember to register if you stay more than 10 days.", "ru": "Минск — это Европа, которую вы ещё не знаете: сталинские проспекты, стеклянный бриллиант библиотеки и мемориалы, которые до сих пор часть повседневной жизни. Приезжайте, пока действует безвизовый режим для 38 стран, — и не забудьте зарегистрироваться, если остаётесь дольше 10 дней.", "zh": "明斯克是您还不了解的欧洲：斯大林式大街、玻璃钻石般的图书馆，以及至今仍是日常生活一部分的纪念地。趁38国免签政策还在，赶紧来吧——停留超过10天记得办理登记。"},
    "pblog_western-europe_title": {"en": "🇪🇺 Visiting from Western Europe?", "ru": "🇪🇺 Приехали из Западной Европы?", "zh": "🇪🇺 从西欧来？"},
    "pchk_americas_0": {"en": "US passport: apply for an e-visa or a visa before you travel. Canadians, Brazilians and Mexicans: check the visa-free rules for your passport.", "ru": "Паспорт США: оформите электронную визу или визу до поездки. Граждане Канады, Бразилии и Мексики: проверьте безвизовые правила для вашего паспорта.", "zh": "美国护照：出行前请申请电子签或签证。加拿大、巴西和墨西哥公民：请确认您护照的免签规定。"},
    "pchk_americas_1": {"en": "Passport valid for at least 6 months after your trip, plus travel insurance.", "ru": "Паспорт, действительный ещё не менее 6 месяцев после поездки, плюс туристическая страховка.", "zh": "护照（行程结束后至少6个月内有效），另加旅行保险。"},
    "pchk_americas_2": {"en": "Tell your bank you are travelling, so your card is not blocked — and bring some BYN cash.", "ru": "Предупредите банк, что вы в поездке, чтобы карту не заблокировали, — и возьмите немного наличных в BYN.", "zh": "请告知银行您要出国旅行，以免银行卡被冻结——并带一些白俄罗斯卢布现金。"},
    "pchk_americas_3": {"en": "Pack for jet lag: Minsk is UTC+3, 7–8 hours ahead of the US East Coast.", "ru": "Собирайтесь с учётом джетлага: в Минске UTC+3, на 7–8 часов впереди восточного побережья США.", "zh": "打包行李时请考虑时差：明斯克是UTC+3，比美国东海岸快7–8小时。"},
    "pchk_americas_title": {"en": "🧳 Before you go — for visitors from the Americas", "ru": "🧳 Перед поездкой — для гостей из Америки", "zh": "🧳 出行前准备——美洲游客"},
    "pchk_asia_0": {"en": "Passport — Chinese passport holders are visa-free for 30 days per visit; Japanese, Korean, Singaporean, Indonesian and Malaysian for 30 days by air; Indians need a valid multiple-entry Schengen visa for the airport scheme, otherwise a visa or e-visa.", "ru": "Паспорт: граждане Китая — без визы до 30 дней за визит; граждане Японии, Кореи, Сингапура, Индонезии и Малайзии — 30 дней по воздуху; индийцам для аэропортовой схемы нужна действующая многократная шенгенская виза, иначе — виза или электронная виза.", "zh": "护照——中国护照持有人每次入境免签30天；日本、韩国、新加坡、印尼和马来西亚公民乘飞机入境免签30天；印度公民使用机场免签政策需持有有效的多次往返申根签证，否则需提前办理签证或电子签。"},
    "pchk_asia_1": {"en": "Some BYN cash — WeChat Pay and Alipay are almost never accepted in Minsk.", "ru": "Немного наличных в BYN — WeChat Pay и Alipay в Минске почти нигде не принимают.", "zh": "准备一些白俄罗斯卢布现金——微信支付和支付宝在明斯克几乎无法使用。"},
    "pchk_asia_2": {"en": "Chilli or your favourite sauce if you like heat — Belarusian food is very mild.", "ru": "Острый перец или любимый соус, если любите острое, — белорусская еда очень пресная.", "zh": "如果喜欢吃辣，请带上辣椒或您喜欢的酱料——白俄罗斯菜口味非常清淡。"},
    "pchk_asia_3": {"en": "A plug adapter — Belarus uses type C / F, 220V.", "ru": "Переходник для розетки — в Беларуси розетки типа C / F, 220 В.", "zh": "转换插头——白俄罗斯使用C/F型插座，220伏。"},
    "pchk_asia_title": {"en": "🧳 Before you go — for visitors from Asia", "ru": "🧳 Перед поездкой — для гостей из Азии", "zh": "🧳 出行前准备——亚洲游客"},
    "pchk_china_0": {"en": "Passport (visa-free 30 days per visit, 90 days a year) and a return ticket.", "ru": "Паспорт (без визы 30 дней за визит, 90 дней в году) и обратный билет.", "zh": "护照（每次入境免签30天，每年累计90天）和返程机票。"},
    "pchk_china_1": {"en": "A Visa/Mastercard or BYN cash — WeChat Pay and Alipay are almost never accepted.", "ru": "Карта Visa/Mastercard или наличные в BYN — WeChat Pay и Alipay почти нигде не принимают.", "zh": "Visa/Mastercard银行卡或白俄罗斯卢布现金——微信支付和支付宝几乎无法使用。"},
    "pchk_china_2": {"en": "Your favourite chilli or sauce — Belarusian food is very mild, and Chinese greens are hard to find (HoGo at Oktyabrskaya 6 is the big Chinese grocery).", "ru": "Любимый острый перец или соус — белорусская еда очень пресная, а китайскую зелень найти трудно (HoGo на Октябрьской, 6 — большой китайский продуктовый магазин).", "zh": "带上您喜欢的辣椒或酱料——白俄罗斯菜口味非常清淡，中国青菜也很难买到（HoGo，十月街6号，是大型中国食品店）。"},
    "pchk_china_3": {"en": "A plug adapter — Belarus uses type C / F, 220V.", "ru": "Переходник для розетки — в Беларуси розетки типа C / F, 220 В.", "zh": "转换插头——白俄罗斯使用C/F型插座，220伏。"},
    "pchk_china_title": {"en": "🧳 Before you go — for visitors from China", "ru": "🧳 Перед поездкой — для гостей из Китая", "zh": "🧳 出行前准备——中国游客"},
    "pchk_eastern-europe_0": {"en": "Passport — Russians can travel on an internal passport; everyone else bring a valid international passport.", "ru": "Паспорт: россияне могут путешествовать по внутреннему паспорту; всем остальным нужен действующий заграничный паспорт.", "zh": "护照——俄罗斯公民可持国内护照出行；其他人请携带有效的国际护照。"},
    "pchk_eastern-europe_1": {"en": "Check the border crossing you plan to use before you go — crossings with Poland, Lithuania and Latvia open and close.", "ru": "Перед поездкой проверьте пункт пропуска, через который планируете ехать: переходы с Польшей, Литвой и Латвией открываются и закрываются.", "zh": "出发前请确认您计划使用的边境口岸——与波兰、立陶宛和拉脱维亚的口岸时开时关。"},
    "pchk_eastern-europe_2": {"en": "Medical insurance with at least €10,000 cover — border guards can ask for it.", "ru": "Медицинская страховка с покрытием не менее €10 000 — пограничники могут её попросить.", "zh": "医疗保险，保额至少1万欧元——边检人员可能会查验。"},
    "pchk_eastern-europe_3": {"en": "Warm clothes in winter — Minsk winters are well below zero, colder than Warsaw or Vilnius.", "ru": "Тёплая одежда зимой — минские зимы значительно ниже нуля, холоднее, чем в Варшаве или Вильнюсе.", "zh": "冬天请带保暖衣物——明斯克冬季气温远低于零度，比华沙或维尔纽斯更冷。"},
    "pchk_eastern-europe_title": {"en": "🧳 Before you go — for visitors from Eastern Europe", "ru": "🧳 Перед поездкой — для гостей из Восточной Европы", "zh": "🧳 出行前准备——东欧游客"},
    "pchk_india_0": {"en": "Passport and — if you are using the airport visa-free scheme — a valid multiple-entry EU/Schengen visa that has already been used, plus your onward ticket. Otherwise apply for a visa or an e-visa first.", "ru": "Паспорт и — если пользуетесь аэропортовой безвизовой схемой — действующая многократная виза ЕС/Шенгена, которая уже использовалась, плюс билет дальше по маршруту. Иначе сначала оформите визу или электронную визу.", "zh": "护照；如果使用机场免签政策，还需持有已使用过的有效多次往返欧盟/申根签证，以及后续行程机票。否则请提前办理签证或电子签。"},
    "pchk_india_1": {"en": "Chilli or your favourite spice — Belarusian food is very mild.", "ru": "Острый перец или любимая приправа — белорусская еда очень пресная.", "zh": "带上辣椒或您喜欢的香料——白俄罗斯菜口味非常清淡。"},
    "pchk_india_2": {"en": "Save the address of Taj (Romanovskaya Sloboda 26) for North Indian food and vegetarian options.", "ru": "Сохраните адрес Taj (Романовская Слобода, 26) — там северноиндийская кухня и вегетарианские блюда.", "zh": "记下Taj餐厅的地址（罗曼诺夫斯卡亚·斯洛博达街26号），那里有北印度菜和素食选择。"},
    "pchk_india_3": {"en": "A plug adapter — Belarus uses type C / F, 220V.", "ru": "Переходник для розетки — в Беларуси розетки типа C / F, 220 В.", "zh": "转换插头——白俄罗斯使用C/F型插座，220伏。"},
    "pchk_india_title": {"en": "🧳 Before you go — for visitors from India", "ru": "🧳 Перед поездкой — для гостей из Индии", "zh": "🧳 出行前准备——印度游客"},
    "pchk_middle-east_0": {"en": "Passport and — for Egyptians travelling visa-free by air — a valid multiple-entry EU/Schengen visa that has already been used, plus your onward ticket.", "ru": "Паспорт и — для египтян, путешествующих без визы по воздуху, — действующая многократная виза ЕС/Шенгена, которая уже использовалась, плюс билет дальше по маршруту.", "zh": "护照；埃及公民乘飞机免签入境时，还需持有已使用过的有效多次往返欧盟/申根签证，以及后续行程机票。"},
    "pchk_middle-east_1": {"en": "Check halal options before you go: save the addresses of Halal Doner (Griboyedova 30), Ramiz (Galleria Minsk) and Iskender (Komsomolskaya 34).", "ru": "Проверьте халяльные варианты перед поездкой: сохраните адреса Halal Doner (Грибоедова, 30), Ramiz (Галерея Минск) и Iskender (Комсомольская, 34).", "zh": "出发前请确认清真餐饮选择：记下Halal Doner（格里博耶多娃街30号）、Ramiz（明斯克购物中心）和Iskender（共青团街34号）的地址。"},
    "pchk_middle-east_2": {"en": "A prayer mat and a compass app if you pray on the go — the Cathedral Mosque is at 29 Griboyedov St.", "ru": "Молитвенный коврик и приложение-компас, если молитесь в пути, — Соборная мечеть находится на ул. Грибоедова, 29.", "zh": "如果在路上礼拜，请带上礼拜毯和指南针App——大清真寺位于格里博耶多夫街29号。"},
    "pchk_middle-east_3": {"en": "Modest clothes for visiting churches — women cover their heads inside Orthodox churches.", "ru": "Скромная одежда для посещения храмов — женщины внутри православных храмов покрывают голову.", "zh": "参观教堂请着装得体——女性在东正教教堂内需包头。"},
    "pchk_middle-east_title": {"en": "🧳 Before you go — for visitors from the Middle East", "ru": "🧳 Перед поездкой — для гостей с Ближнего Востока", "zh": "🧳 出行前准备——中东游客"},
    "pchk_muslim_0": {"en": "Check halal options before you go — save the addresses of Halal Doner, Ramiz and Iskender, and the phrase <b>Это халяль?</b> (Eto halal'?) — Is this halal?", "ru": "Проверьте халяльные варианты перед поездкой — сохраните адреса Halal Doner, Ramiz и Iskender и фразу <b>Это халяль?</b> (Eto halal'?) — «Это халяль?».", "zh": "出发前请确认清真餐饮选择——记下Halal Doner、Ramiz和Iskender的地址，并记住这句俄语：<b>Это халяль?</b> (Eto halal'?)——这是清真的吗？"},
    "pchk_muslim_1": {"en": "A prayer mat and a compass app if you pray on the go — the Cathedral Mosque is at 29 Griboyedov St.", "ru": "Молитвенный коврик и приложение-компас, если молитесь в пути, — Соборная мечеть находится на ул. Грибоедова, 29.", "zh": "如果在路上礼拜，请带上礼拜毯和指南针App——大清真寺位于格里博耶多夫街29号。"},
    "pchk_muslim_2": {"en": "Modest clothes for visiting churches — women cover their heads inside Orthodox churches.", "ru": "Скромная одежда для посещения храмов — женщины внутри православных храмов покрывают голову.", "zh": "参观教堂请着装得体——女性在东正教教堂内需包头。"},
    "pchk_muslim_title": {"en": "🧳 Before you go — for Muslim visitors", "ru": "🧳 Перед поездкой — для мусульманских гостей", "zh": "🧳 出行前准备——穆斯林游客"},
    "pchk_western-europe_0": {"en": "Passport (valid for at least 6 months after your trip) and medical insurance with at least €10,000 cover, valid in Belarus.", "ru": "Паспорт (действует ещё не менее 6 месяцев после поездки) и медицинская страховка с покрытием не менее €10 000, действующая в Беларуси.", "zh": "护照（行程结束后至少6个月内有效）和医疗保险，保额至少1万欧元，在白俄罗斯有效。"},
    "pchk_western-europe_1": {"en": "Return ticket and hotel booking confirmation — and remember to register if you stay more than 10 days (your hotel usually does it).", "ru": "Обратный билет и подтверждение брони отеля — и не забудьте зарегистрироваться, если остаётесь дольше 10 дней (обычно это делает отель).", "zh": "返程机票和酒店预订确认单——停留超过10天记得办理登记（酒店通常会代办）。"},
    "pchk_western-europe_2": {"en": "Check your flight connections — there are no direct flights from the EU or the UK; most visitors connect via Istanbul or Dubai.", "ru": "Проверьте стыковки рейсов: прямых рейсов из ЕС и Великобритании нет; большинство гостей летят через Стамбул или Дубай.", "zh": "请确认航班中转——欧盟和英国没有直飞航班，大多数游客经伊斯坦布尔或迪拜中转。"},
    "pchk_western-europe_3": {"en": "Some BYN cash for small shops and markets — and tell your bank you are travelling.", "ru": "Немного наличных в BYN для небольших магазинов и рынков — и предупредите банк, что вы в поездке.", "zh": "准备一些白俄罗斯卢布现金，用于小店和市场——并告知银行您要出国旅行。"},
    "pchk_western-europe_title": {"en": "🧳 Before you go — for visitors from Western Europe", "ru": "🧳 Перед поездкой — для гостей из Западной Европы", "zh": "🧳 出行前准备——西欧游客"},
    "pfood_americas_0": {"en": "What you can eat: draniki ✓ · borscht ✓ · kvass ✓ · kolduny ✓ (usually pork — ask if you avoid it). Belarusian food is hearty and mild — “spicy” here means a little black pepper.", "ru": "Что можно есть: драники ✓ · борщ ✓ · квас ✓ · колдуны ✓ (обычно со свининой — спросите, если вы её избегаете). Белорусская еда сытная и мягкая — «острое» здесь означает немного чёрного перца.", "zh": "可以吃什么：土豆饼 ✓ · 罗宋汤 ✓ · 格瓦斯 ✓ · 肉馅饺子 ✓（通常是猪肉馅——如果您忌猪肉请先问）。白俄罗斯菜分量足、口味温和——这里的“辣”只是一点黑胡椒。"},
    "pfood_americas_1": {"en": "What to watch: kvass is fermented and contains a little alcohol. Sour cream comes with almost everything — ask for it on the side if you prefer.", "ru": "На что обратить внимание: квас — бродильный напиток, в нём немного алкоголя. Сметана подаётся почти ко всему — попросите подать её отдельно, если так удобнее.", "zh": "注意事项：格瓦斯是发酵饮料，含少量酒精。几乎每道菜都配酸奶油——如果您愿意，可以要求把酸奶油另外盛放。"},
    "pfood_americas_2": {"en": "Tipping: not expected the way it is at home — rounding up the bill is plenty.", "ru": "Чаевые: здесь не принято оставлять чаевые, как дома, — достаточно округлить счёт в большую сторону.", "zh": "小费：这里不像家里那样讲究给小费——把账单凑个整数就足够了。"},
    "pfood_americas_3": {"en": "Paying: cards are widely accepted; tell your bank you are travelling so your card is not blocked.", "ru": "Оплата: карты принимают почти везде; сообщите своему банку, что вы в поездке, чтобы карту не заблокировали.", "zh": "支付：大多数地方都接受刷卡；请提前告知银行您在旅行，以免银行卡被冻结。"},
    "pfood_americas_title": {"en": "🌎 Eating in Minsk — if you're visiting from the Americas", "ru": "🌎 Еда в Минске — для гостей из Америки", "zh": "🌎 在明斯克吃什么——美洲游客篇"},
    "pfood_asia_0": {"en": "What you can eat: draniki ✓ (ask whether it is fried with meat or lard) · borscht ✓ (ask for no meat if you prefer) · kvass ✓ (lightly sweet, slightly fizzy) · kolduny ⚠ (meat-filled, usually pork — ask before you order).", "ru": "Что можно есть: драники ✓ (спросите, не жарят ли их с мясом или на сале) · борщ ✓ (попросите без мяса, если хотите) · квас ✓ (слегка сладкий, немного газированный) · колдуны ⚠ (с мясной начинкой, обычно свининой — спросите перед заказом).", "zh": "可以吃什么：土豆饼 ✓（请先问清是否用肉或猪油煎制）· 罗宋汤 ✓（如果愿意，可以要求不放肉）· 格瓦斯 ✓（微甜、带气泡）· 肉馅饺子 ⚠（肉馅，通常是猪肉——点餐前请先问）。"},
    "pfood_asia_1": {"en": "What to watch: Belarusian food is very mild — “spicy” here means a little black pepper. Bring your own chilli or ask for hot sauce if you like heat.", "ru": "На что обратить внимание: белорусская еда очень мягкая — «острое» здесь означает немного чёрного перца. Возьмите свой чили или попросите острый соус, если любите острое.", "zh": "注意事项：白俄罗斯菜口味非常清淡——这里的“辣”只是一点黑胡椒。如果您喜欢吃辣，可以自带辣椒或向餐厅要辣酱。"},
    "pfood_asia_2": {"en": "Chinese restaurants in the centre: Yangtze (Ploshchad Svobody 8, 11:00–23:00), Tan Chao (Oktyabrskaya 19, 11:00–23:00), Gu Xiang (Yakuba Kolasa 37, 11:00–01:00). Indian: Taj (Romanovskaya Sloboda 26, 12:00–24:00, vegetarian options, English menu).", "ru": "Китайские рестораны в центре: Yangtze (Ploshchad Svobody 8, 11:00–23:00), Tan Chao (Oktyabrskaya 19, 11:00–23:00), Gu Xiang (Yakuba Kolasa 37, 11:00–01:00). Индийский: Taj (Romanovskaya Sloboda 26, 12:00–24:00, вегетарианские блюда, меню на английском языке).", "zh": "市中心的中国餐厅：Yangtze（Ploshchad Svobody 8, 11:00–23:00）、Tan Chao（Oktyabrskaya 19, 11:00–23:00）、Gu Xiang（Yakuba Kolasa 37, 11:00–01:00）。印度餐厅：Taj（Romanovskaya Sloboda 26, 12:00–24:00,提供素食菜品和英文菜单）。"},
    "pfood_asia_3": {"en": "Payment: WeChat Pay and Alipay are almost never accepted — bring a Visa/Mastercard or cash in BYN.", "ru": "Оплата: WeChat Pay и Alipay почти нигде не принимают — возьмите карту Visa/Mastercard или наличные в BYN.", "zh": "支付：微信支付和支付宝几乎无法使用——请携带Visa/Mastercard银行卡或白卢布现金。"},
    "pfood_asia_title": {"en": "🌏 Eating in Minsk — if you're visiting from Asia", "ru": "🌏 Еда в Минске — для гостей из Азии", "zh": "🌏 在明斯克吃什么——亚洲游客篇"},
    "pfood_china_0": {"en": "What you can eat: draniki ✓ (ask whether it is fried with meat or lard) · borscht ✓ (ask for no meat if you prefer) · kvass ✓ (lightly sweet, slightly fizzy) · kolduny ⚠ (meat-filled, usually pork — ask before you order).", "ru": "Что можно есть: драники ✓ (спросите, не жарят ли их с мясом или на сале) · борщ ✓ (попросите без мяса, если хотите) · квас ✓ (слегка сладкий, немного газированный) · колдуны ⚠ (с мясной начинкой, обычно свининой — спросите перед заказом).", "zh": "可以吃什么：土豆饼 ✓（请先问清是否用肉或猪油煎制）· 罗宋汤 ✓（如果愿意，可以要求不放肉）· 格瓦斯 ✓（微甜、带气泡）· 肉馅饺子 ⚠（肉馅，通常是猪肉——点餐前请先问）。"},
    "pfood_china_1": {"en": "Hot water: ask <b>Горячая вода, пожалуйста</b> (Goryachaya voda, pozhalusta). Chopsticks: <b>Можно палочки?</b> (Mozhno palochki?).", "ru": "Горячая вода: попросите <b>Горячая вода, пожалуйста</b> (Goryachaya voda, pozhalusta). Палочки: <b>Можно палочки?</b> (Mozhno palochki?).", "zh": "热水：可以说<b>Горячая вода, пожалуйста</b> (Goryachaya voda, pozhalusta)。筷子：<b>Можно палочки?</b> (Mozhno palochki?)。"},
    "pfood_china_2": {"en": "Chinese restaurants in the centre: <b>Yangtze</b> (Ploshchad Svobody 8, 11:00–23:00), <b>Tan Chao</b> (Oktyabrskaya 19, 11:00–23:00), <b>Gu Xiang</b> (Yakuba Kolasa 37, 11:00–01:00).", "ru": "Китайские рестораны в центре: <b>Yangtze</b> (Ploshchad Svobody 8, 11:00–23:00), <b>Tan Chao</b> (Oktyabrskaya 19, 11:00–23:00), <b>Gu Xiang</b> (Yakuba Kolasa 37, 11:00–01:00).", "zh": "市中心的中国餐厅：<b>Yangtze</b>（Ploshchad Svobody 8, 11:00–23:00）、<b>Tan Chao</b>（Oktyabrskaya 19, 11:00–23:00）、<b>Gu Xiang</b>（Yakuba Kolasa 37, 11:00–01:00）。"},
    "pfood_china_3": {"en": "Payment: WeChat Pay and Alipay are almost never accepted — bring a Visa/Mastercard or cash in BYN.", "ru": "Оплата: WeChat Pay и Alipay почти нигде не принимают — возьмите карту Visa/Mastercard или наличные в BYN.", "zh": "支付：微信支付和支付宝几乎无法使用——请携带Visa/Mastercard银行卡或白卢布现金。"},
    "pfood_china_4": {"en": "Vegetarian or no pork? Ask <b>Без мяса, пожалуйста</b> (Bez myasa, pozhalusta) — Without meat, please. <b>Без свинины, пожалуйста</b> (Bez svininy, pozhalusta) — Without pork, please.", "ru": "Вегетарианское или без свинины? Скажите <b>Без мяса, пожалуйста</b> (Bez myasa, pozhalusta). <b>Без свинины, пожалуйста</b> (Bez svininy, pozhalusta).", "zh": "吃素或不吃猪肉？请说<b>Без мяса, пожалуйста</b> (Bez myasa, pozhalusta)——请不要放肉。<b>Без свинины, пожалуйста</b> (Bez svininy, pozhalusta)——请不要放猪肉。"},
    "pfood_china_title": {"en": "🇨🇳 Eating in Minsk — if you're visiting from China", "ru": "🇨🇳 Еда в Минске — для гостей из Китая", "zh": "🇨🇳 在明斯克吃什么——中国游客篇"},
    "pfood_eastern-europe_0": {"en": "What you can eat: everything on this page — draniki ✓, borscht ✓, kvass ✓, kolduny ✓. These are your neighbours' dishes too, so nothing here will surprise you.", "ru": "Что можно есть: всё на этой странице — драники ✓, борщ ✓, квас ✓, колдуны ✓. Это блюда ваших соседей, так что здесь вас ничто не удивит.", "zh": "可以吃什么：本页上的所有菜——土豆饼 ✓、罗宋汤 ✓、格瓦斯 ✓、肉馅饺子 ✓。这些也是您邻国的菜肴，所以这里没什么会让您感到意外。"},
    "pfood_eastern-europe_1": {"en": "What to watch: kolduny are usually pork — fine unless you avoid pork. Kvass is a fermented drink with a little alcohol.", "ru": "На что обратить внимание: колдуны обычно со свининой — нормально, если вы не избегаете свинину. Квас — бродильный напиток с небольшим содержанием алкоголя.", "zh": "注意事项：肉馅饺子通常是猪肉馅——如果您不忌猪肉就没问题。格瓦斯是一种发酵饮料，含少量酒精。"},
    "pfood_eastern-europe_2": {"en": "Prices: a main dish plus a drink is roughly 12–20 BYN — cheaper than in Poland or Lithuania.", "ru": "Цены: основное блюдо с напитком — примерно 12–20 BYN, дешевле, чем в Польше или Литве.", "zh": "价格：一道主菜加一杯饮料大约12–20白卢布——比波兰或立陶宛便宜。"},
    "pfood_eastern-europe_3": {"en": "Ordering: Russian is the everyday language, so you can order in Russian. Useful phrases are on the “Eating Out” page.", "ru": "Как заказывать: здесь все говорят по-русски, так что можно заказывать на русском. Полезные фразы — на странице «Питание вне дома».", "zh": "点餐：这里日常使用俄语，您可以用俄语点餐。常用语见“外出就餐”页面。"},
    "pfood_eastern-europe_title": {"en": "🇧🇾 Eating in Minsk — if you're visiting from Eastern Europe", "ru": "🇧🇾 Еда в Минске — для гостей из Восточной Европы", "zh": "🇧🇾 在明斯克吃什么——东欧游客篇"},
    "pfood_india_0": {"en": "What you can eat: draniki ✓ (vegetarian-friendly potato pancakes — ask them to confirm no meat or lard) · borscht ⚠ (often made with meat broth — ask for a vegetarian version) · kvass ✓ (no meat — lightly sweet, slightly fizzy, made from dark bread) · kolduny ✗ (meat-filled — skip; ask if they have potato or mushroom dumplings).", "ru": "Что можно есть: драники ✓ (картофельные оладьи, подходят вегетарианцам — попросите подтвердить, что в них нет мяса и сала) · борщ ⚠ (часто варят на мясном бульоне — попросите вегетарианскую версию) · квас ✓ (без мяса — слегка сладкий, немного газированный, из тёмного хлеба) · колдуны ✗ (с мясной начинкой — пропустите; спросите, есть ли пельмени с картофелем или грибами).", "zh": "可以吃什么：土豆饼 ✓（适合素食者的土豆煎饼——请确认其中不含肉和猪油）· 罗宋汤 ⚠（通常用肉汤熬制——可以要求做素食版本）· 格瓦斯 ✓（不含肉——微甜、带气泡，用黑面包制成）· 肉馅饺子 ✗（肉馅——请跳过；可以问问有没有土豆馅或蘑菇馅的饺子）。"},
    "pfood_india_1": {"en": "Spice: Belarusian food is very mild — “spicy” here means a little black pepper. Bring your own chilli or ask for hot sauce if you like heat.", "ru": "Острота: белорусская еда очень мягкая — «острое» здесь означает немного чёрного перца. Возьмите свой чили или попросите острый соус, если любите острое.", "zh": "辣度：白俄罗斯菜口味非常清淡——这里的“辣”只是一点黑胡椒。如果您喜欢吃辣，可以自带辣椒或向餐厅要辣酱。"},
    "pfood_india_2": {"en": "Missing Indian food? <b>Taj</b> (North Indian, tandoor, vegetarian options, English menu) — Romanovskaya Sloboda 26, 12:00–24:00.", "ru": "Соскучились по индийской еде? <b>Taj</b> (северноиндийская кухня, тандыр, вегетарианские блюда, меню на английском языке) — Romanovskaya Sloboda 26, 12:00–24:00.", "zh": "想念印度菜？<b>Taj</b>（北印度菜、坦都里烤炉、素食菜品、英文菜单）——Romanovskaya Sloboda 26, 12:00–24:00。"},
    "pfood_india_3": {"en": "Useful phrase: <b>У вас есть вегетарианские блюда?</b> (U vas yest' vegetarianskie blyuda?) — Do you have vegetarian dishes?", "ru": "Полезная фраза: <b>У вас есть вегетарианские блюда?</b> (U vas yest' vegetarianskie blyuda?)", "zh": "常用语：<b>У вас есть вегетарианские блюда?</b> (U vas yest' vegetarianskie blyuda?)——你们有素食菜吗？"},
    "pfood_india_4": {"en": "No beef worries here: beef is rarely in these dishes — kolduny are usually pork. Paneer and dal are not on local menus — Taj (above) is the place for Indian food.", "ru": "О говядине не беспокойтесь: говядина в этих блюдах встречается редко — колдуны обычно со свининой. Панир и дал в местных меню не найти — за индийской едой идите в Taj (см. выше).", "zh": "不用担心牛肉：这些菜里很少有牛肉——肉馅饺子通常是猪肉馅。本地菜单上没有印度奶酪（paneer）和扁豆（dal）——想吃印度菜请去上面提到的Taj餐厅。"},
    "pfood_india_title": {"en": "🇮🇳 Eating in Minsk — vegetarian notes", "ru": "🇮🇳 Еда в Минске — вегетарианские заметки", "zh": "🇮🇳 在明斯克吃什么——素食提示"},
    "pfood_middle-east_0": {"en": "What you can eat: draniki ✓ (potato-based — ask: some cafés fry in lard or serve it with meat) · borscht ⚠ (often made with meat broth — ask for a meat-free version) · kvass ⚠ (fermented, a little alcohol — many visitors skip it) · kolduny ✗ (meat-filled, usually pork — skip unless a halal version is offered).", "ru": "Что можно есть: драники ✓ (на основе картофеля — спросите: в некоторых кафе их жарят на сале или подают с мясом) · борщ ⚠ (часто варят на мясном бульоне — попросите версию без мяса) · квас ⚠ (бродильный, немного алкоголя — многие гости его пропускают) · колдуны ✗ (с мясной начинкой, обычно свининой — пропустите, если не предложат халяльную версию).", "zh": "可以吃什么：土豆饼 ✓（以土豆为主——请先问：有些咖啡馆用猪油煎制或配肉上菜）· 罗宋汤 ⚠（通常用肉汤熬制——可以要求做无肉版本）· 格瓦斯 ⚠（发酵饮料，含少量酒精——很多游客会跳过）· 肉馅饺子 ✗（肉馅，通常是猪肉——除非有清真版本，否则请跳过）。"},
    "pfood_middle-east_1": {"en": "Where to eat halal: Halal Doner (Griboyedova 30, 10:00–23:00), Ramiz (6th floor, Galleria Minsk, Pobediteley Ave 9, 11:00–23:00), Iskender (Turkish, Komsomolskaya 34). Formal halal certification is rare in Minsk.", "ru": "Где поесть халяльно: Halal Doner (Griboyedova 30, 10:00–23:00), Ramiz (6-й этаж, Galleria Minsk, Pobediteley Ave 9, 11:00–23:00), Iskender (Turkish, Komsomolskaya 34). Официальная халяльная сертификация в Минске встречается редко.", "zh": "哪里可以吃清真餐：Halal Doner（Griboyedova 30, 10:00–23:00）、Ramiz（Galleria Minsk 6楼,Pobediteley Ave 9, 11:00–23:00）、Iskender（土耳其餐厅,Komsomolskaya 34）。明斯克很少有正式的清真认证。"},
    "pfood_middle-east_2": {"en": "Useful phrases: <b>Это халяль?</b> (Eto halal'?) — Is this halal? <b>Здесь есть свинина?</b> (Zdes' yest' svinina?) — Is there pork in this?", "ru": "Полезные фразы: <b>Это халяль?</b> (Eto halal'?) <b>Здесь есть свинина?</b> (Zdes' yest' svinina?)", "zh": "常用语：<b>Это халяль?</b> (Eto halal'?)——这是清真食品吗？<b>Здесь есть свинина?</b> (Zdes' yest' svinina?)——这道菜里有猪肉吗？"},
    "pfood_middle-east_3": {"en": "Alcohol is served in most restaurants and bars — ask for a table away from the bar if you prefer.", "ru": "Алкоголь подают в большинстве ресторанов и баров — если хотите, попросите столик подальше от бара.", "zh": "大多数餐厅和酒吧都供应酒精饮品——如果您愿意，可以要求坐在离吧台远一点的桌子。"},
    "pfood_middle-east_title": {"en": "🌍 Eating in Minsk — halal notes", "ru": "🌍 Еда в Минске — халяльные заметки", "zh": "🌍 在明斯克吃什么——清真提示"},
    "pfood_muslim_0": {"en": "What you can eat: draniki ✓ (usually fine — potato-based; ask: some cafés fry in lard or serve it with meat) · borscht ⚠ (often made with meat broth — ask for a meat-free version) · kvass ⚠ (a fermented drink with a little alcohol — many visitors skip it) · kolduny ✗ (meat-filled, usually pork — skip unless a halal version is offered).", "ru": "Что можно есть: драники ✓ (обычно подходят — на основе картофеля; спросите: в некоторых кафе их жарят на сале или подают с мясом) · борщ ⚠ (часто варят на мясном бульоне — попросите версию без мяса) · квас ⚠ (бродильный напиток с небольшим содержанием алкоголя — многие гости его пропускают) · колдуны ✗ (с мясной начинкой, обычно свининой — пропустите, если не предложат халяльную версию).", "zh": "可以吃什么：土豆饼 ✓（通常没问题——以土豆为主；请先问：有些咖啡馆用猪油煎制或配肉上菜）· 罗宋汤 ⚠（通常用肉汤熬制——可以要求做无肉版本）· 格瓦斯 ⚠（发酵饮料，含少量酒精——很多游客会跳过）· 肉馅饺子 ✗（肉馅，通常是猪肉——除非有清真版本，否则请跳过）。"},
    "pfood_muslim_1": {"en": "Where to eat halal: <b>Halal Doner</b> (Griboyedova 30, 10:00–23:00), <b>Ramiz</b> (6th floor, Galleria Minsk, Pobediteley Ave 9, 11:00–23:00), <b>Iskender</b> (Turkish, Komsomolskaya 34). Formal halal certification is rare in Minsk — Turkish doner shops and Central Asian restaurants are the usual reliable choice.", "ru": "Где поесть халяльно: <b>Halal Doner</b> (Griboyedova 30, 10:00–23:00), <b>Ramiz</b> (6-й этаж, Galleria Minsk, Pobediteley Ave 9, 11:00–23:00), <b>Iskender</b> (Turkish, Komsomolskaya 34). Официальная халяльная сертификация в Минске встречается редко — надёжный выбор: турецкие донерные и рестораны Средней Азии.", "zh": "哪里可以吃清真餐：<b>Halal Doner</b>（Griboyedova 30, 10:00–23:00）、<b>Ramiz</b>（Galleria Minsk 6楼,Pobediteley Ave 9, 11:00–23:00）、<b>Iskender</b>（土耳其餐厅,Komsomolskaya 34）。明斯克很少有正式的清真认证——土耳其烤肉店和中亚餐厅通常是可靠的选择。"},
    "pfood_muslim_2": {"en": "Useful phrases: <b>Это халяль?</b> (Eto halal'?) — Is this halal? <b>Здесь есть свинина?</b> (Zdes' yest' svinina?) — Is there pork in this? <b>Без свинины, пожалуйста</b> (Bez svininy, pozhalusta) — Without pork, please.", "ru": "Полезные фразы: <b>Это халяль?</b> (Eto halal'?) <b>Здесь есть свинина?</b> (Zdes' yest' svinina?) <b>Без свинины, пожалуйста</b> (Bez svininy, pozhalusta).", "zh": "常用语：<b>Это халяль?</b> (Eto halal'?)——这是清真食品吗？<b>Здесь есть свинина?</b> (Zdes' yest' svinina?)——这道菜里有猪肉吗？<b>Без свинины, пожалуйста</b> (Bez svininy, pozhalusta)——请不要放猪肉。"},
    "pfood_muslim_3": {"en": "Vegetarian dishes: ask <b>У вас есть вегетарианские блюда?</b> (U vas yest' vegetarianskie blyuda?) — Do you have vegetarian dishes? Draniki without meat is the easiest safe order.", "ru": "Вегетарианские блюда: спросите <b>У вас есть вегетарианские блюда?</b> (U vas yest' vegetarianskie blyuda?). Драники без мяса — самый простой безопасный заказ.", "zh": "素食菜：可以问<b>У вас есть вегетарианские блюда?</b> (U vas yest' vegetarianskie blyuda?)——你们有素食菜吗？不放肉的土豆饼是最简单稳妥的选择。"},
    "pfood_muslim_title": {"en": "☪️ Eating in Minsk — halal notes", "ru": "☪️ Еда в Минске — халяльные заметки", "zh": "☪️ 在明斯克吃什么——清真提示"},
    "pfood_western-europe_0": {"en": "What you can eat: draniki ✓ (potato pancakes with sour cream) · borscht ✓ (beetroot soup — ask if it is made with meat broth) · kvass ✓ (lightly sweet, slightly fizzy) · kolduny ✓ (meat dumplings, usually pork).", "ru": "Что можно есть: драники ✓ (картофельные оладьи со сметаной) · борщ ✓ (свекольный суп — спросите, не сварен ли он на мясном бульоне) · квас ✓ (слегка сладкий, немного газированный) · колдуны ✓ (мясные пельмени, обычно со свининой).", "zh": "可以吃什么：土豆饼 ✓（配酸奶油的土豆煎饼）· 罗宋汤 ✓（甜菜汤——请先问清是否用肉汤熬制）· 格瓦斯 ✓（微甜、带气泡）· 肉馅饺子 ✓（肉馅饺子，通常是猪肉馅）。"},
    "pfood_western-europe_1": {"en": "What to watch: portions are hearty — one main dish is a full meal. Kvass contains a little alcohol. Vegetarian? Ask for a meat-free borscht or potato draniki without meat.", "ru": "На что обратить внимание: порции щедрые — одного основного блюда хватит на полноценный обед. Квас содержит немного алкоголя. Вы вегетарианец? Попросите борщ без мяса или драники без мяса.", "zh": "注意事项：分量很足——一道主菜就是一顿饱饭。格瓦斯含少量酒精。素食者？可以要求做无肉罗宋汤或无肉土豆饼。"},
    "pfood_western-europe_2": {"en": "Allergies: tell the waiter — <b>У меня аллергия на…</b> (U menya allergiya na…) — I am allergic to…", "ru": "Аллергия: скажите официанту — <b>У меня аллергия на…</b> (U menya allergiya na…)", "zh": "过敏：请告诉服务员——<b>У меня аллергия на…</b> (U menya allergiya na…)——我对……过敏。"},
    "pfood_western-europe_3": {"en": "Paying: cards are widely accepted in restaurants; keep some cash for small cafés and markets.", "ru": "Оплата: в ресторанах карты принимают почти везде; для маленьких кафе и рынков держите при себе наличные.", "zh": "支付：餐厅大多接受刷卡；小咖啡馆和市场最好备些现金。"},
    "pfood_western-europe_title": {"en": "🇪🇺 Eating in Minsk — if you're visiting from Western Europe", "ru": "🇪🇺 Еда в Минске — для гостей из Западной Европы", "zh": "🇪🇺 在明斯克吃什么——西欧游客篇"},
    "phrase_mean_0": {"en": "Hello (formal)", "ru": "Здравствуйте (официальное приветствие)", "zh": "你好（正式）"},
    "phrase_mean_1": {"en": "Thank you", "ru": "Спасибо", "zh": "谢谢"},
    "phrase_mean_2": {"en": "Please / You're welcome", "ru": "Пожалуйста / Не за что", "zh": "请 / 不客气"},
    "phrase_mean_3": {"en": "How much is this?", "ru": "Сколько это стоит?", "zh": "这个多少钱？"},
    "phrase_mean_4": {"en": "Where is…?", "ru": "Где находится…?", "zh": "……在哪里？"},
    "phrase_mean_5": {"en": "The bill, please", "ru": "Счёт, пожалуйста", "zh": "请买单"},
    "phrase_mean_6": {"en": "I don't understand", "ru": "Я не понимаю", "zh": "我听不懂"},
    "phrase_mean_7": {"en": "Do you speak English?", "ru": "Вы говорите по-английски?", "zh": "你会说英语吗？"},
    "phrase_mean_8": {"en": "Help!", "ru": "Помогите!", "zh": "救命！/ 帮帮我！"},
    "phrase_mean_9": {"en": "Goodbye", "ru": "До свидания", "zh": "再见"},
    "planner_clear": {"en": "Clear my plan", "ru": "Очистить мой план", "zh": "清除我的行程"},
    "planner_day_1": {"en": "1 day", "ru": "1 день", "zh": "1 天"},
    "planner_day_2": {"en": "2 days", "ru": "2 дня", "zh": "2 天"},
    "planner_day_3": {"en": "3 days", "ru": "3 дня", "zh": "3 天"},
    "planner_days_label": {"en": "Days:", "ru": "Дней:", "zh": "天数："},
    "planner_free": {"en": "Free", "ru": "Бесплатно", "zh": "免费"},
    "planner_h1": {"en": "1 · Pick your sights", "ru": "1 · Выберите достопримечательности", "zh": "1 · 选择景点"},
    "planner_h2": {"en": "2 · Pick dishes to try", "ru": "2 · Выберите блюда, которые хотите попробовать", "zh": "2 · 选择想尝试的菜肴"},
    "planner_h3": {"en": "3 · How long are you staying?", "ru": "3 · Сколько дней вы пробудете?", "zh": "3 · 您打算停留几天？"},
    "planner_note": {"en": "Prices are approximate (Nov 2026) — sights are mostly free, food is one serving each. Transport is charged at the metro fare of 1.25 BYN a ride (since 25 Nov 2026). CNY uses ≈ 2.23 CNY per BYN. Staying overnight? A hostel bed is ≈ 60 BYN/night, a mid-range hotel ≈ 150 BYN/night — add it to your total.", "ru": "Цены приблизительные (ноябрь 2026 г.) — достопримечательности в основном бесплатные, еда указана за одну порцию каждого блюда. Транспорт рассчитан по тарифу метро 1,25 BYN за поездку (с 25 ноября 2026 г.). Курс юаня — ≈ 2,23 CNY за BYN. Ночуете в городе? Кровать в хостеле — ≈ 60 BYN/ночь, отель среднего класса — ≈ 150 BYN/ночь: добавьте это к общей сумме.", "zh": "价格为约价（2026年11月）——景点大多免费，餐饮按每道菜一份计算。交通按地铁票价计算，每次 1.25 白卢布（自2026年11月25日起）。人民币汇率约为 1 白卢布 ≈ 2.23 元。需要在明斯克过夜吗？青年旅舍床位约 60 白卢布/晚，中档酒店约 150 白卢布/晚——请计入总费用。"},
    "planner_rides_label": {"en": "Metro rides per day:", "ru": "Поездок на метро в день:", "zh": "每天地铁乘坐次数："},
    "planner_total": {"en": "Your plan: sights {s} · dishes {d} · days {n}<br>Sights {sc} + food {fc} + transport {tc} = <b>{total} BYN (≈ {cny} CNY)</b>", "ru": "Ваш план: достопримечательностей {s} · блюд {d} · дней {n}<br>Достопримечательности {sc} + еда {fc} + транспорт {tc} = <b>{total} BYN (≈ {cny} CNY)</b>", "zh": "您的行程：景点 {s} 个 · 菜肴 {d} 道 · 天数 {n} 天<br>景点 {sc} + 餐饮 {fc} + 交通 {tc} = <b>{total} BYN（约 {cny} CNY）</b>"},
    "psight_americas_0": {"en": "Most sights in this guide are free and outdoors — the only ticket is the National Library observation deck (about 10 BYN).", "ru": "Большинство достопримечательностей в этом путеводителе бесплатны и находятся на открытом воздухе — единственный билет это смотровая площадка Национальной библиотеки (около 10 BYN).", "zh": "本指南中的大多数景点免费且在户外——唯一需要门票的是国家图书馆观景台（约10白俄罗斯卢布）。"},
    "psight_americas_1": {"en": "Jet lag tip: Minsk is UTC+3 — 7–8 hours ahead of the US East Coast. Start with the open-air sights on day one and save the museums for when you are rested.", "ru": "Совет при джетлаге: в Минске UTC+3 — на 7–8 часов впереди восточного побережья США. В первый день начните с достопримечательностей под открытым небом, а музеи оставьте на потом, когда отдохнёте.", "zh": "时差小贴士：明斯克是UTC+3，比美国东海岸快7–8小时。第一天先游览露天景点，等休息好了再去博物馆。"},
    "psight_americas_2": {"en": "Inside churches, dress modestly and ask before taking photos. Photography outdoors is fine everywhere.", "ru": "В храмах одевайтесь скромно и спрашивайте разрешения, прежде чем фотографировать. Фотографировать на улице можно везде.", "zh": "在教堂内请着装得体，拍照前先征得同意。在户外拍照到处都可以。"},
    "psight_americas_3": {"en": "The metro is spotless, cheap (1.25 BYN a ride) and easy — Line 1 runs under Independence Avenue.", "ru": "Метро здесь чистое, дешёвое (1,25 BYN за поездку) и удобное — 1-я линия проходит под проспектом Независимости.", "zh": "地铁干净、便宜（单程1.25白俄罗斯卢布），也很方便——1号线沿独立大街运行。"},
    "psight_americas_title": {"en": "🌎 Visiting from the Americas? At the sights", "ru": "🌎 Приехали из Америки? На достопримечательностях", "zh": "🌎 从美洲来？游览景点"},
    "psight_asia_0": {"en": "Most sights in this guide are free and outdoors — the only ticket is the National Library observation deck (about 10 BYN).", "ru": "Большинство достопримечательностей в этом путеводителе бесплатны и находятся на открытом воздухе — единственный билет это смотровая площадка Национальной библиотеки (около 10 BYN).", "zh": "本指南中的大多数景点免费且在户外——唯一需要门票的是国家图书馆观景台（约10白俄罗斯卢布）。"},
    "psight_asia_1": {"en": "Inside churches, be quiet and ask before taking photos. Photography outdoors is fine everywhere.", "ru": "В храмах ведите себя тихо и спрашивайте разрешения, прежде чем фотографировать. Фотографировать на улице можно везде.", "zh": "在教堂内请保持安静，拍照前先征得同意。在户外拍照到处都可以。"},
    "psight_asia_2": {"en": "You don't need to remove your shoes in churches or museums here — that custom doesn't apply in Belarus.", "ru": "В храмах и музеях здесь не нужно снимать обувь — такого обычая в Беларуси нет.", "zh": "在白俄罗斯的教堂和博物馆里不需要脱鞋——这里没有这个习俗。"},
    "psight_asia_3": {"en": "Russian is the everyday language; younger people speak some English. The home page has a Survival Kit with Russian phrases.", "ru": "Русский язык здесь повседневный; молодые люди немного говорят по-английски. На главной странице есть «Набор выживания» с русскими фразами.", "zh": "俄语是这里的日常语言；年轻人会说一些英语。首页有俄语短语“生存锦囊”。"},
    "psight_asia_4": {"en": "The metro has 3 lines and costs 1.25 BYN a ride — Line 1 runs under Independence Avenue, the city's main axis.", "ru": "В метро 3 линии, поездка стоит 1,25 BYN — 1-я линия проходит под проспектом Независимости, главной осью города.", "zh": "地铁有3条线路，单程1.25白俄罗斯卢布——1号线沿独立大街运行，那是城市的主轴线。"},
    "psight_asia_title": {"en": "🌏 Visiting from Asia? At the sights", "ru": "🌏 Приехали из Азии? На достопримечательностях", "zh": "🌏 从亚洲来？游览景点"},
    "psight_china_0": {"en": "Most sights in this guide are free and outdoors — the only ticket is the National Library observation deck (about 10 BYN).", "ru": "Большинство достопримечательностей в этом путеводителе бесплатны и находятся на открытом воздухе — единственный билет это смотровая площадка Национальной библиотеки (около 10 BYN).", "zh": "本指南中的大多数景点免费且在户外——唯一需要门票的是国家图书馆观景台（约10白俄罗斯卢布）。"},
    "psight_china_1": {"en": "Inside churches, be quiet and ask before taking photos. Photography outdoors is fine everywhere.", "ru": "В храмах ведите себя тихо и спрашивайте разрешения, прежде чем фотографировать. Фотографировать на улице можно везде.", "zh": "在教堂内请保持安静，拍照前先征得同意。在户外拍照到处都可以。"},
    "psight_china_2": {"en": "Russian is the everyday language; younger people speak some English. The home page has a Survival Kit with Russian phrases and the Chinese Embassy's emergency numbers.", "ru": "Русский язык здесь повседневный; молодые люди немного говорят по-английски. На главной странице есть «Набор выживания» с русскими фразами и номерами экстренной связи посольства Китая.", "zh": "俄语是这里的日常语言；年轻人会说一些英语。首页有俄语短语“生存锦囊”，还有中国大使馆的紧急电话。"},
    "psight_china_3": {"en": "Emergency: police 102, ambulance 103, fire 101. The Chinese Embassy's 24-hour consular line is +375-29-6286868.", "ru": "Экстренные службы: полиция 102, скорая помощь 103, пожарная служба 101. Круглосуточная консульская линия посольства Китая: +375-29-6286868.", "zh": "紧急电话：警察102、救护车103、消防101。中国大使馆24小时领事保护电话：+375-29-6286868。"},
    "psight_china_title": {"en": "🇨🇳 Visiting from China? At the sights", "ru": "🇨🇳 Приехали из Китая? На достопримечательностях", "zh": "🇨🇳 从中国来？游览景点"},
    "psight_eastern-europe_0": {"en": "You know the history: Victory Square and the Island of Tears are memorials to the same war your grandparents remember — they are places to be quiet in.", "ru": "Вы знаете эту историю: Площадь Победы и Остров слёз — мемориалы той же войны, которую помнят ваши бабушки и дедушки. В этих местах принято молчать.", "zh": "您了解这段历史：胜利广场和泪岛是纪念同一场战争的纪念地——那是您祖辈记忆中的战争，在这些地方请保持安静。"},
    "psight_eastern-europe_1": {"en": "The National Library observation deck (about 10 BYN) is the only ticket in this guide — everything else is free and outdoors.", "ru": "Смотровая площадка Национальной библиотеки (около 10 BYN) — единственный платный билет в этом путеводителе, всё остальное бесплатно и на открытом воздухе.", "zh": "国家图书馆观景台（约10白俄罗斯卢布）是本指南中唯一需要门票的地方——其余景点全部免费且都在户外。"},
    "psight_eastern-europe_2": {"en": "Russian is the everyday language — you can read the signs and ask the way in Russian.", "ru": "Русский язык здесь повседневный — вы сможете читать указатели и спрашивать дорогу по-русски.", "zh": "俄语是这里的日常语言——您可以看懂路标，也可以用俄语问路。"},
    "psight_eastern-europe_3": {"en": "In Orthodox churches, dress modestly and ask before taking photos inside.", "ru": "В православных храмах одевайтесь скромно и спрашивайте разрешения, прежде чем фотографировать внутри.", "zh": "在东正教教堂内，请着装得体，拍照前先征得同意。"},
    "psight_eastern-europe_title": {"en": "🇧🇾 Visiting from Eastern Europe? At the sights", "ru": "🇧🇾 Приехали из Восточной Европы? На достопримечательностях", "zh": "🇧🇾 从东欧来？游览景点"},
    "psight_india_0": {"en": "You don't need to remove your shoes in churches or museums here — that custom doesn't apply in Belarus.", "ru": "В храмах и музеях здесь не нужно снимать обувь — такого обычая в Беларуси нет.", "zh": "在白俄罗斯的教堂和博物馆里不需要脱鞋——这里没有这个习俗。"},
    "psight_india_1": {"en": "In Orthodox churches, dress modestly and ask before taking photos inside.", "ru": "В православных храмах одевайтесь скромно и спрашивайте разрешения, прежде чем фотографировать внутри.", "zh": "在东正教教堂内，请着装得体，拍照前先征得同意。"},
    "psight_india_2": {"en": "Most sights are free and outdoors; the only ticket in this guide is the National Library observation deck (about 10 BYN).", "ru": "Большинство достопримечательностей бесплатны и находятся на открытом воздухе; единственный билет в этом путеводителе — смотровая площадка Национальной библиотеки (около 10 BYN).", "zh": "大多数景点免费且在户外；本指南中唯一需要门票的是国家图书馆观景台（约10白俄罗斯卢布）。"},
    "psight_india_3": {"en": "Emergency: police 102, ambulance 103, fire 101 — they work from any phone, no SIM balance needed.", "ru": "Экстренные службы: полиция 102, скорая помощь 103, пожарная служба 101 — работают с любого телефона, баланс SIM-карты не нужен.", "zh": "紧急电话：警察102、救护车103、消防101——任何电话都能拨打，无需SIM卡余额。"},
    "psight_india_title": {"en": "🇮🇳 Visiting from India? At the sights", "ru": "🇮🇳 Приехали из Индии? На достопримечательностях", "zh": "🇮🇳 从印度来？游览景点"},
    "psight_middle-east_0": {"en": "Minsk Cathedral Mosque (29 Griboyedov St) is the city's main mosque, a short walk north of Maladzyozhnaya metro station.", "ru": "Минская соборная мечеть (ул. Грибоедова, 29) — главная мечеть города, в нескольких минутах ходьбы к северу от станции метро «Молодёжная».", "zh": "明斯克大清真寺（格里博耶多夫街29号）是全市主要的清真寺，距青年站地铁站向北步行不远。"},
    "psight_middle-east_1": {"en": "In Orthodox churches, dress modestly — women cover their heads inside — and ask before taking photos.", "ru": "В православных храмах одевайтесь скромно — женщины внутри покрывают голову — и спрашивайте разрешения, прежде чем фотографировать.", "zh": "在东正教教堂内请着装得体——女性在教堂内需包头——拍照前先征得同意。"},
    "psight_middle-east_2": {"en": "Memorials like Victory Square and the Island of Tears are places to be quiet and respectful.", "ru": "Такие мемориалы, как Площадь Победы и Остров слёз, — места, где нужно вести себя тихо и с уважением.", "zh": "胜利广场和泪岛这样的纪念地，请保持安静、怀着敬意参观。"},
    "psight_middle-east_3": {"en": "Most sights are free and outdoors; the only ticket in this guide is the National Library observation deck (about 10 BYN).", "ru": "Большинство достопримечательностей бесплатны и находятся на открытом воздухе; единственный билет в этом путеводителе — смотровая площадка Национальной библиотеки (около 10 BYN).", "zh": "大多数景点免费且在户外；本指南中唯一需要门票的是国家图书馆观景台（约10白俄罗斯卢布）。"},
    "psight_middle-east_4": {"en": "Summer days are long — sunset is late, so you can sightsee well into the evening.", "ru": "Летом дни длинные — солнце садится поздно, так что осматривать достопримечательности можно допоздна.", "zh": "夏天白昼很长——日落很晚，您可以一直游览到傍晚。"},
    "psight_middle-east_title": {"en": "🌍 Visiting from the Middle East? At the sights", "ru": "🌍 Приехали с Ближнего Востока? На достопримечательностях", "zh": "🌍 从中东来？游览景点"},
    "psight_muslim_0": {"en": "Minsk Cathedral Mosque (29 Griboyedov St) is the city's main mosque, a short walk north of Maladzyozhnaya metro station.", "ru": "Минская соборная мечеть (ул. Грибоедова, 29) — главная мечеть города, в нескольких минутах ходьбы к северу от станции метро «Молодёжная».", "zh": "明斯克大清真寺（格里博耶多夫街29号）是全市主要的清真寺，距青年站地铁站向北步行不远。"},
    "psight_muslim_1": {"en": "In Orthodox churches, dress modestly — women cover their heads inside — and ask before taking photos.", "ru": "В православных храмах одевайтесь скромно — женщины внутри покрывают голову — и спрашивайте разрешения, прежде чем фотографировать.", "zh": "在东正教教堂内请着装得体——女性在教堂内需包头——拍照前先征得同意。"},
    "psight_muslim_2": {"en": "Memorials like Victory Square and the Island of Tears are places to be quiet and respectful.", "ru": "Такие мемориалы, как Площадь Победы и Остров слёз, — места, где нужно вести себя тихо и с уважением.", "zh": "胜利广场和泪岛这样的纪念地，请保持安静、怀着敬意参观。"},
    "psight_muslim_3": {"en": "Friday prayers: the Cathedral Mosque (29 Griboyedov St) is the main place — arrive early, as it fills up.", "ru": "Пятничная молитва: Соборная мечеть (ул. Грибоедова, 29) — главное место; приходите заранее, там бывает полно.", "zh": "周五聚礼：大清真寺（格里博耶多夫街29号）是主要场所——请提前到，人很多。"},
    "psight_muslim_title": {"en": "☪️ Visiting from a Muslim-majority country? At the sights", "ru": "☪️ Приехали из страны с мусульманским большинством? На достопримечательностях", "zh": "☪️ 从穆斯林国家来？游览景点"},
    "psight_western-europe_0": {"en": "Most sights in this guide are free and outdoors — the only ticket is the National Library observation deck (about 10 BYN).", "ru": "Большинство достопримечательностей в этом путеводителе бесплатны и находятся на открытом воздухе — единственный билет это смотровая площадка Национальной библиотеки (около 10 BYN).", "zh": "本指南中的大多数景点免费且在户外——唯一需要门票的是国家图书馆观景台（约10白俄罗斯卢布）。"},
    "psight_western-europe_1": {"en": "Register if you stay more than 10 days — your hotel usually does it; ask at check-in.", "ru": "Если остаётесь дольше 10 дней, зарегистрируйтесь — обычно это делает отель; уточните при заселении.", "zh": "停留超过10天需办理登记——酒店通常会代办，入住时请确认。"},
    "psight_western-europe_2": {"en": "Inside churches, be quiet, dress modestly and ask before taking photos. Photography outdoors is fine everywhere.", "ru": "В храмах ведите себя тихо, одевайтесь скромно и спрашивайте разрешения, прежде чем фотографировать. Фотографировать на улице можно везде.", "zh": "在教堂内请保持安静、着装得体，拍照前先征得同意。在户外拍照到处都可以。"},
    "psight_western-europe_3": {"en": "Memorials like Victory Square and the Island of Tears are places to be quiet and respectful.", "ru": "Такие мемориалы, как Площадь Победы и Остров слёз, — места, где нужно вести себя тихо и с уважением.", "zh": "胜利广场和泪岛这样的纪念地，请保持安静、怀着敬意参观。"},
    "psight_western-europe_4": {"en": "The metro is the easiest way between sights — Line 1 runs under Independence Avenue, 1.25 BYN a ride.", "ru": "Метро — самый простой способ перемещаться между достопримечательностями: 1-я линия проходит под проспектом Независимости, поездка стоит 1,25 BYN.", "zh": "地铁是在各景点之间往来最方便的方式——1号线沿独立大街运行，单程票价1.25白俄罗斯卢布。"},
    "psight_western-europe_title": {"en": "🇪🇺 Visiting from Western Europe? At the sights", "ru": "🇪🇺 Приехали из Западной Европы? На достопримечательностях", "zh": "🇪🇺 从西欧来？游览景点"},
    "pyr_down": {"en": "Go deeper ↓", "ru": "Углубиться ↓", "zh": "深入了解 ↓"},
    "pyr_down_note_dishes": {"en": "the three dishes, up close — level 2, then the practical detail at level 3", "ru": "три блюда вблизи — уровень 2, а затем практические детали на уровне 3", "zh": "近距离看三道菜——第二层，接着是第三层的实用细节"},
    "pyr_down_note_eating": {"en": "the practical detail — level 3", "ru": "практические детали — уровень 3", "zh": "实用细节——第三层"},
    "pyr_down_note_landmarks": {"en": "the great squares and the library, up close — level 3", "ru": "главные площади и библиотека вблизи — уровень 3", "zh": "近距离看宏伟广场与图书馆——第三层"},
    "pyr_down_note_sights": {"en": "the old town, street by street — level 2, then the landmarks in detail at level 3", "ru": "старый город, улица за улицей, — уровень 2, а затем достопримечательности в деталях на уровне 3", "zh": "老城逐街漫步——第二层，接着是第三层的地标详解"},
    "pyr_up_back": {"en": "back to", "ru": "назад к", "zh": "返回"},
    "pyr_up_corner": {"en": "↑ Back to the cornerstone", "ru": "↑ Назад к базовому гиду", "zh": "↑ 返回总纲"},
    "pyr_up_level": {"en": "↑ Back one level", "ru": "↑ Назад на один уровень", "zh": "↑ 返回上一层"},
    "sec_blog_h2": {"en": "Blog", "ru": "Блог", "zh": "博客"},
    "sec_blog_lead": {"en": "Short notes from Minsk — first impressions, the library at night, and winter in the city.", "ru": "Короткие заметки из Минска — первые впечатления, библиотека ночью и зима в городе.", "zh": "来自明斯克的短札——第一印象、夜晚的图书馆和冬日的城市。"},
    "sec_checklist_h2": {"en": "Checklist: Before You Go", "ru": "Чек-лист: перед поездкой", "zh": "出行前清单"},
    "sec_checklist_lead": {"en": "Tick things off as you pack. Winter in Minsk is properly cold — the warm clothes are the ones that matter most.", "ru": "Отмечайте пункты по мере сборов. Зима в Минске по-настоящему холодная — тёплая одежда важнее всего.", "zh": "收拾行李时逐项打勾。明斯克的冬天是真的冷——保暖的衣服最重要。"},
    "sec_chinese-food_h2": {"en": "Where to Buy Chinese Food", "ru": "Где купить китайскую еду", "zh": "哪里能买到中国食品"},
    "sec_chinese-food_lead": {"en": "Craving a taste of home? These shops sell Chinese sauces, hot pot bases, noodles, tofu and snacks — with addresses, hours and phone numbers.", "ru": "Захотелось вкуса дома? В этих магазинах продаются китайские соусы, основы для хот-пота, лапша, тофу и снеки — с адресами, часами работы и телефонами.", "zh": "想念家乡的味道？这些商店有中国调味料、火锅底料、面条、豆腐和小吃——附地址、营业时间和电话。"},
    "sec_facts_h2": {"en": "At a Glance", "ru": "Минск в цифрах", "zh": "明斯克速览"},
    "sec_facts_lead": {"en": "A few numbers to know before you arrive in Minsk.", "ru": "Несколько цифр, которые стоит знать до приезда в Минск.", "zh": "来明斯克之前，先了解一下这几个数字。"},
    "sec_faq_h2": {"en": "FAQ & Feedback", "ru": "Вопросы и ответы", "zh": "常见问题与反馈"},
    "sec_faq_lead": {"en": "The questions every visitor asks before coming to Minsk — tap a question to see the answer.", "ru": "Вопросы, которые задаёт каждый турист перед поездкой в Минск, — нажмите на вопрос, чтобы увидеть ответ.", "zh": "每位游客来明斯克之前都会问的问题——点击问题查看答案。"},
    "sec_foods-dishes_h2": {"en": "Belarusian Classics on the Plate", "ru": "Белорусская классика на тарелке", "zh": "白俄罗斯经典菜肴"},
    "sec_foods-dishes_lead": {"en": "A closer look at the three dishes every visitor should try — the second level of the foods pyramid.", "ru": "Более пристальный взгляд на три блюда, которые стоит попробовать каждому гостю, — второй уровень пирамиды еды.", "zh": "细看每位游客都该尝的三道菜——美食金字塔的第二层。"},
    "sec_foods-eating-out_h2": {"en": "Eating Out in Minsk: Prices, Places & How to Order", "ru": "Едим вне дома в Минске: цены, места и как заказать", "zh": "在明斯克外出就餐：价格、地点与点餐方法"},
    "sec_foods-eating-out_lead": {"en": "The practical detail: what things cost, where to eat, and the words to order with — the third level of the foods pyramid.", "ru": "Практические детали: сколько что стоит, где поесть и какие слова нужны, чтобы сделать заказ, — третий уровень пирамиды еды.", "zh": "实用细节：价格、就餐地点和点餐用语——美食金字塔的第三层。"},
    "sec_foods-guide_h2": {"en": "What to Eat in Minsk: The Essential Guide", "ru": "Что поесть в Минске: главный гид", "zh": "在明斯克吃什么：必备指南"},
    "sec_foods-guide_lead": {"en": "The cornerstone guide to eating in Minsk — level 1, the general picture. The articles below go deeper, level by level.", "ru": "Базовый гид по еде в Минске — уровень 1, общая картина. Статьи ниже углубляются всё дальше, уровень за уровнем.", "zh": "明斯克美食总纲指南——第一层，总体概览。下面的文章会一层层深入。"},
    "sec_foods_h2": {"en": "What to Eat", "ru": "Что попробовать", "zh": "吃什么"},
    "sec_foods_lead": {"en": "Belarusian food is hearty and warming — don't miss these four. <a href=\"foods-guide.html\">Read the essential guide →</a>", "ru": "Белорусская кухня — сытная и согревающая: не пропустите эти четыре блюда. <a href=\"foods-guide.html\">Читайте подробный гид →</a>", "zh": "白俄罗斯菜丰盛暖胃——这四道千万别错过。<a href=\"foods-guide.html\">阅读必备指南 →</a>"},
    "sec_kit_h2": {"en": "Survival Kit for Chinese Visitors", "ru": "Набор выживания для гостей из Китая", "zh": "中国游客生存锦囊"},
    "sec_kit_lead": {"en": "Most Minsk guides are written for English speakers. This one is for visitors from China — phrases, money, fares and emergency numbers in one place.", "ru": "Большинство гидов по Минску написаны для англоговорящих. Этот — для гостей из Китая: фразы, деньги, тарифы и экстренные номера — всё в одном месте.", "zh": "大多数明斯克指南是为说英语的游客写的。这份是为中国游客准备的——常用语、货币、票价和紧急电话都在这里。"},
    "sec_plan_h2": {"en": "3-Day Plan", "ru": "План на 3 дня", "zh": "三日行程"},
    "sec_plan_lead": {"en": "At this pace, three days covers all the highlights — unhurried.", "ru": "В таком темпе за три дня вы не спеша осмотрите все главные достопримечательности.", "zh": "按这个节奏，三天就能从容逛完所有亮点。"},
    "sec_planner_h2": {"en": "My Minsk Planner", "ru": "Мой планировщик Минска", "zh": "我的明斯克行程规划"},
    "sec_planner_lead": {"en": "Other guides hand you a fixed itinerary. Build your own here — tick what you want to see and eat, and see what the trip costs. Your choices are saved in this browser.", "ru": "Другие гиды предлагают готовый маршрут. Составьте свой здесь: отметьте, что хотите увидеть и попробовать, и узнайте, во сколько обойдётся поездка. Ваши выборы сохраняются в этом браузере.", "zh": "别的指南给你的是固定行程。在这里自己做主——勾选想看的景点和想吃的东西，就能看到这趟旅行要花多少钱。你的选择会保存在这个浏览器里。"},
    "sec_sights-guide_h2": {"en": "Best Places in Minsk: The Essential Guide", "ru": "Лучшие места Минска: главный гид", "zh": "明斯克最佳去处：必备指南"},
    "sec_sights-guide_lead": {"en": "The cornerstone guide to Minsk's sights — level 1, the general picture. The articles below go deeper, level by level.", "ru": "Базовый гид по достопримечательностям Минска — уровень 1, общая картина. Статьи ниже углубляются всё дальше, уровень за уровнем.", "zh": "明斯克景点总纲指南——第一层，总体概览。下面的文章会一层层深入。"},
    "sec_sights-landmarks_h2": {"en": "Minsk's Great Landmarks in Detail", "ru": "Главные достопримечательности Минска в деталях", "zh": "明斯克著名地标详解"},
    "sec_sights-landmarks_lead": {"en": "A detailed look at the city's grand squares and its futuristic library — the third level of the sights pyramid.", "ru": "Подробный рассказ о главных площадях города и его футуристической библиотеке — третий уровень пирамиды достопримечательностей.", "zh": "细看这座城市的宏伟广场和未来感十足的图书馆——景点金字塔的第三层。"},
    "sec_sights-old-town_h2": {"en": "Upper Town & Trinity Suburb: Minsk's Old Town Walk", "ru": "Верхний город и Троицкое предместье: прогулка по старому Минску", "zh": "上城区与三一郊区：漫步明斯克老城"},
    "sec_sights-old-town_lead": {"en": "A closer look at Minsk's oldest streets — the second level of the sights pyramid.", "ru": "Более пристальный взгляд на самые старые улицы Минска — второй уровень пирамиды достопримечательностей.", "zh": "细看明斯克最古老的街道——景点金字塔的第二层。"},
    "sec_sights_h2": {"en": "Best Places in Minsk", "ru": "Лучшие места Минска", "zh": "明斯克必游景点"},
    "sec_sights_lead": {"en": "The best things to do in Minsk — grand squares, memorials and one very futuristic library. <span id=\"fav-count\"></span> <a href=\"sights-guide.html\">Read the essential guide →</a>", "ru": "Лучшее, что стоит увидеть в Минске: парадные площади, мемориалы и одна очень футуристичная библиотека. <span id=\"fav-count\"></span> <a href=\"sights-guide.html\">Читайте подробный гид →</a>", "zh": "明斯克最值得一去的地方——宏伟的广场、纪念碑和一座非常未来感的图书馆。<span id=\"fav-count\"></span> <a href=\"sights-guide.html\">阅读必备指南 →</a>"},
    "sec_tips_h2": {"en": "Good to Know", "ru": "Полезно знать", "zh": "实用小贴士"},
    "sec_tips_lead": {"en": "A quick read before you go saves a few wrong turns.", "ru": "Прочтите это перед поездкой — и избежите нескольких неверных поворотов.", "zh": "出发前快速读一遍，能少走几步弯路。"},
    "sight_0_desc": {"en": "One of the largest squares in Europe, flanked by the House of Government from the early 1930s and the main building of Belarusian State University. On its western corner stands the Church of Saints Simon and Helena, built of dark red brick in 1905–1910 — the most photographed building in Minsk.", "ru": "Одна из крупнейших площадей Европы: по её краям — Дом правительства начала 1930-х годов и главный корпус Белорусского государственного университета. В западном углу стоит костёл Святых Симона и Елены, построенный из тёмно-красного кирпича в 1905–1910 годах, — самое фотографируемое здание Минска.", "zh": "欧洲最大的广场之一，广场两侧是20世纪30年代初的政府大楼和白俄罗斯国立大学主楼。西角是建于1905—1910年的深红色砖砌圣西蒙与圣海伦娜教堂——明斯克最常被拍照的建筑。"},
    "sight_0_metro": {"en": "Metro Line 1 · Ploshcha Lenina station", "ru": "Линия 1 метро · станция Ploshcha Lenina (Площадь Ленина)", "zh": "地铁1号线 · Ploshcha Lenina站（列宁广场站）"},
    "sight_0_name": {"en": "Independence Square & the Red Church", "ru": "Independence Square & the Red Church (Площадь Независимости и Красный костёл)", "zh": "Independence Square & the Red Church（独立广场与红教堂）"},
    "sight_0_tag": {"en": "City landmark", "ru": "Символ города", "zh": "城市地标"},
    "sight_1_desc": {"en": "Minsk's main WWII memorial: a tall granite obelisk crowned with the Order of Victory, an eternal flame burning at its foot, and an underground hall of memory whose walls carry the names of decorated soldiers and partisans.", "ru": "Главный мемориал Минска, посвящённый Великой Отечественной войне: высокий гранитный обелиск, увенчанный орденом «Победа», Вечный огонь у его подножия и подземный зал памяти, на стенах которого — имена награждённых солдат и партизан.", "zh": "明斯克主要的二战纪念地：一座高大的花岗岩方尖碑，顶端是胜利勋章，碑脚燃烧着长明火，地下纪念厅的墙上刻着受勋士兵和游击队员的名字。"},
    "sight_1_metro": {"en": "Metro Line 1 · Ploshcha Peramohi station", "ru": "Линия 1 метро · станция Ploshcha Peramohi (Площадь Победы)", "zh": "地铁1号线 · Ploshcha Peramohi站（胜利广场站）"},
    "sight_1_name": {"en": "Victory Square", "ru": "Victory Square (Площадь Победы)", "zh": "Victory Square（胜利广场）"},
    "sight_1_tag": {"en": "Memorial", "ru": "Мемориал", "zh": "纪念地"},
    "sight_2_desc": {"en": "A small artificial island in the Svislach, reached by a footbridge from Trinity Suburb. Its memorial complex honours the Belarusian soldiers who died in the Soviet–Afghan War of 1979–1989; the weeping angel statue is the island's most moving sight.", "ru": "Небольшой искусственный остров на Свислочи, куда ведёт пешеходный мост из Троицкого предместья. Мемориальный комплекс посвящён белорусским солдатам, погибшим в советско-афганской войне 1979–1989 годов; плачущий ангел — самый трогательный образ острова.", "zh": "斯维斯洛奇河上的一座小型人工岛，从三一郊区经人行桥可达。纪念建筑群缅怀在1979—1989年苏联—阿富汗战争中牺牲的白俄罗斯士兵，哭泣的天使雕像是岛上最动人的景象。"},
    "sight_2_metro": {"en": "On foot: footbridge from Trinity Suburb", "ru": "Пешком: пешеходный мост из Троицкого предместья", "zh": "步行：从三一郊区经人行桥前往"},
    "sight_2_name": {"en": "Island of Tears", "ru": "Island of Tears (Остров слёз)", "zh": "Island of Tears（泪岛）"},
    "sight_2_tag": {"en": "Memorial", "ru": "Мемориал", "zh": "纪念地"},
    "sight_3_desc": {"en": "A glass rhombicuboctahedron opened in 2006, rising more than twenty storeys high and changing colour after dark — Minsk's most futuristic landmark. The top-floor observation deck gives a panoramic view over the whole city.", "ru": "Стеклянный ромбокубооктаэдр, открытый в 2006 году, высотой более двадцати этажей, который после наступления темноты меняет цвет, — самый футуристичный символ Минска. С обзорной площадки на верхнем этаже открывается панорамный вид на весь город.", "zh": "2006年开放的玻璃菱形十二面体建筑，高二十多层，入夜后会变换颜色——明斯克最具未来感的地标。顶层的观景台可以俯瞰整座城市。"},
    "sight_3_metro": {"en": "Metro Line 1 · Uschod station", "ru": "Линия 1 метро · станция Uschod (Восток)", "zh": "地铁1号线 · Uschod站（东方站）"},
    "sight_3_name": {"en": "National Library of Belarus", "ru": "National Library of Belarus (Национальная библиотека Беларуси)", "zh": "National Library of Belarus（白俄罗斯国家图书馆）"},
    "sight_3_tag": {"en": "Architectural wonder", "ru": "Архитектурное чудо", "zh": "建筑奇观"},
    "sight_4_desc": {"en": "The closest Minsk comes to an old town: the medieval market square, the city hall, and the blue-and-white Holy Spirit Cathedral, part of a 17th-century monastery. One of the few pockets of pre-war Minsk still standing — best wandered at dusk.", "ru": "Ближе всего к старому городу в Минске: средневековая рыночная площадь, ратуша и бело-голубой Свято-Духов кафедральный собор — часть монастыря XVII века. Один из немногих уцелевших уголков довоенного Минска; лучше всего гулять здесь в сумерках.", "zh": "这是明斯克最接近老城的地方：中世纪集市广场、市政厅，以及蓝白相间的圣灵大教堂——17世纪修道院的一部分。这是战前明斯克少数保存下来的街区之一，黄昏时漫步最美。"},
    "sight_4_metro": {"en": "Metro Line 2 · Nyamiha station", "ru": "Линия 2 метро · станция Nyamiha (Немига)", "zh": "地铁2号线 · Nyamiha站（涅米加站）"},
    "sight_4_name": {"en": "Upper Town & Freedom Square", "ru": "Upper Town & Freedom Square (Верхний город и площадь Свободы)", "zh": "Upper Town & Freedom Square（上城区与自由广场）"},
    "sight_4_tag": {"en": "Old town walk", "ru": "Прогулка по старому городу", "zh": "老城漫步"},
    "sight_5_desc": {"en": "Twin eleven-storey towers in Stalinist Empire style, completed in 1953 to greet every traveller arriving by train. One tower carries the largest clock in Belarus — many visitors take their first Minsk photo right here.", "ru": "Два одиннадцатиэтажных дома-башни в стиле сталинского ампира, построенные в 1953 году, чтобы встречать каждого путешественника, прибывающего на поезде. На одной из башен — самые большие часы в Беларуси; многие делают здесь своё первое фото в Минске.", "zh": "两座十一层的斯大林帝国风格塔楼，建于1953年，迎接每一位乘火车抵达的旅客。其中一座塔楼上有白俄罗斯最大的时钟——许多游客的第一张明斯克照片就是在这里拍的。"},
    "sight_5_metro": {"en": "Metro Line 1 · Ploshcha Lenina station", "ru": "Линия 1 метро · станция Ploshcha Lenina (Площадь Ленина)", "zh": "地铁1号线 · Ploshcha Lenina站（列宁广场站）"},
    "sight_5_name": {"en": "Minsk Gate", "ru": "Minsk Gate (Минские ворота)", "zh": "Minsk Gate（明斯克之门）"},
    "sight_5_tag": {"en": "City landmark", "ru": "Символ города", "zh": "城市地标"},
    "sight_free": {"en": "Free entry", "ru": "Вход свободный", "zh": "免费入场"},
    "sight_price": {"en": "≈ {n} BYN entry", "ru": "≈ {n} BYN за вход", "zh": "门票约 {n} BYN"},
    "star_save": {"en": "☆ Save", "ru": "☆ Сохранить", "zh": "☆ 收藏"},
    "star_saved": {"en": "★ Saved", "ru": "★ Сохранено", "zh": "★ 已收藏"},
    "store_0_desc": {"en": "Minsk's biggest Chinese grocery: sauces, vinegar, chilli oil, hot pot bases, noodles, rice, tofu, snacks, tea and tableware. Chinese-speaking helpline and delivery available. Website: hogo.by.", "ru": "Самый большой китайский продуктовый магазин Минска: соусы, уксус, чили-масло, основы для хот-пота, лапша, рис, тофу, снеки, чай и посуда. Есть горячая линия на китайском языке и доставка. Сайт: hogo.by.", "zh": "明斯克最大的中国食品店：酱料、醋、辣椒油、火锅底料、面条、大米、豆腐、零食、茶叶和餐具。提供中文服务热线和送货服务。网站：hogo.by。"},
    "store_0_tag": {"en": "Biggest Chinese grocery", "ru": "Самый большой китайский продуктовый магазин", "zh": "最大的中国食品店"},
    "store_1_desc": {"en": "A Chinese grocery stall in the Komarovka covered market, plus bubble tea. Cards accepted, delivery available.", "ru": "Китайский продуктовый прилавок на крытом Комаровском рынке, плюс бабл-ти. Принимаются карты, есть доставка.", "zh": "位于科马罗夫卡室内市场的一家中国食品摊位，还卖珍珠奶茶。支持刷卡，提供送货服务。"},
    "store_1_tag": {"en": "Inside Komarovka market", "ru": "На Комаровском рынке", "zh": "位于科马罗夫卡市场内"},
    "store_2_desc": {"en": "A big stall at the Zhdanovichi market: instant noodles, snacks, rice, soy sauce, seasonings, flour and beans — often cheaper than in the city centre, in larger packs.", "ru": "Большой прилавок на рынке в Ждановичах: лапша быстрого приготовления, снеки, рис, соевый соус, приправы, мука и фасоль — часто дешевле, чем в центре города, и в больших упаковках.", "zh": "位于日达诺维奇市场的大摊位：方便面、零食、大米、酱油、调味料、面粉和豆类——通常比市中心便宜，而且是大包装。"},
    "store_2_tag": {"en": "Wholesale prices", "ru": "Оптовые цены", "zh": "批发价"},
    "store_3_desc": {"en": "The TikTok-famous hidden shop in a basement: look for the «Всё для кондитера» sign in the courtyard. Small, but full of Chinese snacks and everyday goods.", "ru": "Знаменитый по TikTok спрятанный магазин в подвале: ищите во дворе вывеску «Всё для кондитера». Маленький, но полный китайских снеков и товаров на каждый день.", "zh": "TikTok 上走红的隐藏地下室小店：在院子里找 «Всё для кондитера»（烘焙用品店）的招牌。店面不大，但中国零食和日用品一应俱全。"},
    "store_3_tag": {"en": "Hidden basement shop", "ru": "Спрятанный магазин в подвале", "zh": "隐藏的地下室小店"},
    "tip_0": {"en": "The metro has 3 lines covering the centre and is cheap; Line 1 runs under Independence Avenue, which makes it the easiest way to explore the main axis.", "ru": "В метро 3 линии, охватывающие центр, и проезд недорогой; линия 1 проходит под проспектом Независимости, поэтому это самый удобный способ осмотреть главную ось города.", "zh": "地铁有3条线路覆盖市中心，票价便宜；1号线沿独立大街地下运行，是游览城市主轴线最方便的方式。"},
    "tip_1": {"en": "The currency is the Belarusian ruble (BYN). Cards are widely accepted in malls, but keep some cash for small shops and museum tickets.", "ru": "Валюта — белорусский рубль (BYN). В торговых центрах карты принимают почти везде, но держите при себе наличные для маленьких магазинов и билетов в музеи.", "zh": "货币是白俄罗斯卢布（BYN）。商场里刷卡很普遍，但小商店和博物馆门票最好备些现金。"},
    "tip_2": {"en": "Plugs are type C / F, 220V — bring an adapter if your devices use a different plug.", "ru": "Розетки типа C / F, 220 В — возьмите переходник, если у ваших устройств другая вилка.", "zh": "插座是C型/F型，220伏——如果你的设备插头不同，记得带转换器。"},
    "tip_3": {"en": "May to September is the best time for walking; winters are long and cold, so dress warmly.", "ru": "С мая по сентябрь — лучшее время для прогулок; зимы долгие и холодные, одевайтесь тепло.", "zh": "5月到9月最适合步行游览；冬天漫长寒冷，记得穿暖和。"},
    "tip_4": {"en": "Russian is the everyday language; younger people speak some English. A couple of Russian phrases for directions go a long way.", "ru": "В повседневной жизни говорят по-русски; молодые люди немного говорят по-английски. Пара русских фраз для дороги очень выручает.", "zh": "日常生活中说俄语；年轻人会说一点英语。学几句问路的俄语很有用。"},
    "title_blog": {"en": "Blog — Minsk City Guide", "ru": "Блог — Путеводитель по Минску", "zh": "博客 — 明斯克城市指南"},
    "title_checklist": {"en": "Checklist: Before You Go — Minsk City Guide", "ru": "Чек-лист: перед поездкой — Путеводитель по Минску", "zh": "出行清单：出发前须知 — 明斯克城市指南"},
    "title_faq": {"en": "FAQ & Feedback — Minsk City Guide", "ru": "Вопросы и отзывы — Путеводитель по Минску", "zh": "常见问题与反馈 — 明斯克城市指南"},
    "title_foods-dishes": {"en": "Belarusian Classics on the Plate — Minsk City Guide", "ru": "Белорусская классика на тарелке — Путеводитель по Минску", "zh": "白俄罗斯经典菜肴 — 明斯克城市指南"},
    "title_foods-eating-out": {"en": "Eating Out in Minsk: Prices, Places & How to Order — Minsk City Guide", "ru": "Где поесть в Минске: цены, места и как заказать — Путеводитель по Минску", "zh": "明斯克外出就餐：价格、地点与点餐指南 — 明斯克城市指南"},
    "title_foods-guide": {"en": "What to Eat in Minsk: The Essential Guide — Minsk City Guide", "ru": "Что попробовать в Минске: главный гид — Путеводитель по Минску", "zh": "明斯克美食：精华指南 — 明斯克城市指南"},
    "title_index": {"en": "Minsk City Guide", "ru": "Путеводитель по Минску", "zh": "明斯克城市指南"},
    "title_sights-guide": {"en": "Best Places in Minsk: The Essential Guide — Minsk City Guide", "ru": "Лучшие места Минска: главный гид — Путеводитель по Минску", "zh": "明斯克必游景点：精华指南 — 明斯克城市指南"},
    "title_sights-landmarks": {"en": "Minsk's Great Landmarks in Detail — Minsk City Guide", "ru": "Главные достопримечательности Минска в деталях — Путеводитель по Минску", "zh": "明斯克著名地标详解 — 明斯克城市指南"},
    "title_sights-old-town": {"en": "Upper Town & Trinity Suburb: Minsk's Old Town Walk — Minsk City Guide", "ru": "Верхний город и Троицкое предместье: прогулка по старому Минску — Путеводитель по Минску", "zh": "上城区与三一郊区：明斯克老城漫步 — 明斯克城市指南"},
    "wb_americas_0": {"en": "Visa: Canadians can enter visa-free for up to 30 days when arriving by air; Brazilians for up to 90 days; Mexicans for up to 30 days by air. US passport holders are not covered by the visa-free schemes — apply for an e-visa (available since 2025) or a visa before you travel, and check the latest rules.", "ru": "Виза: канадцы могут въезжать без визы на срок до 30 дней при прибытии самолётом; бразильцы — до 90 дней; мексиканцы — до 30 дней при прибытии самолётом. На владельцев паспортов США безвизовый режим не распространяется — оформите электронную визу (доступна с 2025 года) или визу перед поездкой и проверьте актуальные правила.", "zh": "签证：加拿大公民乘飞机入境可免签停留最多30天；巴西公民最多90天；墨西哥公民乘飞机入境最多30天。美国护照持有者不享受免签政策——出行前请申请电子签证（自2025年起可办理）或普通签证，并确认最新规定。"},
    "wb_americas_1": {"en": "Getting here: fly via Istanbul, Dubai or another hub — there are no direct flights from North or South America. Allow extra time for connections.", "ru": "Как добраться: летите через Стамбул, Дубай или другой хаб — прямых рейсов из Северной и Южной Америки нет. Заложите дополнительное время на пересадки.", "zh": "交通：请经伊斯坦布尔、迪拜或其他枢纽转机——目前没有从北美或南美直飞的航班。请为转机预留充足时间。"},
    "wb_americas_2": {"en": "Money: the Belarusian ruble (BYN). Cards are widely accepted in malls and restaurants, but keep some BYN cash for small shops and markets — and tell your bank you are travelling so your card is not blocked.", "ru": "Деньги: белорусский рубль (BYN). В торговых центрах и ресторанах карты принимают почти везде, но для маленьких магазинов и рынков держите при себе наличные в BYN — и сообщите своему банку, что вы в поездке, чтобы карту не заблокировали.", "zh": "货币：白俄罗斯卢布（BYN）。商场和餐厅大多接受刷卡，但小商店和市场最好备些白卢布现金——并提前告知银行您在旅行，以免银行卡被冻结。"},
    "wb_americas_3": {"en": "Language: Russian is the everyday language; English is understood by younger people and in hotels. The home page has a Survival Kit with Russian phrases.", "ru": "Язык: здесь все говорят по-русски; молодёжь и сотрудники отелей понимают английский. На главной странице есть раздел «Набор выживания» с русскими фразами.", "zh": "语言：这里日常使用俄语，年轻人和酒店工作人员懂英语。首页有“生存锦囊”，里面有俄语常用语。"},
    "wb_americas_4": {"en": "Getting around: the metro has 3 lines, a ride costs 1.25 BYN. Emergency: police 102, ambulance 103, fire 101 — they work from any phone.", "ru": "Транспорт: в метро 3 линии, поездка стоит 1,25 BYN. Экстренные службы: полиция — 102, скорая помощь — 103, пожарная служба — 101. Номера работают с любого телефона.", "zh": "出行：地铁有3条线路，单程票价1.25白卢布。紧急电话：警察102，急救103，消防101——任何电话都能拨通。"},
    "wb_americas_5": {"en": "Time zone: Minsk is UTC+3 — 7–8 hours ahead of the US East Coast, so expect jet lag on day one.", "ru": "Часовой пояс: Минск — UTC+3, то есть на 7–8 часов впереди восточного побережья США, так что в первый день будьте готовы к джетлагу.", "zh": "时区：明斯克为UTC+3，比美国东海岸快7–8小时，第一天可能会有时差。"},
    "wb_americas_title": {"en": "🌎 Visiting from the Americas? Here's what to know", "ru": "🌎 Приехали из Америки? Вот что стоит знать", "zh": "🌎 从美洲来访？这些信息您需要了解"},
    "wb_asia_0": {"en": "Visa: Chinese passport holders can stay visa-free for up to 30 days per visit (90 days a year). Japanese, South Korean, Singaporean, Indonesian and Malaysian passport holders can enter visa-free for up to 30 days when arriving by air. Indians can enter visa-free by air only with a valid multiple-entry EU/Schengen visa that has already been used. Kazakhs and Uzbeks can stay visa-free for up to 90 days. Thais and Vietnamese — check whether you need a visa or an e-visa before you travel. Visa rules change — confirm the latest requirements.", "ru": "Виза: владельцы китайских паспортов могут находиться без визы до 30 дней за одну поездку (90 дней в году). Владельцы паспортов Японии, Южной Кореи, Сингапура, Индонезии и Малайзии могут въезжать без визы на срок до 30 дней при прибытии самолётом. Индийцы могут въезжать без визы самолётом только при наличии действующей многократной визы ЕС/шенгенской визы, которая уже использовалась. Казахи и узбеки могут находиться без визы до 90 дней. Тайцам и вьетнамцам следует перед поездкой проверить, нужна ли им виза или электронная виза. Визовые правила меняются — уточняйте актуальные требования.", "zh": "签证：中国护照持有者每次访问可免签停留最多30天（每年90天）。日本、韩国、新加坡、印度尼西亚和马来西亚护照持有者乘飞机入境可免签停留最多30天。印度公民仅在持有已使用过的有效多次往返欧盟/申根签证的情况下可乘飞机免签入境。哈萨克斯坦和乌兹别克斯坦公民可免签停留最多90天。泰国和越南公民——出行前请确认是否需要办理签证或电子签证。签证规定时有变化——请确认最新要求。"},
    "wb_asia_1": {"en": "Getting here: fly via Istanbul, Dubai or Beijing — check the latest routes before booking.", "ru": "Как добраться: летите через Стамбул, Дубай или Пекин — перед бронированием проверьте актуальные маршруты.", "zh": "交通：可经伊斯坦布尔、迪拜或北京转机——订票前请确认最新航线。"},
    "wb_asia_2": {"en": "Money: the Belarusian ruble (BYN). Cards are widely accepted, but keep some cash for small shops and markets. WeChat Pay and Alipay are almost never accepted — bring a Visa/Mastercard or cash in BYN.", "ru": "Деньги: белорусский рубль (BYN). Карты принимают почти везде, но для маленьких магазинов и рынков держите при себе наличные. WeChat Pay и Alipay почти нигде не принимают — возьмите карту Visa/Mastercard или наличные в BYN.", "zh": "货币：白俄罗斯卢布（BYN）。大多数地方都接受刷卡，但小商店和市场最好备些现金。微信支付和支付宝在明斯克几乎无法使用——请携带Visa/Mastercard银行卡或白卢布现金。"},
    "wb_asia_3": {"en": "Food: draniki (potato pancakes) suit most diets — ask whether they are fried with meat or lard. Borscht is often made with meat broth — ask for a meat-free version. Kolduny are meat-filled, usually pork.", "ru": "Еда: драники (картофельные оладьи) подходят почти всем — спросите, не жарят ли их с мясом или на сале. Борщ часто варят на мясном бульоне — попросите версию без мяса. Колдуны — с мясной начинкой, обычно свининой.", "zh": "饮食：土豆饼（draniki）适合大多数人——请先问清是否用肉或猪油煎制。罗宋汤通常用肉汤熬制——可以要求做无肉版本。肉馅饺子（kolduny）里面是肉馅，通常是猪肉。"},
    "wb_asia_4": {"en": "Language: Russian is the everyday language; English is understood by younger people. The home page has a Survival Kit with Russian phrases and a BYN ↔ CNY converter.", "ru": "Язык: здесь все говорят по-русски; молодёжь понимает английский. На главной странице есть раздел «Набор выживания» с русскими фразами и конвертер BYN ↔ CNY.", "zh": "语言：这里日常使用俄语，年轻人懂英语。首页有“生存锦囊”，里面有俄语常用语和白卢布↔人民币换算器。"},
    "wb_asia_5": {"en": "Getting around: the metro has 3 lines, a ride costs 1.25 BYN. Emergency: police 102, ambulance 103, fire 101.", "ru": "Транспорт: в метро 3 линии, поездка стоит 1,25 BYN. Экстренные службы: полиция — 102, скорая помощь — 103, пожарная служба — 101.", "zh": "出行：地铁有3条线路，单程票价1.25白卢布。紧急电话：警察102，急救103，消防101。"},
    "wb_asia_title": {"en": "🌏 Visiting from Asia? Here's what to know", "ru": "🌏 Приехали из Азии? Вот что стоит знать", "zh": "🌏 从亚洲来访？这些信息您需要了解"},
    "wb_china_0": {"en": "Hot water: ask <b>Горячая вода, пожалуйста</b> (Goryachaya voda, pozhalusta) — most restaurants and hotels will bring boiled water. Buy bottled water rather than drinking from the tap.", "ru": "Горячая вода: попросите <b>Горячая вода, пожалуйста</b> (Goryachaya voda, pozhalusta) — в большинстве ресторанов и отелей вам принесут кипячёную воду. Лучше покупайте бутилированную воду, а не пейте из-под крана.", "zh": "热水：可以说<b>Горячая вода, пожалуйста</b> (Goryachaya voda, pozhalusta)——大多数餐厅和酒店都会提供开水。请购买瓶装水，不要直接饮用自来水。"},
    "wb_china_1": {"en": "Chopsticks: ask <b>Можно палочки?</b> (Mozhno palochki?) — some restaurants have them; if not, a fork works fine.", "ru": "Палочки: спросите <b>Можно палочки?</b> (Mozhno palochki?) — в некоторых ресторанах они есть; если нет, вилка вполне подойдёт.", "zh": "筷子：可以问<b>Можно палочки?</b> (Mozhno palochki?)——有些餐厅提供筷子；如果没有，用叉子也很方便。"},
    "wb_china_2": {"en": "This guide already has a <b>Survival Kit for Chinese Visitors</b> below — Russian phrases, a BYN ↔ CNY converter and emergency numbers — and a list of Chinese grocery shops under <b>Where to Buy Chinese Food</b>.", "ru": "В этом путеводителе ниже уже есть <b>Набор выживания для гостей из Китая</b> — русские фразы, конвертер BYN ↔ CNY и экстренные номера, — а также список китайских продуктовых магазинов в разделе <b>Где купить китайские продукты</b>.", "zh": "本指南下方已有<b>中国游客生存锦囊</b>——包括俄语常用语、白卢布↔人民币换算器和紧急电话——以及<b>哪里可以买到中国食品</b>栏目下的中国食品店清单。"},
    "wb_china_3": {"en": "Hungry for a taste of home? Chinese restaurants in the centre: <b>Yangtze</b> (Ploshchad Svobody 8, 11:00–23:00), <b>Tan Chao</b> (Oktyabrskaya 19, 11:00–23:00), <b>Gu Xiang</b> (Yakuba Kolasa 37, 11:00–01:00).", "ru": "Соскучились по домашней еде? Китайские рестораны в центре: <b>Yangtze</b> (Ploshchad Svobody 8, 11:00–23:00), <b>Tan Chao</b> (Oktyabrskaya 19, 11:00–23:00), <b>Gu Xiang</b> (Yakuba Kolasa 37, 11:00–01:00).", "zh": "想吃家乡菜？市中心的中国餐厅：<b>Yangtze</b>（Ploshchad Svobody 8, 11:00–23:00）、<b>Tan Chao</b>（Oktyabrskaya 19, 11:00–23:00）、<b>Gu Xiang</b>（Yakuba Kolasa 37, 11:00–01:00）。"},
    "wb_china_4": {"en": "Payment: WeChat Pay and Alipay are almost never accepted in Minsk — bring a Visa/Mastercard or cash in BYN.", "ru": "Оплата: WeChat Pay и Alipay в Минске почти нигде не принимают — возьмите карту Visa/Mastercard или наличные в BYN.", "zh": "支付：微信支付和支付宝在明斯克几乎无法使用——请携带Visa/Mastercard银行卡或白卢布现金。"},
    "wb_china_5": {"en": "Visa: Chinese passport holders can stay visa-free for up to 30 days per visit (90 days a year). Bring a valid passport, a return ticket and proof of funds — and check the latest rules before you travel.", "ru": "Виза: владельцы китайских паспортов могут находиться без визы до 30 дней за одну поездку (90 дней в году). Возьмите действующий паспорт, обратный билет и подтверждение средств — и перед поездкой проверьте актуальные правила.", "zh": "签证：中国护照持有者每次访问可免签停留最多30天（每年90天）。请携带有效护照、返程机票和资金证明——出行前请确认最新规定。"},
    "wb_china_6": {"en": "Staying connected: buy a local SIM (A1, MTS or life:)) at the airport with your passport — cheap data beats roaming. Emergency numbers: police 102, ambulance 103, fire 101; the Chinese Embassy's 24-hour consular line is +375-29-6286868.", "ru": "Связь: купите местную SIM-карту (A1, MTS или life:)) в аэропорту по паспорту — дешёвый мобильный интернет выгоднее роуминга. Экстренные номера: полиция — 102, скорая помощь — 103, пожарная служба — 101; круглосуточная консульская линия посольства Китая: +375-29-6286868.", "zh": "通讯：凭护照在机场购买当地SIM卡（A1、MTS或life:)），便宜的流量套餐比漫游划算。紧急电话：警察102，急救103，消防101；中国大使馆24小时领事保护电话：+375-29-6286868。"},
    "wb_china_title": {"en": "🇨🇳 Visiting from China? A few things made for you", "ru": "🇨🇳 Приехали из Китая? Несколько советов специально для вас", "zh": "🇨🇳 从中国来访？这里有几条专为您准备的提示"},
    "wb_eastern-europe_0": {"en": "Visa: Russians travel freely under the Union State; Ukrainians can stay visa-free for up to 90 days; Poles, Lithuanians and Latvians for up to 90 days per entry; Estonians for up to 30 days per entry (90 days a year) — under the 38-country scheme, in force until 31 December 2027. Check the latest rules before you travel.", "ru": "Виза: россияне путешествуют свободно в рамках Союзного государства; украинцы могут находиться без визы до 90 дней; поляки, литовцы и латвийцы — до 90 дней за один въезд; эстонцы — до 30 дней за один въезд (90 дней в году) — по безвизовому режиму для граждан 38 стран, действующему до 31 декабря 2027 года. Перед поездкой проверьте актуальные правила.", "zh": "签证：俄罗斯公民可凭联盟国家协议自由往来；乌克兰公民可免签停留最多90天；波兰、立陶宛和拉脱维亚公民每次入境可免签停留最多90天；爱沙尼亚公民每次入境最多30天（每年90天）——适用38国免签政策，有效期至2027年12月31日。出行前请确认最新规定。"},
    "wb_eastern-europe_1": {"en": "Language: Russian is the everyday language here, so you will feel at home — street signs, menus and metro announcements are in Russian (and Belarusian).", "ru": "Язык: здесь все говорят по-русски, так что вы будете чувствовать себя как дома — уличные указатели, меню и объявления в метро на русском (и белорусском) языке.", "zh": "语言：这里日常使用俄语，您会感到宾至如归——路牌、菜单和地铁广播都是俄语（和白俄罗斯语）。"},
    "wb_eastern-europe_2": {"en": "Getting here: Minsk is a short hop from Moscow, Kyiv, Warsaw, Vilnius and Riga by train, bus or plane — check current border crossings before you go, as they open and close.", "ru": "Как добраться: из Москвы, Киева, Варшавы, Вильнюса и Риги до Минска рукой подать — на поезде, автобусе или самолёте. Перед поездкой проверьте актуальные пункты пересечения границы: они открываются и закрываются.", "zh": "交通：从莫斯科、基辅、华沙、维尔纽斯和里加乘火车、巴士或飞机很快就能到明斯克——出行前请确认最新的过境口岸，因为口岸会不时开放或关闭。"},
    "wb_eastern-europe_3": {"en": "Money: the Belarusian ruble (BYN) — cards are widely accepted, but keep some cash for small shops and markets. Prices are lower than in Poland or Lithuania.", "ru": "Деньги: белорусский рубль (BYN). Карты принимают почти везде, но для маленьких магазинов и рынков держите при себе наличные. Цены здесь ниже, чем в Польше или Литве.", "zh": "货币：白俄罗斯卢布（BYN）。大多数地方都接受刷卡，但小商店和市场最好备些现金。这里的物价比波兰或立陶宛便宜。"},
    "wb_eastern-europe_4": {"en": "Getting around: the metro has 3 lines, a ride costs 1.25 BYN, and Line 1 runs under Independence Avenue — the city's main axis.", "ru": "Транспорт: в метро 3 линии, поездка стоит 1,25 BYN, а 1-я линия проходит под проспектом Независимости — главной магистралью города.", "zh": "出行：地铁有3条线路，单程票价1.25白卢布，1号线沿独立大道运行——这是城市的主干道。"},
    "wb_eastern-europe_5": {"en": "Emergency: police 102, ambulance 103, fire 101 — they work from any phone, no SIM balance needed.", "ru": "Экстренные службы: полиция — 102, скорая помощь — 103, пожарная служба — 101. Номера работают с любого телефона, даже без денег на балансе SIM-карты.", "zh": "紧急电话：警察102，急救103，消防101——任何电话都能拨通，无需SIM卡余额。"},
    "wb_eastern-europe_title": {"en": "🇧🇾 Visiting from Eastern Europe? Welcome — you're almost home", "ru": "🇧🇾 Приехали из Восточной Европы? Добро пожаловать — вы почти дома", "zh": "🇧🇾 从东欧来访？欢迎——这里就像您的第二个家"},
    "wb_india_0": {"en": "Vegetarian food: draniki (potato pancakes) are vegetarian-friendly — ask them to confirm no meat or lard. Borscht is often made with meat broth — ask for a vegetarian version. Kolduny are meat-filled, so skip them.", "ru": "Вегетарианская еда: драники (картофельные оладьи) подходят вегетарианцам — попросите подтвердить, что в них нет мяса и сала. Борщ часто варят на мясном бульоне — попросите вегетарианскую версию. Колдуны — с мясной начинкой, так что пропустите их.", "zh": "素食：土豆饼（draniki）适合素食者——请确认其中不含肉和猪油。罗宋汤通常用肉汤熬制——可以要求做素食版本。肉馅饺子（kolduny）里面是肉馅，请跳过。"},
    "wb_india_1": {"en": "No beef worries here: beef is rarely in these dishes — kolduny are usually pork.", "ru": "О говядине не беспокойтесь: говядина в этих блюдах встречается редко — колдуны обычно со свининой.", "zh": "不用担心牛肉：这些菜里很少有牛肉——肉馅饺子（kolduny）通常是猪肉馅。"},
    "wb_india_2": {"en": "Spice: Belarusian food is very mild — “spicy” here means a little black pepper. If you like heat, bring your own chilli or ask for hot sauce.", "ru": "Острота: белорусская еда очень мягкая — «острое» здесь означает немного чёрного перца. Если любите острое, возьмите свой чили или попросите острый соус.", "zh": "辣度：白俄罗斯菜口味非常清淡——这里的“辣”只是一点黑胡椒。如果您喜欢吃辣，可以自带辣椒或向餐厅要辣酱。"},
    "wb_india_3": {"en": "Missing Indian food? <b>Taj</b> is a North Indian restaurant with a tandoor and vegetarian options (Romanovskaya Sloboda 26, 12:00–24:00, English menu available).", "ru": "Соскучились по индийской еде? <b>Taj</b> — ресторан северноиндийской кухни с тандыром и вегетарианскими блюдами (Romanovskaya Sloboda 26, 12:00–24:00, меню на английском языке).", "zh": "想念印度菜？<b>Taj</b>是一家北印度餐厅，有坦都里烤炉和素食菜品（Romanovskaya Sloboda 26, 12:00–24:00,提供英文菜单）。"},
    "wb_india_4": {"en": "Language: English is understood by younger people; Hindi is not spoken. A few Russian phrases help — the food pages list the ones you need to order.", "ru": "Язык: молодёжь понимает английский; на хинди здесь не говорят. Несколько русских фраз помогут — на страницах о еде есть нужные фразы для заказа.", "zh": "语言：年轻人懂英语；这里没人说印地语。会几句俄语会很有帮助——美食页面上有您点餐需要的常用语。"},
    "wb_india_5": {"en": "Visa: Indian passport holders can enter visa-free for up to 30 days only when arriving by air — and only with a valid multiple-entry EU/Schengen visa that has already been used. Otherwise apply for a visa or an e-visa before you travel, and check the latest rules.", "ru": "Виза: владельцы индийских паспортов могут въезжать без визы на срок до 30 дней только при прибытии самолётом — и только при наличии действующей многократной визы ЕС/шенгенской визы, которая уже использовалась. В противном случае оформите визу или электронную визу перед поездкой и проверьте актуальные правила.", "zh": "签证：印度护照持有者仅在乘飞机入境、且持有已使用过的有效多次往返欧盟/申根签证的情况下，可免签停留最多30天。否则请在出行前申请签证或电子签证，并确认最新规定。"},
    "wb_india_6": {"en": "Money: cards are widely accepted, but keep some BYN cash for small shops and markets. The metro costs 1.25 BYN a ride.", "ru": "Деньги: карты принимают почти везде, но для маленьких магазинов и рынков держите при себе наличные в BYN. Поездка в метро стоит 1,25 BYN.", "zh": "货币：大多数地方都接受刷卡，但小商店和市场最好备些白卢布现金。地铁单程票价1.25白卢布。"},
    "wb_india_title": {"en": "🇮🇳 Visiting from India? A few things made for you", "ru": "🇮🇳 Приехали из Индии? Несколько советов специально для вас", "zh": "🇮🇳 从印度来访？这里有几条专为您准备的提示"},
    "wb_middle-east_0": {"en": "Visa: Turkish passport holders can stay visa-free for up to 30 days. Citizens of Saudi Arabia and the UAE can enter visa-free for up to 30 days when arriving by air. Egyptians can enter visa-free by air only with a valid multiple-entry EU/Schengen visa that has already been used — otherwise apply for a visa or an e-visa first, and check the latest rules.", "ru": "Виза: владельцы турецких паспортов могут находиться без визы до 30 дней. Граждане Саудовской Аравии и ОАЭ могут въезжать без визы на срок до 30 дней при прибытии самолётом. Египтяне могут въезжать без визы самолётом только при наличии действующей многократной визы ЕС/шенгенской визы, которая уже использовалась, — в противном случае сначала оформите визу или электронную визу и проверьте актуальные правила.", "zh": "签证：土耳其护照持有者可免签停留最多30天。沙特阿拉伯和阿联酋公民乘飞机入境可免签停留最多30天。埃及公民仅在持有已使用过的有效多次往返欧盟/申根签证的情况下可乘飞机免签入境——否则请先申请签证或电子签证，并确认最新规定。"},
    "wb_middle-east_1": {"en": "Halal food: formal halal certification is rare in Minsk — Turkish doner shops and Central Asian restaurants are the reliable choice: Halal Doner (Griboyedova 30), Ramiz (Galleria Minsk, 6th floor), Iskender (Komsomolskaya 34).", "ru": "Халяльная еда: официальная халяльная сертификация в Минске встречается редко — надёжный выбор: турецкие донерные и рестораны Средней Азии: Halal Doner (Griboyedova 30), Ramiz (Galleria Minsk, 6-й этаж), Iskender (Komsomolskaya 34).", "zh": "清真食品：明斯克很少有正式的清真认证——可靠的选择是土耳其烤肉店和中亚餐厅：Halal Doner（Griboyedova 30）、Ramiz（Galleria Minsk 6楼）、Iskender（Komsomolskaya 34）。"},
    "wb_middle-east_2": {"en": "Prayer: Minsk Cathedral Mosque (29 Griboyedov St) is the city's main mosque, a short walk north of Maladzyozhnaya metro station.", "ru": "Молитва: Minsk Cathedral Mosque (29 Griboyedov St) — главная мечеть города, в нескольких минутах ходьбы к северу от станции метро «Молодёжная».", "zh": "礼拜：Minsk Cathedral Mosque（29 Griboyedov St）是市内主要的清真寺，位于青年站（Maladzyozhnaya）地铁站以北，步行即可到达。"},
    "wb_middle-east_3": {"en": "Getting here: direct flights from Istanbul and Dubai make Minsk an easy trip — check the latest routes before booking.", "ru": "Как добраться: прямые рейсы из Стамбула и Дубая делают поездку в Минск лёгкой — перед бронированием проверьте актуальные маршруты.", "zh": "交通：从伊斯坦布尔和迪拜有直飞航班，到明斯克非常方便——订票前请确认最新航线。"},
    "wb_middle-east_4": {"en": "Money: the Belarusian ruble (BYN). Cards are widely accepted, but keep some cash for small shops and markets.", "ru": "Деньги: белорусский рубль (BYN). Карты принимают почти везде, но для маленьких магазинов и рынков держите при себе наличные.", "zh": "货币：白俄罗斯卢布（BYN）。大多数地方都接受刷卡，但小商店和市场最好备些现金。"},
    "wb_middle-east_5": {"en": "Language & dress: Russian is the everyday language; English is understood by younger people. In Orthodox churches, dress modestly — women cover their heads inside — and ask before taking photos.", "ru": "Язык и одежда: здесь все говорят по-русски; молодёжь понимает английский. В православных храмах одевайтесь скромно — женщины внутри покрывают голову — и спрашивайте разрешения, прежде чем фотографировать.", "zh": "语言与着装：这里日常使用俄语，年轻人懂英语。在东正教教堂内请着装端庄——女性进入教堂需戴头巾——拍照前请先征得同意。"},
    "wb_middle-east_title": {"en": "🌍 Visiting from the Middle East? Here's what to know", "ru": "🌍 Приехали с Ближнего Востока? Вот что стоит знать", "zh": "🌍 从中东来访？这些信息您需要了解"},
    "wb_muslim_0": {"en": "Halal food: formal halal certification is rare in Minsk. The reliable options are Turkish doner shops and Central Asian restaurants — try <b>Halal Doner</b> (Griboyedova 30, 10:00–23:00), <b>Ramiz</b> (6th floor, Galleria Minsk, Pobediteley Ave 9, 11:00–23:00) or <b>Iskender</b> (Turkish, Komsomolskaya 34).", "ru": "Халяльная еда: официальная халяльная сертификация в Минске встречается редко. Надёжные варианты — турецкие донерные и рестораны Средней Азии: попробуйте <b>Halal Doner</b> (Griboyedova 30, 10:00–23:00), <b>Ramiz</b> (6-й этаж, Galleria Minsk, Pobediteley Ave 9, 11:00–23:00) или <b>Iskender</b> (Turkish, Komsomolskaya 34).", "zh": "清真食品：明斯克很少有正式的清真认证。可靠的选择是土耳其烤肉店和中亚餐厅——可以试试<b>Halal Doner</b>（Griboyedova 30, 10:00–23:00）、<b>Ramiz</b>（Galleria Minsk 6楼,Pobediteley Ave 9, 11:00–23:00）或<b>Iskender</b>（土耳其餐厅,Komsomolskaya 34）。"},
    "wb_muslim_1": {"en": "Ask before you order: <b>Это халяль?</b> (Eto halal'?) — Is this halal? <b>Здесь есть свинина?</b> (Zdes' yest' svinina?) — Is there pork in this?", "ru": "Спросите перед заказом: <b>Это халяль?</b> (Eto halal'?) <b>Здесь есть свинина?</b> (Zdes' yest' svinina?)", "zh": "点餐前先问：<b>Это халяль?</b> (Eto halal'?)——这是清真食品吗？<b>Здесь есть свинина?</b> (Zdes' yest' svinina?)——这道菜里有猪肉吗？"},
    "wb_muslim_2": {"en": "Prayer: <b>Minsk Cathedral Mosque</b> (29 Griboyedov St) is the city's main mosque, a short walk north of Maladzyozhnaya metro station.", "ru": "Молитва: <b>Minsk Cathedral Mosque</b> (29 Griboyedov St) — главная мечеть города, в нескольких минутах ходьбы к северу от станции метро «Молодёжная».", "zh": "礼拜：<b>Minsk Cathedral Mosque</b>（29 Griboyedov St）是市内主要的清真寺，位于青年站（Maladzyozhnaya）地铁站以北，步行即可到达。"},
    "wb_muslim_3": {"en": "The four local dishes: draniki (potato — usually fine, but ask — some cafés fry in lard or serve it with meat), borscht (often made with meat broth — ask for a meat-free version), kvass (a fermented drink with a little alcohol — many visitors skip it), kolduny (meat-filled, usually pork — skip unless a halal version is offered).", "ru": "Четыре местных блюда: драники (картофельные — обычно подходят, но спросите: в некоторых кафе их жарят на сале или подают с мясом), борщ (часто варят на мясном бульоне — попросите версию без мяса), квас (бродильный напиток с небольшим содержанием алкоголя — многие гости его пропускают), колдуны (с мясной начинкой, обычно свининой — пропустите, если не предложат халяльную версию).", "zh": "四道本地菜：土豆饼（draniki,通常没问题,但要先问——有些咖啡馆用猪油煎制或配肉上菜）、罗宋汤（通常用肉汤熬制——可以要求做无肉版本）、格瓦斯（一种发酵饮料，含少量酒精——很多游客会跳过）、肉馅饺子（kolduny,肉馅,通常是猪肉——除非有清真版本,否则请跳过）。"},
    "wb_muslim_4": {"en": "Alcohol is served in most restaurants and bars. In churches, dress modestly — women cover their heads inside Orthodox churches — and ask before taking photos.", "ru": "Алкоголь подают в большинстве ресторанов и баров. В храмах одевайтесь скромно — женщины внутри православных храмов покрывают голову — и спрашивайте разрешения, прежде чем фотографировать.", "zh": "大多数餐厅和酒吧都供应酒精饮品。在教堂内请着装端庄——女性进入东正教教堂需戴头巾——拍照前请先征得同意。"},
    "wb_muslim_5": {"en": "Money & payment: cards are widely accepted in malls and restaurants, but keep some BYN cash for small shops and markets. ATMs are easy to find in the centre.", "ru": "Деньги и оплата: карты принимают почти везде в торговых центрах и ресторанах, но для маленьких магазинов и рынков держите при себе наличные в BYN. Банкоматы легко найти в центре.", "zh": "货币与支付：商场和餐厅大多接受刷卡，但小商店和市场最好备些白卢布现金。市中心很容易找到ATM。"},
    "wb_muslim_6": {"en": "Getting around: the metro has 3 lines and a ride costs 1.25 BYN; Line 1 runs under Independence Avenue, the city's main axis. Emergency numbers: police 102, ambulance 103, fire 101.", "ru": "Транспорт: в метро 3 линии, поездка стоит 1,25 BYN; 1-я линия проходит под проспектом Независимости — главной магистралью города. Экстренные номера: полиция — 102, скорая помощь — 103, пожарная служба — 101.", "zh": "出行：地铁有3条线路，单程票价1.25白卢布；1号线沿独立大道运行——这是城市的主干道。紧急电话：警察102，急救103，消防101。"},
    "wb_muslim_title": {"en": "☪️ Visiting from a Muslim-majority country? Welcome — here's what to know", "ru": "☪️ Приехали из страны с мусульманским большинством? Добро пожаловать — вот что стоит знать", "zh": "☪️ 从穆斯林人口占多数的国家来访？欢迎——这些信息您需要了解"},
    "wb_western-europe_0": {"en": "Visa: citizens of 38 European states can enter visa-free for up to 30 days per entry (90 days in a calendar year) through any border crossing — road, rail or air. The scheme runs until 31 December 2027. Bring medical insurance with at least €10,000 cover, valid in Belarus — border guards can ask for it.", "ru": "Виза: граждане 38 европейских государств могут въезжать без визы на срок до 30 дней за один въезд (90 дней в календарном году) через любой пункт пропуска — автомобильный, железнодорожный или воздушный. Режим действует до 31 декабря 2027 года. Возьмите медицинскую страховку с покрытием не менее 10 000 евро, действительную в Беларуси, — пограничники могут её попросить.", "zh": "签证：38个欧洲国家的公民可免签入境，每次最多停留30天（一个日历年内累计90天），可经任何口岸入境——公路、铁路或航空。该政策有效期至2027年12月31日。请携带保额不低于1万欧元、在白俄罗斯有效的医疗保险——边检人员可能会查验。"},
    "wb_western-europe_1": {"en": "Register: if you stay more than 10 days, you must register your stay — your hotel usually does it for you; ask at check-in.", "ru": "Регистрация: если вы остаётесь дольше 10 дней, нужно зарегистрировать пребывание — обычно это делает отель; спросите об этом при заселении.", "zh": "登记：如果停留超过10天，需要办理居留登记——酒店通常会代办，入住时请咨询前台。"},
    "wb_western-europe_2": {"en": "Getting here: there are no direct flights from the EU or the UK, so most visitors connect via Istanbul or Dubai — check the latest routes before booking. Note the visa-free stay does not cover onward travel to Russia.", "ru": "Как добраться: прямых рейсов из ЕС и Великобритании нет, поэтому большинство гостей летит с пересадкой через Стамбул или Дубай — перед бронированием проверьте актуальные маршруты. Обратите внимание: безвизовый режим не распространяется на дальнейшую поездку в Россию.", "zh": "交通：目前没有从欧盟或英国直飞明斯克的航班，大多数游客经伊斯坦布尔或迪拜转机——订票前请确认最新航线。请注意：免签停留不适用于继续前往俄罗斯的行程。"},
    "wb_western-europe_3": {"en": "Money: the Belarusian ruble (BYN). Cards are widely accepted in malls and restaurants, but keep some cash for small shops and markets. Your bank may charge for foreign transactions — check before you travel.", "ru": "Деньги: белорусский рубль (BYN). В торговых центрах и ресторанах карты принимают почти везде, но для маленьких магазинов и рынков держите при себе наличные. Ваш банк может брать комиссию за операции за рубежом — уточните это перед поездкой.", "zh": "货币：白俄罗斯卢布（BYN）。商场和餐厅大多接受刷卡，但小商店和市场最好备些现金。您的银行可能会收取境外交易手续费——出行前请确认。"},
    "wb_western-europe_4": {"en": "Language: Russian is the everyday language; younger people speak some English. A few Russian phrases go a long way — the home page has a Survival Kit with the ones you need.", "ru": "Язык: здесь все говорят по-русски; молодёжь немного знает английский. Несколько русских фраз очень пригодятся — на главной странице есть раздел «Набор выживания» с нужными фразами.", "zh": "语言：这里日常使用俄语，年轻人会说一些英语。会几句俄语会很有帮助——首页有“生存锦囊”，里面有您需要的常用语。"},
    "wb_western-europe_5": {"en": "Getting around: the metro has 3 lines and costs 1.25 BYN a ride; buses, trams and trolleybuses 1.20 BYN. Emergency: police 102, ambulance 103, fire 101.", "ru": "Транспорт: в метро 3 линии, поездка стоит 1,25 BYN; автобус, трамвай и троллейбус — 1,20 BYN. Экстренные службы: полиция — 102, скорая помощь — 103, пожарная служба — 101.", "zh": "出行：地铁有3条线路，单程1.25白卢布；公交车、有轨电车和无轨电车1.20白卢布。紧急电话：警察102，急救103，消防101。"},
    "wb_western-europe_title": {"en": "🇪🇺 Visiting from Western Europe? Here's what to know", "ru": "🇪🇺 Приехали из Западной Европы? Вот что стоит знать", "zh": "🇪🇺 从西欧来访？这些信息您需要了解"},
}
# END I18N DICT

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
/* ---- Language picker (2026-12-11) ---- */
.lang-pick { display: flex; align-items: center; gap: 8px; font-size: 14px; padding: 6px 10px; white-space: nowrap; }
.lang-pick select { font-size: 14px; padding: 4px 8px; border: 1px solid var(--line); border-radius: 8px; background: #fff; }
.profile-box { display: none; background: #eef6f0; border: 1px solid #cfe4d4; border-radius: 14px; padding: 20px 22px; margin-top: 20px; }
.profile-box h3 { font-size: 17px; color: var(--navy); margin-bottom: 8px; }
.profile-box p { font-size: 14px; color: #3d4e5e; margin: 6px 0; }
.profile-box ul { margin: 6px 0 6px 20px; }
.profile-box li { font-size: 14px; color: #3d4e5e; margin: 4px 0; }
.food .fit { display: none; font-size: 12px; color: #3d4e5e; margin-top: 6px; }
"""


# 收藏功能：点星标收藏景点，数量实时显示，用 localStorage 记住选择。
# 文案走语言词典（window.__t），语言切换后由 applyLanguage 重调 refresh。
JS = """
const t = window.__t || function (k) { return k; };
const stars = document.querySelectorAll('.star');
const counter = document.getElementById('fav-count');
const saved = JSON.parse(localStorage.getItem('minsk-favs') || '[]');
function refresh() {
    const on = document.querySelectorAll('.star.on').length;
    if (counter) counter.textContent = on > 0
        ? t('fav_count', { n: on })
        : t('fav_hint');
}
stars.forEach(btn => {
    const key = btn.dataset.key;
    if (saved.includes(key)) btn.classList.add('on');
    btn.textContent = btn.classList.contains('on') ? t('star_saved') : t('star_save');
    btn.addEventListener('click', () => {
        btn.classList.toggle('on');
        btn.textContent = btn.classList.contains('on') ? t('star_saved') : t('star_save');
        const keys = [...document.querySelectorAll('.star.on')].map(b => b.dataset.key);
        localStorage.setItem('minsk-favs', JSON.stringify(keys));
        refresh();
    });
});
window.__refreshFavs = refresh;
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
    var t = window.__t || function (k) { return k; };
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
        out.innerHTML = t('planner_total', {
            s: sights, d: dishes, n: days,
            sc: sightCost.toFixed(2), fc: foodCost.toFixed(2), tc: transport.toFixed(2),
            total: total.toFixed(2), cny: (total * RATE).toFixed(0)
        });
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
    window.__calcPlan = calc;
    calc();
})();
"""

# 生存工具包：BYN ↔ CNY 双向换算 + 俄语常用语点按复制。
JS_KIT = """
(function () {
    var t = window.__t || function (k) { return k; };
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
                btn.textContent = t('copied');
                setTimeout(function () { btn.textContent = t('copy_btn'); }, 1200);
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
    var t = window.__t || function (k) { return k; };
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
        count.textContent = t('chk_count', { done: done, total: total })
            + (done === total && total > 0 ? t('chk_allset') : '');
        try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) {}
    }
    boxes.forEach(function (b) { b.addEventListener('change', update); });
    if (clearBtn) clearBtn.addEventListener('click', function () {
        boxes.forEach(function (b) { b.checked = false; });
        update();
        try { localStorage.removeItem(KEY); } catch (e) {}
    });
    window.__updateCheck = update;
    update();
})();
"""

# 反馈表：提交后存 localStorage（minsk-feedback），直接显示在本页下方。
# 静态站没有服务器，所以反馈只保存在访客自己的浏览器里。
JS_FEEDBACK = """
(function () {
    var t = window.__t || function (k) { return k; };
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
            var nm = it.name && it.name !== 'Anonymous' ? it.name : t('fb_anon');
            return '<div class="fb-item"><div class="fb-meta">' + esc(nm)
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
            name: name,
            rating: rating,
            message: message,
            date: new Date().toLocaleDateString(
                window.__lang === 'ru' ? 'ru-RU' : window.__lang === 'zh' ? 'zh-CN' : 'en-GB')
        });
        try { localStorage.setItem(KEY, JSON.stringify(items)); } catch (err) {}
        form.reset();
        render();
    });
    window.__renderFeedback = render;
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

# 语言切换（2026-12-11）：客户端词典路线，仿照 JS_PROFILE 的做法。
# ?lang= 参数也会存入 localStorage（2026-12-11 修复：之前只用参数不存，
# 点站内链接换页后语言就弹回英文）；下拉框选择同样存 localStorage。
# 词典嵌进每个页面；data-i18n 的元素换 textContent，data-i18n-html 的换
# innerHTML，data-i18n-ph 的换 placeholder。带 data-n 的元素把数字当作
# {n} 代入。切换是纯手动，不碰国家选择；动态文案（收藏、规划器、清单、
# 反馈）由各自脚本在切换后重渲染，见 window.__refreshFavs 等。
JS_I18N_TEMPLATE = """
(function () {
    var I18N = __I18N_JSON__;
    var LANG_KEY = 'minsk-language';
    var LANGS = ['en', 'ru', 'zh'];
    function paramLang() {
        var m = /[?&]lang=(en|ru|zh)(?:&|$)/.exec(location.search || '');
        return m ? m[1] : null;
    }
    function storedLang() {
        try {
            var s = localStorage.getItem(LANG_KEY);
            return LANGS.indexOf(s) !== -1 ? s : null;
        } catch (e) { return null; }
    }
    function storeLang(l) {
        try { localStorage.setItem(LANG_KEY, l); } catch (e) {}
    }
    function fmt(s, vars) {
        if (!vars) return s;
        for (var k in vars) s = s.split('{' + k + '}').join(String(vars[k]));
        return s;
    }
    function t(key, vars) {
        var lang = window.__lang || 'en';
        var e = I18N[key];
        var s = (e && (e[lang] || e.en)) || '';
        return fmt(s, vars);
    }
    window.__t = t;
    function applyLanguage(lang) {
        window.__lang = lang;
        document.documentElement.lang = lang;
        var els = document.querySelectorAll('[data-i18n]');
        for (var i = 0; i < els.length; i++) {
            var el = els[i];
            var vars = null;
            if (el.hasAttribute('data-n')) vars = { n: el.getAttribute('data-n') };
            el.textContent = t(el.getAttribute('data-i18n'), vars);
        }
        var htmls = document.querySelectorAll('[data-i18n-html]');
        for (var j = 0; j < htmls.length; j++) {
            var h = htmls[j];
            h.innerHTML = t(h.getAttribute('data-i18n-html'));
        }
        var phs = document.querySelectorAll('[data-i18n-ph]');
        for (var k = 0; k < phs.length; k++) {
            var p = phs[k];
            p.setAttribute('placeholder', t(p.getAttribute('data-i18n-ph')));
        }
        var sel = document.getElementById('lang-select');
        if (sel) sel.value = lang;
        if (window.__refreshFavs) window.__refreshFavs();
        if (window.__calcPlan) window.__calcPlan();
        if (window.__updateCheck) window.__updateCheck();
        if (window.__renderFeedback) window.__renderFeedback();
    }
    window.__applyLanguage = applyLanguage;
    var sel2 = document.getElementById('lang-select');
    if (sel2) {
        sel2.addEventListener('change', function () {
            var l = sel2.value;
            storeLang(l);
            applyLanguage(l);
        });
    }
    var p = paramLang();
    if (p) storeLang(p);
    applyLanguage(p || storedLang() || 'en');
})();
"""


def js_i18n_script() -> str:
    """语言切换脚本：把 I18N 词典嵌进页面。每个页面都最先加载它。"""
    return JS_I18N_TEMPLATE.replace(
        "__I18N_JSON__", json.dumps(I18N, ensure_ascii=False))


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
        f'<div class="fact"><b data-i18n="fact_{i}_value">{esc(value)}</b>'
        f'<span data-i18n="fact_{i}_label">{esc(label)}</span></div>'
        for i, (label, value) in enumerate(FACTS)
    )
    return f'<div class="facts">{cards}</div>'


def render_sights() -> str:
    """必去景点：每处景点一张卡片，带星标收藏按钮和门票价。"""
    cards = []
    for i, s in enumerate(SIGHTS):
        if s["price"] == 0:
            price = '<span data-i18n="sight_free">Free entry</span>'
        else:
            price = (f'<span data-i18n="sight_price" data-n="{s["price"]}">'
                     f"≈ {s['price']} BYN entry</span>")
        cards.append(
            f"""<article class="card">
      <span class="tag" data-i18n="sight_{i}_tag">{esc(s["tag"])}</span>
      <h3 data-i18n="sight_{i}_name">{esc(s["name"])}</h3>
      <div class="local">{esc(s["name_local"])}</div>
      <p data-i18n="sight_{i}_desc">{esc(s["desc"])}</p>
      <div class="metro">🚇 <span data-i18n="sight_{i}_metro">{esc(s["metro"])}</span></div>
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
            f'<span class="fit" data-{"region" if g in REGION_GROUPS else "profile"}="{g}" '
            f'data-i18n="fit_{i}_{g}">{esc(note)}</span>'
            for g, note in FOOD_FIT.get(i, {}).items()
        )
        cards.append(
            f'<div class="food"><b data-i18n="food_{i}_name">{esc(name)}</b> '
            f'<span class="price" data-i18n="food_price" data-n="{price}">≈ {price} BYN</span>'
            f'<p data-i18n="food_{i}_desc">{esc(desc)}</p>{fits}</div>'
        )
    return f'<div class="food-list">{"".join(cards)}</div>'


def render_itinerary() -> str:
    """三日行程：每天一行。"""
    rows = "".join(
        f'<div class="day"><b data-i18n="itin_{i}_day">{esc(day)}</b>'
        f'<span data-i18n="itin_{i}_plan">{esc(plan)}</span></div>'
        for i, (day, plan) in enumerate(ITINERARY)
    )
    return f'<div class="days">{rows}</div>'


def render_tips() -> str:
    """实用贴士：黄色提示框里的列表。"""
    items = "".join(f'<li data-i18n="tip_{i}">{esc(t)}</li>' for i, t in enumerate(TIPS))
    return f'<ul class="tips">{items}</ul>'


def render_planner() -> str:
    """行程规划器：勾选景点 / 美食 + 天数 / 每天乘车次数，算出总花费（BYN 与 CNY）。"""
    def _price_span(price):
        if price == 0:
            return '<span data-i18n="planner_free">Free</span>'
        return (f'<span data-i18n="food_price" data-n="{price}">'
                f"≈ {price} BYN</span>")

    sight_rows = "".join(
        f'<label class="pick"><input type="checkbox" data-kind="sight" data-price="{s["price"]}" value="sight-{i}">'
        f'<span class="p-name" data-i18n="sight_{i}_name">{esc(s["name"])}</span>'
        f'<span class="p-price">{_price_span(s["price"])}</span></label>'
        for i, s in enumerate(SIGHTS)
    )
    food_rows = "".join(
        f'<label class="pick"><input type="checkbox" data-kind="food" data-price="{price}" value="food-{i}">'
        f'<span class="p-name" data-i18n="food_{i}_name">{esc(name)}</span>'
        f'<span class="p-price" data-i18n="food_price" data-n="{price}">≈ {price} BYN</span></label>'
        for i, (name, _desc, price) in enumerate(FOODS)
    )
    return f"""<div class="planner">
      <h3 data-i18n="planner_h1">1 · Pick your sights</h3>
      {sight_rows}
      <h3 data-i18n="planner_h2">2 · Pick dishes to try</h3>
      {food_rows}
      <h3 data-i18n="planner_h3">3 · How long are you staying?</h3>
      <div class="plan-controls">
        <label><span data-i18n="planner_days_label">Days:</span> <select id="plan-days"><option value="1" data-i18n="planner_day_1">1 day</option><option value="2" data-i18n="planner_day_2">2 days</option><option value="3" selected data-i18n="planner_day_3">3 days</option></select></label>
        <label><span data-i18n="planner_rides_label">Metro rides per day:</span> <select id="plan-rides"><option value="0">0</option><option value="2">2</option><option value="4" selected>4</option><option value="6">6</option><option value="8">8</option></select></label>
      </div>
      <div class="plan-total" id="plan-total"></div>
      <p class="plan-note" data-i18n="planner_note">Prices are approximate (Nov 2026) — sights are mostly free, food is one serving each. Transport is charged at the metro fare of {METRO_FARE} BYN a ride (since 25 Nov 2026). CNY uses ≈ {EXCHANGE_RATE} CNY per BYN. Staying overnight? A hostel bed is ≈ 60 BYN/night, a mid-range hotel ≈ 150 BYN/night — add it to your total.</p>
      <button class="plan-clear" id="plan-clear" type="button" data-i18n="planner_clear">Clear my plan</button>
    </div>"""


def render_kit() -> str:
    """中国游客生存工具包：俄语常用语（点按复制）、汇率换算、交通票价、紧急电话。"""
    phrases = "".join(
        f'<div class="phrase"><span class="ru">{esc(ru)}</span><span class="lat">{esc(lat)}</span>'
        f'<span class="zh" data-i18n="phrase_mean_{i}">{esc(zh)}</span>'
        f'<button class="copy" type="button" data-copy="{esc(ru)}" data-i18n="copy_btn">Copy</button></div>'
        for i, (ru, lat, zh) in enumerate(PHRASES)
    )
    fares = "".join(
        f'<div class="fare-row"><span data-i18n="fare_{i}_label">{esc(label)}</span><b>{esc(price)}</b></div>'
        for i, (label, price) in enumerate(FARES)
    )
    emg = "".join(
        f'<div class="emg-row"><span><span data-i18n="emg_{i}_label">{esc(label)}</span>'
        + (f'<small data-i18n="emg_{i}_note">{esc(note)}</small>' if note else '')
        + f'</span><b>{esc(number)}</b></div>'
        for i, (label, number, note) in enumerate(EMERGENCY)
    )
    return f"""<div class="kit-grid">
      <div class="kit-box">
        <h3 data-i18n="kit_phrases_h">🗣️ Russian phrases — tap Copy</h3>
        {phrases}
        <p class="plan-note" data-i18n="kit_phrases_note">Read the middle column out loud — it is how the Russian sounds in Latin letters.</p>
      </div>
      <div class="kit-box">
        <h3 data-i18n="kit_conv_h">💱 BYN ↔ CNY converter</h3>
        <div class="conv"><input id="conv-byn" type="number" min="0" step="0.01" placeholder="BYN"><span class="eq">⇄</span><input id="conv-cny" type="number" min="0" step="0.01" placeholder="CNY"></div>
        <p class="plan-note" data-i18n="kit_conv_note">Rate ≈ {EXCHANGE_RATE} CNY per BYN (25 Nov 2026) — indicative only; bank and card rates differ.</p>
        <h3 data-i18n="kit_fares_h">🚇 Transport fares</h3>
        {fares}
        <p class="plan-note" data-i18n="kit_fares_note">Fares rose on 25 Nov 2026 — check locally, they change often. Buy metro tokens at station counters or tap a bank card at the turnstile.</p>
      </div>
      <div class="kit-box">
        <h3 data-i18n="kit_emg_h">🆘 Emergency numbers</h3>
        {emg}
        <p class="plan-note" data-i18n="kit_emg_note">102 / 103 / 101 work from any phone in Belarus, no SIM balance needed.</p>
      </div>
      <div class="kit-box">
        <h3 data-i18n="kit_know_h">🇨🇳 Good to know for Chinese visitors</h3>
        <p data-i18n="kit_know_p">WeChat Pay and Alipay are almost never accepted in Minsk — bring a Visa/Mastercard or cash in BYN. Russian is the everyday language; younger people speak some English. Plugs are type C / F, 220V. The Chinese Embassy's consular office is open Mon / Wed / Fri 09:00–11:30 at 67A Pobediteley Avenue.</p>
      </div>
    </div>"""


def render_chinese_food() -> str:
    """在哪买中国菜：四家中国食品店卡片 + 实用提醒。"""
    cards = []
    for i, s in enumerate(CHINESE_STORES):
        cards.append(
            f"""<article class="card">
      <span class="tag" data-i18n="store_{i}_tag">{esc(s["tag"])}</span>
      <h3>{esc(s["name"])}</h3>
      <div class="local">{esc(s["address"])}</div>
      <p data-i18n="store_{i}_desc">{esc(s["desc"])}</p>
      <div class="metro">🕙 {esc(s["hours"])}</div>
      <div class="metro">📞 {esc(s["phone"])}</div>
      <div class="metro">🚇 {esc(s["metro"])}</div>
    </article>"""
        )
    tips = "".join(f'<li data-i18n="cfood_tip_{i}">{esc(t)}</li>' for i, t in enumerate(CHINESE_FOOD_TIPS))
    return '<div class="cards">' + "".join(cards) + "</div>" + f'<ul class="tips" style="margin-top:16px">{tips}</ul>'


def render_faq() -> str:
    """FAQ：可折叠的问答（<details>）+ 反馈表（存 localStorage，本页显示）。"""
    items = "".join(
        f'<details><summary data-i18n="faq_q{i}">{esc(q)}</summary>'
        f'<p data-i18n="faq_a{i}">{esc(a)}</p></details>'
        for i, (q, a) in enumerate(FAQS)
    )
    return f"""<div class="faq">{items}</div>
    <form class="feedback-form" id="fb-form">
      <h3 data-i18n="fb_h">💬 Leave feedback</h3>
      <p class="lead" style="margin-bottom:0" data-i18n="fb_lead">Found a mistake, or have a tip of your own? Tell us — it helps the next visitor.</p>
      <label for="fb-name" data-i18n="fb_name_label">Your name (optional)</label>
      <input id="fb-name" type="text" maxlength="40" placeholder="Anonymous" data-i18n-ph="fb_name_ph">
      <label for="fb-rating" data-i18n="fb_rating_label">How was this guide?</label>
      <select id="fb-rating">
        <option value="5" selected data-i18n="fb_opt_5">★★★★★ — Excellent</option>
        <option value="4" data-i18n="fb_opt_4">★★★★☆ — Good</option>
        <option value="3" data-i18n="fb_opt_3">★★★☆☆ — OK</option>
        <option value="2" data-i18n="fb_opt_2">★★☆☆☆ — Could be better</option>
        <option value="1" data-i18n="fb_opt_1">★☆☆☆☆ — Not helpful</option>
      </select>
      <label for="fb-message" data-i18n="fb_msg_label">Your message</label>
      <textarea id="fb-message" maxlength="500" placeholder="Write your feedback here…" required data-i18n-ph="fb_msg_ph"></textarea>
      <button type="submit" data-i18n="fb_send">Send feedback</button>
      <p class="plan-note" data-i18n="fb_note">This is a static page with no server — your feedback is saved in this browser only and shown below.</p>
    </form>
    <div id="fb-list"></div>
    <p class="plan-note" id="fb-empty" data-i18n="fb_empty">No feedback yet — be the first to leave one!</p>"""


def render_checklist() -> str:
    """行前准备清单：五组勾选项 + 进度条，勾选存 localStorage。"""
    groups = []
    idx = 0
    for gi, (group, items) in enumerate(CHECKLIST):
        rows = []
        for item in items:
            idx += 1
            rows.append(
                f'<label class="check-item"><input type="checkbox" value="item-{idx}">'
                f'<span data-i18n="chk_item_{idx}">{esc(item)}</span></label>'
            )
        groups.append(
            f'<div class="check-group"><h3 data-i18n="chk_group_{gi}">{esc(group)}</h3>' + "".join(rows) + "</div>"
        )
    return f"""<div class="check-progress"><i id="check-bar"></i></div>
    <p class="check-count" id="check-count"></p>
    {''.join(groups)}
    <button class="plan-clear" id="check-clear" type="button" data-i18n="chk_clear">Clear my checklist</button>
    <p class="plan-note" data-i18n="chk_note">Ticked items are saved in this browser, so you can close the page and come back to your list.</p>"""


def render_blog() -> str:
    """博客：三篇游记短文，点 Read more 展开全文。正文目前只提供英文版。"""
    cards = []
    for i, post in enumerate(BLOG_POSTS):
        cards.append(
            f"""<article class="blog-card">
      <h3 data-i18n="blog_{i}_title">{esc(post["title"])}</h3>
      <div class="blog-date" data-i18n="blog_{i}_date">{esc(post["date"])}</div>
      <p class="blog-excerpt" data-i18n="blog_{i}_excerpt">{esc(post["excerpt"])}</p>
      <details><summary data-i18n="blog_readmore">Read more</summary>
      <p class="blog-body">{esc(post["body"])}</p>
      </details>
    </article>"""
        )
    return "".join(cards)


def render_group_boxes(data: dict, prefix: str, as_list: bool = True) -> str:
    """按组渲染访客内容块：键是地区代码时打 data-region，键是文化组代码时
    打 data-profile，JS 按所选国家映射到地区组 / 文化组再控制显隐。
    默认版没有块。as_list=False 时内容是段落（博客页用），否则是列表。
    标题和每行都打 data-i18n-html（内容里有 <b> 等标签），key 由 prefix
    + 组名拼出来，如 wb_china_0。"""
    boxes = []
    for group, (title, lines) in data.items():
        attr = "region" if group in REGION_GROUPS else "profile"
        if as_list:
            inner = "<ul>" + "".join(
                f'<li data-i18n-html="{prefix}_{group}_{j}">{line}</li>'
                for j, line in enumerate(lines)
            ) + "</ul>"
        else:
            inner = "".join(
                f'<p data-i18n-html="{prefix}_{group}_{j}">{line}</p>'
                for j, line in enumerate(lines)
            )
        boxes.append(
            f'<div class="profile-box" data-{attr}="{group}">'
            f'<h3 data-i18n-html="{prefix}_{group}_title">{title}</h3>{inner}</div>'
        )
    return "".join(boxes)


def render_profile_welcome() -> str:
    """首页访客提示框：地区组框 + 文化组框（放在 <main> 最前面）。"""
    return render_group_boxes(WELCOME_BOXES, "wb")


def render_profile_food() -> str:
    """美食三页的档案内容块：地区组 + 文化组，能吃什么 / 避开什么 + 点餐提示（放在正文后面）。"""
    return render_group_boxes(FOOD_BOXES, "pfood")


def render_profile_sights() -> str:
    """景点三页的档案内容块：地区组 + 文化组提示（放在正文后面）。"""
    return render_group_boxes(SIGHTS_BOXES, "psight")


def profile_top(page: str) -> str:
    """页面顶部的档案块：首页是欢迎框；清单页是“出发前按你的地区准备”；
    博客页是每组一段访客提示。其余页面没有。"""
    if page == "index":
        return render_profile_welcome()
    if page == "checklist":
        return render_group_boxes(CHECKLIST_BOXES, "pchk")
    if page == "blog":
        return render_group_boxes(BLOG_BOXES, "pblog", as_list=False)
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

def _page_h2_key(href: str) -> str:
    """由页面文件名推导它在词典里的 h2 key，如 sights-guide.html -> sec_sights-guide_h2。"""
    return "sec_" + href[:-5] + "_h2"


def render_pyramid_up(href: str, title: str, label: str, label_key: str) -> str:
    """支撑文章底部的上行链接盒：链回上一级（基石或第二级），不链向另一个金字塔。"""
    return (
        f'<div class="pyramid"><b data-i18n="{label_key}">{label}</b><br>'
        f'<span data-i18n="pyr_up_back">back to</span> '
        f'<a href="{href}" data-i18n="{_page_h2_key(href)}">{esc(title)}</a>.</div>'
    )


def render_crumb(levels) -> str:
    """金字塔面包屑：levels 是 [(链接或 None, 标题, key), ...]，最后一级是当前页。"""
    parts = []
    for href, title, key in levels:
        if href:
            parts.append(f'<a href="{href}" data-i18n="{key}">{esc(title)}</a>')
        else:
            parts.append(f'<span data-i18n="{key}">{esc(title)}</span>')
    return '<p class="crumb">' + " &rsaquo; ".join(parts) + "</p>"


def render_pyramid_down(items) -> str:
    """基石文章底部的链接盒：链向本主题的两篇支撑文章。items 是 (链接, 标题, 说明, 说明 key)。"""
    links = "".join(
        f'<li><a href="{href}" data-i18n="{_page_h2_key(href)}">{esc(title)}</a> — '
        f'<span data-i18n="{note_key}">{esc(note)}</span></li>'
        for href, title, note, note_key in items
    )
    return (
        f'<div class="pyramid"><b data-i18n="pyr_down">Go deeper &darr;</b>'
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
         "the old town, street by street — level 2, then the landmarks in detail at level 3",
         "pyr_down_note_sights"),
    ])


def render_sights_old_town() -> str:
    """景点金字塔的支撑文章 1：更具体（more precise）—— 老城区步行路线。"""
    return '<div class="article">' + render_crumb([("sights-guide.html", "Best Places in Minsk: The Essential Guide", "sec_sights-guide_h2"), (None, "Upper Town & Trinity Suburb: Minsk's Old Town Walk", "sec_sights-old-town_h2")]) + """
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
         "the great squares and the library, up close — level 3",
         "pyr_down_note_landmarks"),
    ]) + render_pyramid_up("sights-guide.html", "Best Places in Minsk: The Essential Guide", "&uarr; Back to the cornerstone", "pyr_up_corner")


def render_sights_landmarks() -> str:
    """景点金字塔的支撑文章 2：详细（detailed）—— 三处大地标 + 火车站门户。"""
    return '<div class="article">' + render_crumb([("sights-guide.html", "Best Places in Minsk: The Essential Guide", "sec_sights-guide_h2"), ("sights-old-town.html", "Upper Town & Trinity Suburb: Minsk's Old Town Walk", "sec_sights-old-town_h2"), (None, "Minsk's Great Landmarks in Detail", "sec_sights-landmarks_h2")]) + """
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
    </div>""" + render_pyramid_up("sights-old-town.html", "Upper Town & Trinity Suburb: Minsk's Old Town Walk", "&uarr; Back one level", "pyr_up_level")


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
         "the three dishes, up close — level 2, then the practical detail at level 3",
         "pyr_down_note_dishes"),
    ])


def render_foods_dishes() -> str:
    """美食金字塔的支撑文章 1：更具体（more precise）—— 三道主菜 + 饮品，逐个细说。"""
    return '<div class="article">' + render_crumb([("foods-guide.html", "What to Eat in Minsk: The Essential Guide", "sec_foods-guide_h2"), (None, "Belarusian Classics on the Plate", "sec_foods-dishes_h2")]) + """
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
         "the practical detail — level 3", "pyr_down_note_eating"),
    ]) + render_pyramid_up("foods-guide.html", "What to Eat in Minsk: The Essential Guide", "&uarr; Back to the cornerstone", "pyr_up_corner")


def render_foods_eating_out() -> str:
    """美食金字塔的支撑文章 2：详细（detailed）—— 价格、地点、点餐用语、付款。"""
    return '<div class="article">' + render_crumb([("foods-guide.html", "What to Eat in Minsk: The Essential Guide", "sec_foods-guide_h2"), ("foods-dishes.html", "Belarusian Classics on the Plate", "sec_foods-dishes_h2"), (None, "Eating Out in Minsk: Prices, Places & How to Order", "sec_foods-eating-out_h2")]) + """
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
    </div>""" + render_pyramid_up("foods-dishes.html", "Belarusian Classics on the Plate", "&uarr; Back one level", "pyr_up_level")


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
        links.append(f'<a href="{href}" data-i18n="nav_sec_{anchor}">{label}</a>')
    for page, label in NAV_PAGES:
        cls = ' class="active"' if page == current else ""
        links.append(f'<a href="{page}.html"{cls} data-i18n="nav_page_{page}">{label}</a>')
    groups = []
    for region, countries in COUNTRY_OPTIONS:
        label = REGION_GROUPS[region][0]
        opts = "".join(
            f'<option value="{code}">{esc(name)} ({code})</option>'
            for code, name in countries
        )
        groups.append(f'<optgroup label="{esc(label)}">{opts}</optgroup>')
    picker = (
        '<label class="visitor-pick"><span data-i18n="nav_where">🌍 Where are you from?</span> '
        '<select id="visitor-profile">'
        '<option value="default" data-i18n="nav_default_option">Europe / elsewhere (default)</option>'
        + "".join(groups)
        + "</select>"
        '<span class="visitor-badge" id="visitor-badge">默认版 · Europe / elsewhere</span></label>'
    )
    lang_picker = (
        '<label class="lang-pick">🌐 Language / Язык / 语言 '
        '<select id="lang-select">'
        '<option value="en">English</option>'
        '<option value="ru">Русский</option>'
        '<option value="zh">中文</option>'
        "</select></label>"
    )
    return "<nav>\n  " + "\n  ".join(links) + "\n  " + picker + "\n  " + lang_picker + "\n</nav>"


def build_page(page: str = "index") -> str:
    """组装一个完整 HTML 页面：index 为首页，faq / checklist / blog 各为独立页面。"""
    meta = PAGE_META[page]
    sections = INDEX_SECTIONS if page == "index" else [SUB_SECTIONS[page]]
    parts = []
    for sid, h2, lead, fn in sections:
        key = page if page != "index" else sid
        lead_attr = "data-i18n-html" if "<" in lead else "data-i18n"
        parts.append(
            f'  <section id="{sid}">\n    <h2 data-i18n="sec_{key}_h2">{h2}</h2>\n'
            f'    <p class="lead" {lead_attr}="sec_{key}_lead">{lead}</p>\n    {fn()}\n  </section>\n'
        )
    body = "".join(parts)
    scripts = "\n".join(
        f"<script>{js}</script>" for js in [js_i18n_script()] + meta["scripts"]
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title data-i18n="title_{page}">{esc(meta["title"])}</title>
<meta name="description" content="{esc(meta["description"])}">
{METRIKA_SNIPPET}
<style>{CSS}</style>
</head>
<body>
<header class="hero">
  <div class="kicker">MINSK · BELARUS</div>
  <h1>Minsk City Guide</h1>
  <div class="tagline" data-i18n="hero_tagline">{esc(CITY["tagline"])}</div>
  <p class="intro" data-i18n="hero_intro">{esc(CITY["intro"])}</p>
</header>
{render_nav(page)}
<main>
{profile_top(page)}{body}{profile_bottom(page)}</main>
<footer>
  {esc(CITY["name_zh"])} · <span data-i18n="footer_text">Minsk City Guide — a short Minsk guide generated by the Python script generate.py. Edit the data in the script and run it again to update the page.</span>
  <p class="counter"><span data-i18n="footer_visits">Visits from this browser:</span> <span id="visit-count">…</span></p>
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
