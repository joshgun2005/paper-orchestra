# -*- coding: utf-8 -*-
"""Единая база источников ВКР (ГОСТ Р 7.0.100–2018).

Группы (порядок – по Методическим рекомендациям Финуниверситета, п. 2.4):
  1 – нормативные правовые акты и официальные документы (порядок по юридической силе задан вручную);
  2 – научные труды (монографии);
  3 – учебная литература;
  4 – материалы периодической печати;
  5 – книги и статьи на иностранных языках;
  6 – информационные ресурсы сети Интернет.
Внутри групп 2–6 – алфавитный порядок (сортируется автоматически).
Все описания сверены с первоисточниками 29.11.2026 (сайты журналов, eLibrary/КиберЛенинка, EUR-Lex, ЭБС).
"""
D = "29.11.2026"  # дата обращения

FOREIGN_GROUP = 5

SOURCES = [
    # ---------------- 1. Нормативные правовые акты и официальные документы ----------------
    dict(key="bk", group=1, order=1, text=f"Бюджетный кодекс Российской Федерации : федеральный закон от 31.07.1998 № 145-ФЗ (ред. действующая) // СПС «КонсультантПлюс» : [сайт]. – URL: https://www.consultant.ru/document/cons_doc_LAW_19702/ (дата обращения: {D}). – Текст : электронный."),
    dict(key="fzbudget", group=1, order=2, text=f"О федеральном бюджете на 2027 год и на плановый период 2028 и 2029 годов : проект федерального закона : принят Государственной Думой Федерального Собрания Российской Федерации в третьем чтении 24.11.2026 // Система обеспечения законодательной деятельности : [сайт]. – URL: https://sozd.duma.gov.ru (дата обращения: {D}). – Текст : электронный."),
    dict(key="es2050", group=1, order=3, text=f"Об утверждении Энергетической стратегии Российской Федерации на период до 2050 года : распоряжение Правительства Российской Федерации от 12.04.2025 № 908-р // СПС «КонсультантПлюс» : [сайт]. – URL: https://www.consultant.ru (дата обращения: {D}). – Текст : электронный."),
    dict(key="prognoz", group=1, order=4, text=f"Прогноз социально-экономического развития Российской Федерации на 2027 год и на плановый период 2028 и 2029 годов / Министерство экономического развития Российской Федерации. – Москва, 2026. – URL: https://www.economy.gov.ru (дата обращения: {D}). – Текст : электронный."),
    dict(key="az2030", group=1, order=5, text=f"Азербайджан – 2030: Национальные приоритеты социально-экономического развития : утверждены Распоряжением Президента Азербайджанской Республики от 02.02.2021 // Президент Азербайджанской Республики : официальный сайт. – URL: https://president.az (дата обращения: {D}). – Текст : электронный."),
    dict(key="moscowdecl", group=1, order=6, text=f"Московская декларация восьмого саммита глав государств и правительств стран – участниц Форума стран – экспортёров газа (Москва, 27 октября 2026 г.) // Президент России : официальный сайт. – URL: http://kremlin.ru/supplement/6573 (дата обращения: {D}). – Текст : электронный."),

    # ---------------- 2. Научные труды (монографии) ----------------
    dict(key="konoplyanik", group=2, text="Конопляник, А. А. Эволюция механизмов ценообразования на мировом рынке нефти / А. А. Конопляник // Эволюция системы ценообразования на мировом энергетическом рынке: экономические последствия для России : монография / под редакцией О. И. Маликовой, Е. С. Орловой. – Москва : Экономический факультет МГУ имени М. В. Ломоносова, 2017. – С. 10–119. – ISBN 978-5-906783-84-4. – Текст : непосредственный."),

    # ---------------- 3. Учебная литература ----------------
    dict(key="kremer", group=3, text=f"Кремер, Н. Ш. Эконометрика : учебник и практикум для вузов / Н. Ш. Кремер, Б. А. Путко ; под редакцией Н. Ш. Кремера. – 4-е изд., испр. и доп. – Москва : Юрайт, 2025. – 308 с. – (Высшее образование). – ISBN 978-5-534-08710-9. – Текст : электронный // Образовательная платформа Юрайт : [сайт]. – URL: https://urait.ru/bcode/559689 (дата обращения: {D})."),
    dict(key="linnik", group=3, text="Международный нефтегазовый бизнес : учебник / Ю. Н. Линник, В. Ю. Линник, О. В. Байкова, Д. А. Созаева ; под редакцией Ю. Н. Линника. – Москва : ИНФРА-М, 2023. – 232 с. – (Высшее образование: Бакалавриат). – DOI 10.12737/textbook_5d4134bc86c8d3.16128684. – ISBN 978-5-16-015208-0. – Текст : непосредственный."),
    dict(key="slepov", group=3, text="Ценообразование : учебник / под редакцией В. А. Слепова. – 3-е изд., перераб. и доп. – Москва : Магистр : ИНФРА-М, 2024. – 304 с. – (Бакалавриат). – ISBN 978-5-9776-0455-0. – Текст : непосредственный."),

    # ---------------- 4. Материалы периодической печати ----------------
    dict(key="abramova", group=4, text="Абрамова, А. Т. Нефтетрейдинг как элемент трансформации бизнес-моделей российских нефтегазовых компаний в условиях внешнеторговых ограничений / А. Т. Абрамова // Экономика, предпринимательство и право. – 2025. – Т. 15, № 5. – С. 3239–3254. – DOI 10.18334/epp.15.5.123065. – Текст : электронный."),
    dict(key="belog2025", group=4, text="Белогорьев, А. М. Мировой рынок СПГ на пороге избытка предложения / А. М. Белогорьев // Энергетическая политика. – 2025. – № 7 (210). – С. 10–23. – Текст : электронный."),
    dict(key="belog2023", group=4, text="Белогорьев, А. М. Перспективы экспорта российского газа / А. М. Белогорьев // Энергетическая политика. – 2023. – № 11 (190). – С. 42–55. – Текст : электронный."),
    dict(key="enikeev", group=4, text="Еникеев, Ш. М. Глобальный энергетический порядок-2040: контуры возникающей системы / Ш. М. Еникеев // Россия в глобальной политике. – 2026. – Т. 24, № 4. – С. 132–163. – DOI 10.31278/1810-6439-2026-24-4-132-163. – Текст : электронный."),
    dict(key="komlev", group=4, text="Комлев, С. Л. Межтопливная конкуренция как фактор эволюции ценообразования на природный газ в Европе / С. Л. Комлев, Д. А. Чапайкин // Проблемы прогнозирования. – 2023. – № 5 (200). – С. 70–81. – DOI 10.47711/0868-6351-200-70-81. – Текст : электронный."),
    dict(key="chugaeva", group=4, text="Чугаева, Ю. А. Формирование набора эталонных сортов нефти как инструмент структурной перестройки нефтетрейдинговой системы / Ю. А. Чугаева // Экономические науки. – 2026. – № 6 (259). – С. 52–56. – DOI 10.14451/1.259.52. – Текст : электронный."),
    dict(key="shprygov", group=4, text="Шпрыгов, Ю. Ю. Условия, необходимые для появления в России ценового хаба СПГ / Ю. Ю. Шпрыгов // Теоретическая и прикладная экономика. – 2024. – № 3. – С. 1–17. – DOI 10.25136/2409-8647.2024.3.29681. – Текст : электронный."),

    # ---------------- 5. Книги и статьи на иностранных языках ----------------
    dict(key="allianz", group=5, text=f"Allianz Research. Chokepoints and pressure points: what is breaking and reshaping global energy markets / Allianz SE. – Munich, 16.09.2026. – URL: https://www.allianz.com/en/economic_research/insights/publications/specials_fmo/260916-Energy-Markets.html (accessed: {D}). – Text : electronic."),
    dict(key="babina", group=5, text=f"Babina, T. Assessing the Impact of International Sanctions on Russian Oil Exports / T. Babina, B. Hilgenstock, O. Itskhoki [et al.]. – SSRN, 2023. – DOI 10.2139/ssrn.4366337. – URL: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4366337 (accessed: {D}). – Text : electronic."),
    dict(key="reg833", group=5, text=f"Council Regulation (EU) No 833/2014 of 31 July 2014 concerning restrictive measures in view of Russia's actions destabilising the situation in Ukraine (consolidated version) // EUR-Lex. – URL: https://eur-lex.europa.eu/eli/reg/2014/833/oj (accessed: {D}). – Text : electronic."),
    dict(key="ei", group=5, text=f"Energy Institute. Statistical Review of World Energy 2026. – 75th ed. – London : Energy Institute, 2026. – URL: https://www.energyinst.org/statistical-review (accessed: {D}). – Text : electronic."),
    dict(key="fattouh", group=5, text="Fattouh, B. An Anatomy of the Crude Oil Pricing System / B. Fattouh. – Oxford : Oxford Institute for Energy Studies, 2011. – 83 p. – (OIES Paper ; WPM 40). – ISBN 978-1-907555-20-6. – Text : electronic."),
    dict(key="gecf", group=5, text=f"Gas Exporting Countries Forum. Global Gas Outlook 2055 : 2025 Edition. – Doha : GECF, 2026. – URL: https://www.gecf.org/Portals/0/xBlog/uploads/2026/4/8/2025EditionoftheGGO2055.pdf (accessed: {D}). – Text : electronic."),
    dict(key="humb1", group=5, text="Humbatova, S. The Impact of Azerbaijan's Oil Strategy on Economic Growth: Analysis and Diagnosis / S. Humbatova, G. M. Panahova, I. M. Mahmudova, N. G. Hajiyev // International Journal of Energy Economics and Policy. – 2023. – Vol. 13, No. 2. – P. 181–193. – DOI 10.32479/ijeep.13991. – Text : electronic."),
    dict(key="humb2", group=5, text="Humbatova, S. I. The Impact of Oil Prices on State Budget Income and Expenses: Case of Azerbaijan / S. I. Humbatova // International Journal of Energy Economics and Policy. – 2023. – Vol. 13, No. 1. – P. 189–212. – DOI 10.32479/ijeep.13691. – Text : electronic."),
    dict(key="icis", group=5, text=f"ICIS. Turkish energy companies raising share of hub indexation. – 03.09.2021. – URL: https://www.icis.com/explore/resources/news/2021/09/03/10681644/turkish-energy-companies-raising-share-of-hub-indexation/ (accessed: {D}). – Text : electronic."),
    dict(key="igu", group=5, text=f"International Gas Union. Wholesale Gas Price Survey : 2026 Edition. – IGU, 2026. – URL: https://www.datocms-assets.com/146580/1779800268-igu_wgps2026.pdf (accessed: {D}). – Text : electronic."),
    dict(key="socarfin", group=5, text=f"Javadov, S. Azerbaijan's SOCAR discloses revenue figures for 2025 / S. Javadov // Trend News Agency. – 14.08.2026. – URL: https://www.trend.az/business/energy/4215092.html (accessed: {D}). – Text : electronic."),
    dict(key="socargeo", group=5, text=f"Ashirov, Q. SOCAR is building global business beyond Azerbaijan's oilfields / Q. Ashirov // AzerNews. – 16.08.2026. – URL: https://www.azernews.az/analysis/262384.html (accessed: {D}). – Text : electronic."),
    dict(key="reuterssefe", group=5, text=f"Azerbaijan starts natural gas supplies to Germany and Austria / reporting by N. Bagirova // Reuters. – 16.01.2026. – URL: https://www.reuters.com/business/energy/azerbaijan-starts-natural-gas-supplies-germany-austria-2026-01-16/ (accessed: {D}). – Text : electronic."),
    dict(key="crea", group=5, text=f"Wickenden, L. March 2026 – Monthly analysis of Russian fossil fuel exports and sanctions / L. Wickenden, I. Levi ; Centre for Research on Energy and Clean Air (CREA). – Helsinki, 2026. – URL: https://energyandcleanair.org/march-2026-monthly-analysis-of-russian-fossil-fuel-exports-and-sanctions/ (accessed: {D}). – Text : electronic."),
    dict(key="trend", group=5, text=f"Javadov, S. Azerbaijan's budget oil price set at $65 for 2027 / S. Javadov // Trend News Agency. – 16.09.2026. – URL: https://www.trend.az/azerbaijan/4224872.html (accessed: {D}). – Text : electronic."),
    dict(key="kilian", group=5, text="Kilian, L. Not All Oil Price Shocks Are Alike: Disentangling Demand and Supply Shocks in the Crude Oil Market / L. Kilian // American Economic Review. – 2009. – Vol. 99, No. 3. – P. 1053–1069. – DOI 10.1257/aer.99.3.1053. – Text : direct."),
    dict(key="nuriyev", group=5, text="Nuriyev, R. E. The current state of the gas industry and the emerging green energy sector in Azerbaijan / R. E. Nuriyev, C. McFerren // SOCAR Proceedings. – 2025. – No. 2. – P. 159–170. – DOI 10.5510/OGP20250201077. – Text : electronic."),
    dict(key="opec", group=5, text=f"OPEC. World Oil Outlook 2050 (WOO 2026). – Vienna : Organization of the Petroleum Exporting Countries, 2026. – URL: https://www.opec.org/pr-detail/606-15-june-2026.html (accessed: {D}). – Text : electronic."),
    dict(key="opecsite", group=5, text=f"OPEC. Declaration of Cooperation // Organization of the Petroleum Exporting Countries : official website. – URL: https://www.opec.org (accessed: {D}). – Text : electronic."),
    dict(key="reg261", group=5, text=f"Regulation (EU) 2026/261 of the European Parliament and of the Council of 26 January 2026 on phasing out Russian natural gas imports and preparing the phase-out of Russian oil imports, improving monitoring of potential energy dependencies and amending Regulation (EU) 2017/1938 // Official Journal of the European Union. – L series. – 02.02.2026. – URL: http://data.europa.eu/eli/reg/2026/261/oj (accessed: {D}). – Text : electronic."),
    dict(key="stern", group=5, text="The Pricing of Internationally Traded Gas / ed. by J. Stern. – Oxford : Oxford University Press for the Oxford Institute for Energy Studies, 2012. – 532 p. – Text : direct."),
    dict(key="eia", group=5, text=f"U.S. Energy Information Administration. Europe Brent Spot Price FOB (Dollars per Barrel), monthly. – URL: https://www.eia.gov/dnav/pet/hist/LeafHandler.ashx?n=PET&s=RBRTE&f=M (accessed: {D}). – Text : electronic."),
    dict(key="wb", group=5, text=f"World Bank. Commodity Markets (Pink Sheet) : monthly prices. – URL: https://www.worldbank.org/en/research/commodity-markets (accessed: {D}). – Text : electronic."),

    # ---------------- 6. Информационные ресурсы сети Интернет ----------------
    dict(key="putin", group=6, text=f"Пленарное заседание восьмого саммита Форума стран – экспортёров газа : стенограмма // Президент России : официальный сайт. – 27.10.2026. – URL: http://kremlin.ru/events/president/news/81096 (дата обращения: {D}). – Текст : электронный."),
    dict(key="shahbazov", group=6, text=f"Азербайджан готов расширять сотрудничество в рамках ФСЭГ // ПРАЙМ : агентство экономической информации : [сайт]. – 27.10.2026. – URL: https://1prime.ru/20261027/azerbajdzhan-874661504.html (дата обращения: {D}). – Текст : электронный."),
    dict(key="fondsk", group=6, text=f"Москва предлагает трансформацию ФСЭГ в аналог ОПЕК и ОПЕК+ // Фонд стратегической культуры : [сайт]. – 30.10.2026. – URL: https://fondsk.ru/news/2026/10/30/moskva-predlagaet-transformaciyu-fseg-v-analog-opek-i-opek.html (дата обращения: {D}). – Текст : электронный."),
    dict(key="vestik", group=6, text=f"Стёпина, Д. Главы Минэнерго России и Азербайджана обсудили энергетику в Москве / Д. Стёпина // Вестник Кавказа : [сайт]. – 27.10.2026. – URL: https://vestikavkaza.ru/analytics/glavy-minenergo-rossii-i-azerbajdzana-obsudili-energetiku-v-moskve.html (дата обращения: {D}). – Текст : электронный."),
    dict(key="rgopec", group=6, text=f"Тихонов, С. Семерка ОПЕК+ сохранила без изменений квоты добычи нефти на декабрь / С. Тихонов // Российская газета : [сайт]. – 01.11.2026. – URL: https://rg.ru/2026/11/01/semerka-opek-sohranila-bez-izmenenij-kvoty-dobychi-nefti-na-dekabr.html (дата обращения: {D}). – Текст : электронный."),
    dict(key="riauae", group=6, text=f"ОАЭ официально прекращают участие в ОПЕК и ОПЕК+ с 1 мая // РИА Новости : [сайт]. – 01.05.2026. – URL: https://ria.ru/20260501/oae-2090001270.html (дата обращения: {D}). – Текст : электронный."),
    dict(key="kommargus", group=6, text=f"Озембловская, О. Конкуренты давят на Urals / О. Озембловская // Коммерсантъ : [сайт]. – 14.10.2026. – URL: https://www.kommersant.ru/doc/9026692 (дата обращения: {D}). – Текст : электронный."),
    dict(key="rbc18", group=6, text=f"Дисконт на нефть Urals оказался на минимуме за три года после санкций ЕС // РБК : [сайт]. – 29.07.2025. – URL: https://www.rbc.ru/economics/29/07/2025/6888f9fe9a794784e37c207d (дата обращения: {D}). – Текст : электронный."),
    dict(key="riabudget", group=6, text=f"Силуанов: цена нефти в 2027 году будет меньше беспокоить Россию // РИА Новости : [сайт]. – 24.11.2026. – URL: https://ria.ru/20261124/siluanovyj-2133643294.html (дата обращения: {D}). – Текст : электронный."),
    dict(key="primegas", group=6, text=f"МЭР ждёт роста цены экспорта газа из России в дальнее зарубежье в 2026 году на 24% // ПРАЙМ : агентство экономической информации : [сайт]. – 24.09.2026. – URL: https://1prime.ru/20260924/mer-873658865.html (дата обращения: {D}). – Текст : электронный."),
    dict(key="fneb", group=6, text=f"Калмацкий, М. Условия экспортных поставок нефти из России заметно улучшились / М. Калмацкий // Фонд национальной энергетической безопасности : [сайт]. – 03.06.2026. – URL: https://www.energystate.ru/news/35476.html (дата обращения: {D}). – Текст : электронный."),
    dict(key="minec", group=6, text=f"Министерство экономического развития Российской Федерации : официальный сайт. – Москва. – URL: https://www.economy.gov.ru (дата обращения: {D}). – Текст : электронный."),
    dict(key="mk", group=6, text=f"Российская нефть уходит от доллара: юань и рубль стали основными валютами расчётов // Московский комсомолец : [сайт]. – 16.09.2025. – URL: https://www.mk.ru/economics/2025/09/16/rossiyskaya-neft-ukhodit-ot-dollara-yuan-i-rubl-stali-osnovnymi-valyutami-raschyotov.html (дата обращения: {D}). – Текст : электронный."),
    dict(key="zerkalo", group=6, text=f"Азербайджан укрепляет газовый мост в Европу // Зеркало : [сайт]. – Баку, 2026. – URL: https://zerkalo.az/azerbajdzhan-ukreplyaet-gazovyj-most-v-evropu/ (дата обращения: {D}). – Текст : электронный."),
    dict(key="lentasocar", group=6, text=f"Щукин, П. Азербайджан вернется к российскому газу / П. Щукин // Лента.ру : [сайт]. – 16.10.2026. – URL: https://lenta.ru/news/2026/10/16/comeback/ (дата обращения: {D}). – Текст : электронный."),
    dict(key="dayaz", group=6, text=f"Новруз, А. Южный газовый коридор готовится приносить дивиденды / А. Новруз // Day.Az : [сайт]. – 28.11.2026. – URL: https://news.day.az/economy/1877830.html (дата обращения: {D}). – Текст : электронный."),
    dict(key="minval", group=6, text=f"Чем выделился экспорт Азербайджана за последние месяцы? // Minval.az : [сайт]. – 28.11.2026. – URL: https://minval.az/news/124564789 (дата обращения: {D}). – Текст : электронный."),
    dict(key="customsaz", group=6, text=f"Государственный таможенный комитет Азербайджанской Республики : официальный сайт. – Баку. – URL: https://customs.gov.az (дата обращения: {D}). – Текст : электронный."),
    dict(key="oilfund", group=6, text=f"Государственный нефтяной фонд Азербайджанской Республики : официальный сайт. – Баку. – URL: https://www.oilfund.az (дата обращения: {D}). – Текст : электронный."),
]


def _sortkey(t):
    return t.lower().lstrip("[«\"").replace("ё", "е")


def numbered():
    """Возвращает список источников в порядке списка литературы и словарь key->номер."""
    g1 = sorted([s for s in SOURCES if s["group"] == 1], key=lambda s: s["order"])
    out = list(g1)
    for g in (2, 3, 4, 5, 6):
        out += sorted([s for s in SOURCES if s["group"] == g], key=lambda s: _sortkey(s["text"]))
    num = {s["key"]: i + 1 for i, s in enumerate(out)}
    assert len(num) == len(SOURCES), "duplicate keys"
    return out, num


GROUP_TITLES = {
    1: "Нормативные правовые акты и официальные документы",
    2: "Научные труды (монографии)",
    3: "Учебная литература",
    4: "Материалы периодической печати",
    5: "Книги и статьи на иностранных языках",
    6: "Информационные ресурсы сети Интернет",
}
