# -*- coding: utf-8 -*-
"""Единая база источников ВКР (ГОСТ Р 7.0.100–2018).
group: 1 – нормативные правовые акты и официальные документы (порядок по юридической силе задан вручную);
       2 – монографии, учебники; 3 – периодические издания; 4 – иностранные источники; 5 – интернет-ресурсы.
Внутри групп 2–5 – алфавитный порядок (сортируется автоматически).
"""
D = "29.11.2026"  # дата обращения

SOURCES = [
    # ---------------- 1. Нормативные правовые акты и официальные документы ----------------
    dict(key="bk", group=1, order=1, text="Бюджетный кодекс Российской Федерации : федеральный закон от 31.07.1998 № 145-ФЗ (с изм. и доп.). – Доступ из справ.-правовой системы «КонсультантПлюс». – Текст : электронный."),
    dict(key="nk", group=1, order=2, text="Налоговый кодекс Российской Федерации (часть вторая) : федеральный закон от 05.08.2000 № 117-ФЗ (с изм. и доп.). – Доступ из справ.-правовой системы «КонсультантПлюс». – Текст : электронный."),
    dict(key="fzbudget", group=1, order=3, text=f"О федеральном бюджете на 2027 год и на плановый период 2028 и 2029 годов : проект федерального закона : принят Государственной Думой Федерального Собрания Российской Федерации в третьем чтении 24.11.2026. – URL: https://sozd.duma.gov.ru (дата обращения: {D}). – Текст : электронный."),
    dict(key="es2050", group=1, order=4, text="Об утверждении Энергетической стратегии Российской Федерации на период до 2050 года : распоряжение Правительства Российской Федерации от 12.04.2025 № 908-р. – Доступ из справ.-правовой системы «КонсультантПлюс». – Текст : электронный."),
    dict(key="prognoz", group=1, order=5, text=f"Прогноз социально-экономического развития Российской Федерации на 2027 год и на плановый период 2028 и 2029 годов / Министерство экономического развития Российской Федерации. – Москва, 2026. – URL: https://www.economy.gov.ru (дата обращения: {D}). – Текст : электронный."),
    dict(key="az2030", group=1, order=6, text=f"Азербайджан – 2030: Национальные приоритеты социально-экономического развития : утверждены Распоряжением Президента Азербайджанской Республики от 02.02.2021. – URL: https://president.az (дата обращения: {D}). – Текст : электронный."),
    dict(key="azstrat", group=1, order=7, text=f"Стратегия социально-экономического развития Азербайджанской Республики на 2022–2026 годы : утверждена Распоряжением Президента Азербайджанской Республики от 22.07.2022. – URL: https://president.az (дата обращения: {D}). – Текст : электронный."),
    dict(key="azbudget", group=1, order=8, text=f"О государственном бюджете Азербайджанской Республики на 2027 год : проект закона Азербайджанской Республики / Министерство финансов Азербайджанской Республики. – Баку, 2026. – URL: https://www.maliyye.gov.az (дата обращения: {D}). – Текст : электронный."),
    dict(key="moscowdecl", group=1, order=9, text=f"Московская декларация восьмого саммита глав государств и правительств стран – участниц Форума стран – экспортёров газа (Москва, 27 октября 2026 г.) // Президент России : официальный сайт. – URL: http://kremlin.ru/supplement/6573 (дата обращения: {D}). – Текст : электронный."),

    # ---------------- 2. Монографии, учебники ----------------
    dict(key="linnik", group=2, text="Международный нефтегазовый бизнес : учебник / Ю. Н. Линник [и др.]. – Москва : ИНФРА-М, 2023. – 232 с. – ISBN 978-5-16-015208-0. – Текст : непосредственный."),
    dict(key="slepov", group=2, text="Ценообразование : учебник / под ред. В. А. Слепова. – 3-е изд. – Москва : Магистр : ИНФРА-М, 2024. – 304 с. – Текст : непосредственный."),
    dict(key="msu", group=2, text="Эволюция системы ценообразования на мировом энергетическом рынке: экономические последствия для России : монография / под ред. О. И. Маликовой, Е. С. Орловой. – Москва : Экономический факультет МГУ имени М. В. Ломоносова, 2017. – 432 с. – ISBN 978-5-906783-84-4. – Текст : непосредственный."),
    dict(key="eliseeva", group=2, text="Эконометрика : учебник для вузов / под ред. И. И. Елисеевой. – Москва : Юрайт, 2024. – (Высшее образование). – Текст : электронный // Образовательная платформа Юрайт. – URL: https://urait.ru (дата обращения: 29.11.2026). [год издания и объём сверить по ЭБС]"),

    # ---------------- 3. Периодические издания ----------------
    dict(key="abramova", group=3, text="Абрамова, А. Т. Нефтетрейдинг как элемент трансформации бизнес-моделей российских нефтегазовых компаний в условиях внешнеторговых ограничений / А. Т. Абрамова // Экономика, предпринимательство и право. – 2025. – Т. 15, № 5. – С. 3239–3254. – DOI 10.18334/epp.15.5.123065. – Текст : электронный."),
    dict(key="belog2025", group=3, text="Белогорьев, А. М. Мировой рынок СПГ на пороге избытка предложения / А. М. Белогорьев // Энергетическая политика. – 2025. – № 7 (210). – С. 10 и след. – DOI 10.46920/2409-5516_2025_07210_10. – Текст : электронный. [диапазон страниц уточнить по eLibrary]"),
    dict(key="belog2023", group=3, text="Белогорьев, А. М. Перспективы экспорта российского газа / А. М. Белогорьев // Энергетическая политика. – 2023. – № 11 (190). – С. 42–55. – Текст : электронный."),
    dict(key="enikeev", group=3, text="Еникеев, Ш. М. Глобальный энергетический порядок-2040: контуры возникающей системы / Ш. М. Еникеев // Россия в глобальной политике. – 2026. – Т. 24, № 4. – С. 132–163. – DOI 10.31278/1810-6439-2026-24-4-132-163. – Текст : электронный."),
    dict(key="komlev", group=3, text=f"Комлев, С. Л. Трансформация механизмов ценообразования на природный газ: перспективы возвращения к стационарности / С. Л. Комлев, Д. Чапайкин // Энергетическая политика. – 2023. – URL: https://cyberleninka.ru/article/n/transformatsiya-mehanizmov-tsenoobrazovaniya-na-prirodnyy-gaz-perspektivy-vozvrascheniya-k-statsionarnosti (дата обращения: {D}). – Текст : электронный."),
    dict(key="lushnikov", group=3, text=f"Лушников, И. С. Как формируются цены на нефть: Brent vs Urals / И. С. Лушников // Вектор экономики. – 2026. – № 4. – URL: https://vectoreconomy.ru/images/publications/2026/4/worldeconomy/Lushnikov.pdf (дата обращения: {D}). – Текст : электронный."),
    dict(key="obraztsov", group=3, text="Образцов, С. Комплексная модель прогнозирования цены нефти Brent / С. Образцов // Энергетическая политика. – 2024. – № 3 (194). – С. 16 и след. – DOI 10.46920/2409-5516_2024_3194_16. – Текст : электронный. [диапазон страниц уточнить по eLibrary]"),
    dict(key="chugaeva", group=3, text="Чугаева, Ю. А. Формирование набора эталонных сортов нефти как инструмент структурной перестройки нефтетрейдинговой системы / Ю. А. Чугаева // Экономические науки. – 2026. – № 6 (259). – С. 52 и след. – DOI 10.14451/1.259.52. – Текст : электронный. [диапазон страниц уточнить по eLibrary]"),
    dict(key="shprygov", group=3, text="Шпрыгов, Ю. Ю. Условия, необходимые для появления в России ценового хаба СПГ / Ю. Ю. Шпрыгов // Теоретическая и прикладная экономика. – 2024. – № 3. – С. 1–17. – DOI 10.25136/2409-8647.2024.3.29681. – Текст : электронный."),

    # ---------------- 4. Иностранные источники ----------------
    dict(key="allianz", group=4, text=f"Allianz Research. Energy markets update / Allianz SE. – 16.09.2026. – URL: https://www.allianz.com/en/economic_research.html (accessed: {D}). – Text : electronic."),
    dict(key="babina", group=4, text=f"Babina, T. Assessing the Impact of International Sanctions on Russian Oil Exports / T. Babina, B. Hilgenstock, O. Itskhoki, M. Mironov, E. Ribakova. – SSRN Working Paper, 2023. – URL: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4366337 (accessed: {D}). – Text : electronic."),
    dict(key="reg833", group=4, text=f"Council Regulation (EU) No 833/2014 of 31 July 2014 concerning restrictive measures in view of Russia's actions destabilising the situation in Ukraine (consolidated version) // EUR-Lex. – URL: https://eur-lex.europa.eu/eli/reg/2014/833/oj (accessed: {D}). – Text : electronic."),
    dict(key="ei", group=4, text=f"Energy Institute. Statistical Review of World Energy 2026. – 75th ed. – London : Energy Institute, 2026. – URL: https://www.energyinst.org/statistical-review (accessed: {D}). – Text : electronic."),
    dict(key="ec", group=4, text=f"European Commission. REPowerEU: phasing out Russian energy imports. – URL: https://energy.ec.europa.eu/strategy/repowereu-phase-out-russian-energy-imports_en (accessed: {D}). – Text : electronic."),
    dict(key="fattouh", group=4, text="Fattouh, B. An Anatomy of the Crude Oil Pricing System / B. Fattouh. – Oxford : Oxford Institute for Energy Studies, 2011. – (OIES Working Paper ; WPM 40). – Text : electronic."),
    dict(key="gecf", group=4, text=f"Gas Exporting Countries Forum. Global Gas Outlook 2055 : 2025 Edition (10th ed.). – Doha : GECF, 2026. – URL: https://www.gecf.org/Portals/0/xBlog/uploads/2026/4/8/2025EditionoftheGGO2055.pdf (accessed: {D}). – Text : electronic."),
    dict(key="gecfsite", group=4, text=f"Gas Exporting Countries Forum : official website. – URL: https://www.gecf.org (accessed: {D}). – Text : electronic."),
    dict(key="hamilton", group=4, text="Hamilton, J. D. Causes and Consequences of the Oil Shock of 2007–08 / J. D. Hamilton // Brookings Papers on Economic Activity. – 2009. – Spring. – P. 215–261. – Text : direct."),
    dict(key="humb1", group=4, text="Humbatova, S. I. The Impact of Azerbaijan's Oil Strategy on Economic Growth: Analysis and Diagnosis / S. I. Humbatova [et al.] // International Journal of Energy Economics and Policy. – 2023. – Vol. 13, No. 2. – P. 181–193. – DOI 10.32479/ijeep.13991. – Text : electronic."),
    dict(key="humb2", group=4, text=f"Humbatova, S. I. The Impact of Oil Prices on State Budget Income and Expenses: Case of Azerbaijan / S. I. Humbatova // International Journal of Energy Economics and Policy. – 2023. – Vol. 13, No. 1. – URL: https://www.econjournals.com/index.php/ijeep (accessed: {D}). – Text : electronic."),
    dict(key="humb3", group=4, text="Humbatova, S. I. Analysis of the Main Social Macroeconomic Indicators of the Population During the Oil Boom in Azerbaijan / S. I. Humbatova, N. Q. Hajiyev // International Journal of Energy Economics and Policy. – 2024. – Vol. 14, No. 2. – P. 135–149. – DOI 10.32479/ijeep.15395. – Text : electronic."),
    dict(key="icis", group=4, text=f"ICIS. Turkish energy companies raising share of hub indexation. – 03.09.2021. – URL: https://www.icis.com/explore/resources/news/2021/09/03/10681644/turkish-energy-companies-raising-share-of-hub-indexation/ (accessed: {D}). – Text : electronic."),
    dict(key="igu", group=4, text=f"International Gas Union. Wholesale Gas Price Survey : 2026 Edition. – IGU, 2026. – URL: https://www.datocms-assets.com/146580/1779800268-igu_wgps2026.pdf (accessed: {D}). – Text : electronic."),
    dict(key="kilian", group=4, text="Kilian, L. Not All Oil Price Shocks Are Alike: Disentangling Demand and Supply Shocks in the Crude Oil Market / L. Kilian // American Economic Review. – 2009. – Vol. 99, No. 3. – P. 1053–1069. – Text : direct."),
    dict(key="kpler", group=4, text=f"Kpler. Strait of Hormuz crisis: implications for LNG flows and TTF prices [Blog]. – 2026. – URL: https://www.kpler.com/blog (accessed: {D}). – Text : electronic. [заглавие сверить]"),
    dict(key="opec", group=4, text=f"OPEC. World Oil Outlook 2050 (WOO 2026). – 20th ed. – Vienna : Organization of the Petroleum Exporting Countries, 2026. – URL: https://www.opec.org/pr-detail/606-15-june-2026.html (accessed: {D}). – Text : electronic."),
    dict(key="opecsite", group=4, text=f"OPEC. Declaration of Cooperation (OPEC+) : official website of the Organization of the Petroleum Exporting Countries. – URL: https://www.opec.org (accessed: {D}). – Text : electronic."),
    dict(key="reg261", group=4, text=f"Regulation (EU) 2026/261 of the European Parliament and of the Council of 26 January 2026 on phasing out Russian natural gas imports // Official Journal of the European Union. – 02.02.2026. – URL: https://eur-lex.europa.eu (accessed: {D}). – Text : electronic. [полное заглавие сверить по EUR-Lex]"),
    dict(key="stern", group=4, text="Stern, J. The Pricing of Internationally Traded Gas / ed. by J. Stern. – Oxford : Oxford University Press for the Oxford Institute for Energy Studies, 2012. – 532 p. – Text : direct."),
    dict(key="eia", group=4, text=f"U.S. Energy Information Administration. Europe Brent Spot Price FOB (Dollars per Barrel), monthly. – URL: https://www.eia.gov/dnav/pet/hist/LeafHandler.ashx?n=PET&s=RBRTE&f=M (accessed: {D}). – Text : electronic."),
    dict(key="wb", group=4, text=f"World Bank. Commodity Markets (Pink Sheet) : monthly prices. – URL: https://www.worldbank.org/en/research/commodity-markets (accessed: {D}). – Text : electronic."),

    # ---------------- 5. Интернет-ресурсы ----------------
    dict(key="putin", group=5, text=f"Пленарное заседание восьмого саммита Форума стран – экспортёров газа : стенограмма // Президент России : официальный сайт. – 27.10.2026. – URL: http://kremlin.ru/events/president/news/81096 (дата обращения: {D}). – Текст : электронный."),
    dict(key="shahbazov", group=5, text=f"[Выступление министра энергетики Азербайджана П. Шахбазова на пленарном заседании 8-го саммита ФСЭГ] // ПРАЙМ. – 27.10.2026. – URL: https://1prime.ru/20261027/azerbajdzhan-874661504.html (дата обращения: {D}). – Текст : электронный."),
    dict(key="caliber", group=5, text=f"Шахбазов: рост спроса на газ требует своевременных инвестиций // Caliber.az. – 2026. – URL: https://caliber.az/post/shahbazov-rost-sprosa-na-gaz-trebuet-svoevremennyh-investicij (дата обращения: {D}). – Текст : электронный."),
    dict(key="fondsk", group=5, text=f"Москва предлагает трансформацию ФСЭГ в аналог ОПЕК и ОПЕК+ // Фонд стратегической культуры. – 30.10.2026. – URL: https://fondsk.ru/news/2026/10/30/moskva-predlagaet-transformaciyu-fseg-v-analog-opek-i-opek.html (дата обращения: {D}). – Текст : электронный."),
    dict(key="vestik", group=5, text=f"Главы Минэнерго России и Азербайджана обсудили энергетику в Москве // Вестник Кавказа. – 2026. – URL: https://vestikavkaza.ru/analytics/glavy-minenergo-rossii-i-azerbajdzana-obsudili-energetiku-v-moskve.html (дата обращения: {D}). – Текст : электронный."),
    dict(key="rgputin", group=5, text=f"Не давить на газ // Российская газета. – 27.10.2026. – URL: https://rg.ru/2026/10/27/ne-davit-na-gaz.html (дата обращения: {D}). – Текст : электронный."),
    dict(key="rgopec", group=5, text=f"«Семёрка» ОПЕК+ сохранила без изменений квоты добычи нефти на декабрь // Российская газета. – 01.11.2026. – URL: https://rg.ru/2026/11/01/semerka-opek-sohranila-bez-izmenenij-kvoty-dobychi-nefti-na-dekabr.html (дата обращения: {D}). – Текст : электронный."),
    dict(key="riauae", group=5, text=f"[ОАЭ вышли из ОПЕК и соглашения ОПЕК+] // РИА Новости. – 01.05.2026. – URL: https://ria.ru/20260501/oae-2090001270.html (дата обращения: {D}). – Текст : электронный."),
    dict(key="primeurals", group=5, text=f"[Средняя цена Urals в октябре 2026 года превысила 100 долларов за баррель] // ПРАЙМ. – 02.11.2026. – URL: https://1prime.ru/20261102/tsena-874867763.html (дата обращения: {D}). – Текст : электронный."),
    dict(key="kommargus", group=5, text=f"[Дисконт Urals к Brent по данным Argus] // Коммерсантъ. – 2026. – URL: https://www.kommersant.ru/doc/9026692 (дата обращения: {D}). – Текст : электронный."),
    dict(key="rbc18", group=5, text=f"[18-й пакет санкций ЕС: динамический «потолок» цен на российскую нефть] // РБК. – 29.07.2025. – URL: https://www.rbc.ru/economics/29/07/2025/6888f9fe9a794784e37c207d (дата обращения: {D}). – Текст : электронный."),
    dict(key="riabudget", group=5, text=f"[Госдума приняла федеральный бюджет на 2027–2029 годы] // РИА Новости. – 24.11.2026. – URL: https://ria.ru/20261124/siluanovyj-2133643294.html (дата обращения: {D}). – Текст : электронный."),
    dict(key="primegas", group=5, text=f"МЭР ждёт роста цены экспорта газа из России в дальнее зарубежье в 2026 году на 24% // ПРАЙМ. – 24.09.2026. – URL: https://1prime.ru/20260924/mer-873658865.html (дата обращения: {D}). – Текст : электронный."),
    dict(key="alta", group=5, text=f"«Газпром» в 2025 году увеличил экспорт газа в Китай на четверть до 38,84 млрд куб. м, а в Узбекистан – на 15% // Альта-Софт. – 08.06.2026. – URL: https://www.alta.ru/external_news/128619/ (дата обращения: {D}). – Текст : электронный."),
    dict(key="fneb", group=5, text=f"Условия экспортных поставок нефти из России заметно улучшились // Фонд национальной энергетической безопасности. – 03.06.2026. – URL: https://www.energystate.ru/news/35476.html (дата обращения: {D}). – Текст : электронный."),
    dict(key="gazpromar", group=5, text=f"Годовой отчёт ПАО «Газпром» за 2025 год. – URL: https://www.gazprom.ru/investors/disclosure/reports/ (дата обращения: {D}). – Текст : электронный."),
    dict(key="minec", group=5, text=f"Министерство экономического развития Российской Федерации : официальный сайт. – Раздел «Средняя цена на нефть сорта Urals». – URL: https://www.economy.gov.ru (дата обращения: {D}). – Текст : электронный."),
    dict(key="minfin", group=5, text=f"Министерство финансов Российской Федерации : официальный сайт. – Раздел «Нефтегазовые доходы федерального бюджета». – URL: https://minfin.gov.ru (дата обращения: {D}). – Текст : электронный."),
    dict(key="cbr", group=5, text=f"Банк России : официальный сайт. – Раздел «Статистика внешнего сектора». – URL: https://www.cbr.ru/statistics/macro_itm/svs/ (дата обращения: {D}). – Текст : электронный."),
    dict(key="kommnovak", group=5, text=f"Новак: Россия продаёт около 40% нефти и газа в рублях, ещё 40% – в юанях // Коммерсантъ. – 22.03.2024. – URL: https://www.kommersant.ru/doc/6581855 (дата обращения: {D}). – Текст : электронный."),
    dict(key="mk", group=5, text=f"Российская нефть уходит от доллара: юань и рубль стали основными валютами расчётов // Московский комсомолец. – 16.09.2025. – URL: https://www.mk.ru/economics/2025/09/16/rossiyskaya-neft-ukhodit-ot-dollara-yuan-i-rubl-stali-osnovnymi-valyutami-raschyotov.html (дата обращения: {D}). – Текст : электронный."),
    dict(key="zerkalo", group=5, text=f"Азербайджан укрепляет газовый мост в Европу // Зеркало. – 01.10.2026. – URL: https://zerkalo.az/azerbajdzhan-ukreplyaet-gazovyj-most-v-evropu/ (дата обращения: {D}). – Текст : электронный."),
    dict(key="dayaz", group=5, text=f"[Финансовые результаты ЗАО «Южный газовый коридор» и поставки газа в Европу] // Day.Az. – 2026. – URL: https://news.day.az/economy/1877830.html (дата обращения: {D}). – Текст : электронный."),
    dict(key="minval", group=5, text=f"[Экспорт Азербайджана в январе–октябре 2026 года] // Minval.az. – 2026. – URL: https://minval.az/news/124564789 (дата обращения: {D}). – Текст : электронный."),
    dict(key="haqqin", group=5, text=f"[Экспорт нефти и газа Азербайджана в январе–ноябре 2025 года] // Haqqin.az. – 2025. – URL: https://haqqin.az/newsarchive/369183 (дата обращения: {D}). – Текст : электронный."),
    dict(key="trend", group=5, text=f"[Параметры государственного бюджета Азербайджана на 2027 год] // Trend. – 2026. – URL: https://www.trend.az/azerbaijan/4224872.html (дата обращения: {D}). – Текст : электронный."),
    dict(key="interfax", group=5, text=f"[Поставки азербайджанского газа в Германию по контракту с SEFE] // Интерфакс. – 2026. – URL: https://www.interfax.ru/russia/1066522 (дата обращения: {D}). – Текст : электронный."),
    dict(key="customsaz", group=5, text=f"Государственный таможенный комитет Азербайджанской Республики : официальный сайт. – URL: https://customs.gov.az (дата обращения: {D}). – Текст : электронный."),
    dict(key="statz", group=5, text=f"Государственный комитет по статистике Азербайджанской Республики : официальный сайт. – URL: https://www.stat.gov.az (дата обращения: {D}). – Текст : электронный."),
    dict(key="oilfund", group=5, text=f"Государственный нефтяной фонд Азербайджанской Республики : официальный сайт. – URL: https://www.oilfund.az (дата обращения: {D}). – Текст : электронный."),
]


def _sortkey(t):
    t = t.lower().lstrip("[«\"").replace("ё", "е")
    return t


def numbered():
    """Возвращает список (номер, источник) и словарь key->номер."""
    g1 = sorted([s for s in SOURCES if s["group"] == 1], key=lambda s: s["order"])
    out = list(g1)
    for g in (2, 3, 4, 5):
        out += sorted([s for s in SOURCES if s["group"] == g], key=lambda s: _sortkey(s["text"]))
    num = {s["key"]: i + 1 for i, s in enumerate(out)}
    assert len(num) == len(SOURCES), "duplicate keys"
    return out, num


GROUP_TITLES = {
    1: "Нормативные правовые акты и официальные документы",
    2: "Монографии, учебники и учебные пособия",
    3: "Периодические издания",
    4: "Иностранные источники",
    5: "Интернет-ресурсы",
}
