# Marketplace MCP

[English](README.md) · **Русский** · [简体中文](README.zh-CN.md) · [Español](README.es.md)

Модульный [MCP](https://modelcontextprotocol.io)-сервер для **поиска и сравнения предложений на разных маркетплейсах** через единый набор инструментов.

**plati.market** и **FunPay** встроены в сервер. [Дополнительные модули](docs/modules.md) позволяют искать на Ozon, eBay и ещё 48 площадках. По умолчанию они выключены. Если инструмент виден в списке, это ещё не означает, что каталог доступен.

[Матрица совместимости](docs/integrations.md) · [Открытый реестр решений](docs/integrations.csv) · [Предложить источник](.github/ISSUE_TEMPLATE/integration.md)

[Критерии отбора интеграций](docs/selection.md) · [Аллея славы](docs/hall-of-fame.md)

## Зачем

- **Одна точка входа.** Агент вызывает одни и те же инструменты; различия площадок остаются за
  адаптерами.
- **Источники для покупателей.** Предпочитаем поддерживаемый API для покупателей или партнёров. Доступ к остаткам продавца не заменяет поиск по публичному каталогу.
- **Описание для агентов.** Каждая площадка отдаёт машиночитаемые метаданные (тип доступа,
  авторизация, лимиты, возможности) через `list_platforms` / `platform_info`.
- **Сравнение площадок.** Адаптеры приводят предложения к единому формату для поиска и ранжирования.
- **По умолчанию — только чтение.** Сервер не меняет и не публикует объявления. Соблюдайте `robots.txt`, ограничения частоты запросов и условия лицензий. Не храните секреты в репозитории.

[Документация](docs/README.md) · [Установка на Windows, macOS и Linux](docs/quickstart.md) · [Площадки по регионам](docs/platforms.md) · [Планы](docs/roadmap.md) · [Как добавить площадку](CONTRIBUTING.md)

## Что поддерживаем по странам

[Региональный каталог](docs/regions.md): 80 площадок на 45 рынках.

| Рынок / площадки | Коды стран | Как работает поиск |
| --- | --- | --- |
| Россия | 🇷🇺 `RU` | Plati и FunPay встроены. Магнит, Яндекс Маркет, аптеки и другие магазины — через модули. Для Ozon, Wildberries и Авито региональный поиск возвращает ссылки. |
| Япония | 🇯🇵 `JP` | Встроенный поиск по категориям в 7-Eleven, FamilyMart и Lawson. Rakuten — через браузер. |
| Индия · Amazon.in, Flipkart | 🇮🇳 `IN` | Дополнительный модуль для обеих площадок. Проверили живые цены в INR. |
| Китай | 🇨🇳 `CN` | Для JD и Taobao есть локальные модули. Региональный поиск по Taobao, 1688 и Xiaohongshu возвращает ссылки. |
| Amazon | 🇦🇪 `AE` · 🇦🇺 `AU` · 🇧🇪 `BE` · 🇧🇷 `BR` · 🇨🇦 `CA` · 🇩🇪 `DE` · 🇪🇬 `EG` · 🇪🇸 `ES` · 🇫🇷 `FR` · 🇬🇧 `GB` · 🇮🇪 `IE` · 🇮🇳 `IN` · 🇮🇹 `IT` · 🇯🇵 `JP` · 🇲🇽 `MX` · 🇳🇱 `NL` · 🇵🇱 `PL` · 🇸🇦 `SA` · 🇸🇪 `SE` · 🇸🇬 `SG` · 🇹🇷 `TR` · 🇺🇸 `US` · 🇿🇦 `ZA` | Через Logimu с авторизацией: `AU BR CA DE ES FR GB IT JP MX US`. Остальные рынки — через браузер. |
| eBay | 🇦🇹 `AT` · 🇦🇺 `AU` · 🇧🇪 `BE` · 🇨🇦 `CA` · 🇨🇭 `CH` · 🇩🇪 `DE` · 🇪🇸 `ES` · 🇫🇷 `FR` · 🇬🇧 `GB` · 🇭🇰 `HK` · 🇮🇪 `IE` · 🇮🇹 `IT` · 🇲🇾 `MY` · 🇳🇱 `NL` · 🇵🇭 `PH` · 🇵🇱 `PL` · 🇸🇬 `SG` · 🇹🇼 `TW` · 🇺🇸 `US` | В США — API с авторизацией, в остальных странах — браузер. |
| idealo | 🇦🇹 `AT` · 🇩🇪 `DE` · 🇪🇸 `ES` · 🇫🇷 `FR` · 🇬🇧 `GB` · 🇮🇹 `IT` | Дополнительный сервис с авторизацией. |
| Walmart (Logimu) | 🇺🇸 `US` | Дополнительный сервис с авторизацией. |
| Etsy, Facebook Marketplace, Depop, Poshmark, Keepa | 🇺🇸 `US` | Приватные локальные модули |
| Wallapop, Vinted | 🇪🇸 `ES` | Приватные локальные модули |
| AliExpress Canada | 🇨🇦 `CA` | Приватные локальные модули |
| Digikala | 🇮🇷 `IR` | Дополнительный модуль. Живой поиск пока не подтверждён. |
| Mercado Libre / Livre | 🇦🇷 `AR` · 🇧🇷 `BR` · 🇨🇱 `CL` · 🇨🇴 `CO` · 🇪🇨 `EC` · 🇲🇽 `MX` · 🇵🇪 `PE` · 🇺🇾 `UY` | Только ссылка для браузера. |
| Shopee | 🇧🇷 `BR` · 🇮🇩 `ID` · 🇲🇾 `MY` · 🇵🇭 `PH` · 🇸🇬 `SG` · 🇹🇭 `TH` · 🇹🇼 `TW` · 🇻🇳 `VN` | Только ссылка для браузера. |
| Lazada | 🇮🇩 `ID` · 🇲🇾 `MY` · 🇵🇭 `PH` · 🇸🇬 `SG` · 🇹🇭 `TH` · 🇻🇳 `VN` | Только ссылка для браузера. |
| Noon | 🇦🇪 `AE` · 🇪🇬 `EG` · 🇸🇦 `SA` | Только ссылка для браузера. |
| Jumia | 🇪🇬 `EG` · 🇰🇪 `KE` · 🇳🇬 `NG` | Только ссылка для браузера. |
| Coupang | 🇰🇷 `KR` | Только ссылка для браузера. |
| Kaspi | 🇰🇿 `KZ` | Только ссылка для браузера. |
| Trendyol | 🇹🇷 `TR` | Только ссылка для браузера. |

### Куда движемся дальше

Хотим добавить магазины у дома на Тайване и в Таиланде, расширить выбор площадок в Индии и проверить прямой поиск в Coupang, Mercado Libre, Noon и Jumia. В России и Японии цель — точнее показывать наличие в конкретном магазине и отличать обычные цены от скидок по карте.

[План для сообщества](docs/roadmap.md) · [Предложить коннектор](.github/ISSUE_TEMPLATE/integration.md)

## Поиск через FaceToPlace Ecosystem MCP

Для поиска без локальной установки подключите MCP-клиент к `https://facetoplace.app/eco` (Streamable HTTP). Вызовите `marketplace_search` с параметрами `{"platform":"yandex_market","query":"чайник","limit":3}`. В Neron Agent инструмент называется `facetoplace_marketplace_search`.

Сверяйте доступность с текущей схемой сервера. Некоторые витрины возвращают ссылку для локального браузера (`desktop_required`), а не товары. [Настройка и примеры](docs/ecosystem.md). Полный набор инструментов доступен при локальной установке по stdio.

`list_regions()` → `list_platforms(country="IN", category="electronics")` → `search_region(country="IN", category="electronics", query="kettle")`

## Установка

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

## Запуск

```bash
PYTHONPATH=src .venv/bin/python -m marketplace_mcp.server
```

Сервер говорит по MCP через **stdio**. В stdout идёт только протокол MCP; логи — в stderr.

### Вызов одного инструмента без клиента

Когда сервер не подключён к клиенту, используйте скрипт-раннер (он поднимает сервер по stdio и
печатает JSON-результат):

```bash
# список инструментов
.venv/bin/python scripts/mcp_call.py --list

# аргументы как JSON
.venv/bin/python scripts/mcp_call.py funpay_chips_lots '{"chip_id": 34, "server": "havens"}'

# аргументы парами key=value (числа/булевы приводятся к типу)
.venv/bin/python scripts/mcp_call.py funpay_gold server=havens limit=20
.venv/bin/python scripts/mcp_call.py search_plati query=diablo max_pages=1

# принудительный тип: key:str=, key:int=, key:float=, key:bool=, key:json=
.venv/bin/python scripts/mcp_call.py funpay_category_lots category_id=1217 contains:str=12
.venv/bin/python scripts/mcp_call.py plati_period_offers query=spotify months:float=12 enrich=15

# один JSON-объект (флаг --json)
.venv/bin/python scripts/mcp_call.py --json search_plati '{"query":"spotify","months":12}'
```

## Инструменты

| Инструмент | Что делает |
|---|---|
| `search_plati(query, max_pages=2, months=None, enrich=25, nearest=False)` | Поиск на plati.market через публичный `search.ashx`. Дубликаты убираются по `id`. С `months` возвращает цену за этот срок (см. «Сроки подписки»). |
| `plati_period_offers(query, months=12, max_pages=1, enrich=25, nearest=False)` | Цены plati за конкретный срок (1/3/6/12/24 месяца), от дешёвых. |
| `search_funpay(query, max_categories=3, limit=50, contains=None, months=None, sort="price")` | Поиск по разделам FunPay по названию игры, затем лоты раздела. `months` оставляет только лоты с этим сроком; `sort` = `price`/`price_desc`. |
| `compare_offers(query, limit=10, max_pages=2, max_categories=3, months=None, exclude_noise=True)` | Объединяет обе площадки и возвращает лучшее по score. `exclude_noise` убирает бусты/услуги; `months` оставляет нужный срок. |
| `funpay_lot_details(offer_id, reviews_limit=25)` | Детали лота FunPay: **название лота (`title`)**, тип подписки, поля карточки, полное описание и отзывы продавца (первая страница). Возвращает `guarantee` / `guarantee_title` и флаг `guarantee_mismatch`, когда название и описание расходятся. |
| `plati_lot_details(item_id, reviews_limit=10, reviews_page=1)` | Детали товара plati: описание, цена, продажи, продавец и отзывы. Плюс `price_rub`, `periods`, `option_groups` / `price_variants` (все вложенные опции с итоговой ценой), `price_min_rub` / `price_max_rub`. Внимание: в каталоге показано «от», реальная цена варианта выше — см. `price_warning`. |
| `plati_lot_options(item_id)` | Только вложенные опции товара plati: каждая группа и вариант с итоговым `price_rub` и надбавкой `modify` (например, «+18 USD»). |
| `get_lot_details(platform, lot_id, reviews_limit=10)` | Детали лота на выбранной площадке: `platform` = `funpay` или `plati`. |
| `funpay_categories(query, limit=50)` | Поиск разделов FunPay (игр) по названию; возвращает `id` для `funpay_category_lots`. |
| `funpay_category_lots(category_id, limit=50, contains=None, months=None, sort="price")` | Лоты раздела FunPay по `id`, от дешёвых. |
| `plati_categories(query="", limit=50)` | Поиск категорий plati (игр) по названию; возвращает `id` для `plati_category_lots`. |
| `plati_category_lots(game_id, id_c=0, page=1, rows=24)` | Лоты категории plati, с пагинацией, цена в ₽ (от дешёвых). |
| `get_categories(platform, query="", limit=50)` | Категории на выбранной площадке: `platform` = `funpay` или `plati`. |
| `get_category_lots(platform, category_id, limit=50, contains=None, id_c=0, page=1, months=None, sort="price")` | Лоты категории на выбранной площадке. |
| `funpay_chips_categories(query="", limit=50)` | Категории валюты/голды FunPay (`/chips/<id>/`) по названию игры; возвращает `id`. |
| `funpay_chips_lots(chip_id, server=None, limit=100)` | Лоты валюты FunPay по `id`, от дешёвых; `server` фильтрует по имени сервера. |
| `funpay_gold(server, chip_id=0, query="world of warcraft", limit=100)` | Голда/валюта конкретного сервера одним вызовом: выбирает категорию и находит сервер. |
| `list_platforms(include_external=True, country=None, category=None)` | Список площадок: встроенные (plati, funpay) **и внешние MCP** — с доступом, валютой, статусом и источником. |
| `platform_info(platform)` | Полное описание площадки для агента: доступ, авторизация, лимиты, возможности, источник. |
| `search_marketplace(query, platforms=None, limit=20)` | По умолчанию ищет на встроенных площадках. Чтобы включить в поиск подключённые внешние MCP, передайте идентификаторы площадок. |
| `compare_marketplace(query, platforms=None, limit=10, exclude_noise=True)` | Сравнивает и ранжирует предложения с выбранных площадок. |
| `external_servers(check=False)` | Внешние MCP из `config/external_servers.json`; `check=True` подключается и показывает их инструменты. |
| `external_tools(server_id)` | Инструменты одного внешнего MCP (`tools/list`). |

Запросы должны быть не короче 3 символов.

## Внешние MCP как площадки

Установите нужный [дополнительный модуль](docs/modules.md) и включите выбранные площадки в личной копии `config/external_servers.json`. Можно также назначить инструмент поиска уже установленного стороннего MCP.

```bash
# что настроено
.venv/bin/python scripts/mcp_call.py external_servers
# после настройки и включения доверенного MCP
.venv/bin/python scripts/mcp_call.py external_servers check:bool=true
.venv/bin/python scripts/mcp_call.py external_tools server_id=ozon
# поиск по внешней площадке (id из list_platforms)
.venv/bin/python scripts/mcp_call.py search_marketplace query=iphone platforms:json='["ozon"]'
```

Настраивайте доверенные серверы в личном профиле. [Пример и административные инструменты](docs/external-mcp.md). Возможности внешнего инструмента определяются правами на стороне поставщика.

**HTTP 403 не означает, что каталог пуст.** Перед повторным запросом проверьте права доступа и доступность площадки в регионе. См. [диагностику ошибок, настройку SOCKS5 для отдельных площадок и VPNBox](docs/network.md). Сервер не переключает сетевой маршрут автоматически.

## Категории и лоты разделов

Два шага: найти категорию, затем получить её лоты.

- **FunPay.** `funpay_categories("steam")` возвращает разделы Steam («Ключи», «Аккаунты с
  играми», …) с `id`. `funpay_category_lots(id)` возвращает лоты раздела.
- **plati.** Категории — игры из публичного sitemap `plati.market/games.xml`
  (`/games/<slug>/<id>/`). `plati_categories("chatgpt")` возвращает игры с `id`;
  `plati_category_lots(id)` пагинирует лоты игры через внутренний эндпоинт каталога
  `asp/block_goods_category_2.asp` (`id_c` — подкатегория внутри игры, 0 = все). Ключ не нужен.
- **Общие.** `get_categories` и `get_category_lots` делают то же для выбранной площадки одним
  вызовом.

## Детали лота и отзывы

- **plati.** `api.digiseller.com` (тот же движок) публично отдаёт данные товара
  (`api/products/<id>/data`) и отзывы (`api/reviews?seller_id=&product_id=`) как JSON, ключ не
  нужен. Возвращает описание (HTML → текст), цену, продажи, число хороших/плохих отзывов и
  отзывы с пагинацией.
- **FunPay.** Пагинированного API отзывов нет, поэтому детали берутся со страницы лота
  `/lots/offer?id=N`: поля карточки, описание и отзывы продавца (обычно ~25 на страницу). Цена в
  ₽ читается из поля `price_guard`.

## Валюта и голда (FunPay `/chips/`)

Голда и внутриигровая валюта приватных серверов живут в разделе «Валюта» FunPay
(`/chips/<id>/`), а не в игровых разделах. Три инструмента покрывают это:

- `funpay_chips_categories("world of warcraft")` → категории валюты с `id` (например, `34` =
  «World of Warcraft (Free) Gold»). Список берётся из ссылок `/chips/<id>/` на главной.
- `funpay_chips_lots(34, server="havens")` → лоты категории с фильтром по серверу (подстрока
  имени или его `id`), от дешёвых.
- `funpay_gold("havens")` → то же одним вызовом: находит категорию валюты WoW (пробует `RU/EU`,
  `US`, `Free`, Classic, …) и возвращает лоты нужного сервера.

Лот валюты содержит: `server`, `server_id`, `side` (фракция), `seller_name`, `seller_id`,
`seller_reviews`, `amount` и `price_rub`. **Внимание:** в одних категориях цена «за 1 голд», в
других «за 1k»; единица берётся из подписи и не пересчитывается.

## Сроки подписки (periods)

Чтобы искать и сравнивать подписки по сроку, а не по базовой цене:

- **plati.** Поиск (`search.ashx`) возвращает только базовую цену `initial`, которая для части
  товаров — «новый аккаунт» или 1 месяц. Реальная цена срока живёт в опциях товара.
  `plati_period_offers(query, months=12, enrich=25)` подтягивает опции первых `enrich` товаров и
  возвращает только те, у кого есть точный срок `months`, с ценой за этот срок
  (`period_price_rub`), от дешёвых. `nearest=True` берёт ближайший срок, если точного нет.
  `search_plati(query, months=12)` даёт тот же результат.
- **FunPay.** Срок указан в названии лота, поэтому `months` в `search_funpay`,
  `funpay_category_lots`, `get_category_lots` фильтрует лоты по упоминанию срока («12 months»,
  «1 year», «12 MONTHS», «полгода»). Логика — в `src/marketplace_mcp/terms.py`.
- **Общие.** `compare_offers(..., months=12)` оставляет только лоты с этим сроком.

**Оговорки.** `enrich` ограничивает глубину: если нужного срока нет среди первых `enrich`
товаров, он не появится — увеличьте `enrich` (каждый товар — один запрос к plati).
`compare_offers` с `months` фильтрует по названию, но цена в ответе — базовая (`price_rub`);
точная цена срока приходит из `plati_period_offers`.

## Вложенные опции и ловушка «от»

plati часто показывает в каталоге цену «от», а реальная стоимость зависит от вложенной опции
(тип доступа, тариф, срок). Например, лот `6001598`: в каталоге «от 414 ₽», но опция
«ChatGPT PLUS + CODEX» стоит **2163 ₽**, а «ChatGPT PRO 500 (50X)» — **55 016 ₽**.

Как считается: надбавка варианта (`modify`, например `+18 USD`) добавляется к **обычной** базовой
цене `prices.default.RUB` (а не к скидочной `prices.initial`, показанной в каталоге), с
пересчётом по `prices.default.RUB / prices.default.USD`. Результат — в `price_rub` каждого
варианта.

- `plati_lot_options(item_id)` — только опции: группы, варианты, `price_rub`, `modify`,
  `is_default`.
- `plati_lot_details(...)` добавляет `option_groups`, плоский `price_variants`,
  `price_min_rub`/`price_max_rub` и `price_warning`, когда минимум варианта превышает цену
  каталога.

Правило: не доверяйте цене каталога/поиска — используйте `price_rub` конкретного варианта.

## Как считается score

`score = 0.7 × цена + 0.3 × доверие` (веса в `src/marketplace_mcp/compare.py`).

- **Цена** — по рангу среди всех предложений с ценой в ₽. Дешевле — выше.
- **Доверие** — число отзывов (FunPay) или продаж (plati), в процентилях внутри площадки. Для
  FunPay дополнительно умножается на рейтинг продавца / 5.
- Предложения без цены в ₽ не ранжируются.

## Ограничения

- В рейтинг попадают только рублёвые цены. Конвертации валют, оформления и оплаты заказов нет. См. [архитектуру](docs/architecture.md).

- На FunPay нет поиска по лотам, только по игре и разделу. Лоты часто на русском, поэтому
  текстовый фильтр `contains` необязателен.
- FunPay отдаёт 429 при частых запросах. Пауза 1.5 с, кэш раздела 30 мин (хранится в `.cache/`).
- `funpay.com/robots.txt` запрещает `/*/offer` — отдельные страницы лотов. `funpay_lot_details`
  берёт только один конкретный лот по id (без массового обхода).
- Отзывы на странице лота FunPay — отзывы продавца, только первая страница; отдельного API
  отзывов нет.
- Лоты категории plati отсортированы по цене внутри страницы; сервер также возвращает исходный
  порядок каталога.
- Данные продавца plati (рейтинг с отзывами) требуют партнёрского ключа `guid_agent`. Без ключа
  рейтинг продавца в лотах категории пуст (цена и имя продавца присутствуют).
- `compare_offers` с `exclude_noise=True` (по умолчанию) убирает бусты и услуги через стоп-лист в
  `compare.py` (`NOISE_PATTERNS`): «listens», «followers», «likes», плюс статьи «advice» и услуги
  «popularity»/«saves». Латиница матчится по границам слов (так `views` не ловит `reviews`);
  кириллица — по основе. Список можно расширять; `exclude_noise=False` отключает фильтр.

## Тесты

Офлайн, на сохранённых фикстурах (сеть не нужна):

```bash
.venv/bin/python tests/run_tests.py
```

`tests/build_fixtures.py` собирает урезанные фикстуры из сохранённых ответов сайтов.

## Требования

- Python 3.10+
- `mcp` (1.x) — MCP-сервер.
- `funpayparsers==0.11.0` — парсинг лотов FunPay. Подключён как зависимость, код библиотеки не
  вендорится (лицензия в её репозитории не указана).

## Лицензия

MIT — см. [LICENSE](LICENSE).
