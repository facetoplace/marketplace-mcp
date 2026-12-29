# Marketplace MCP

[English](README.md) · [Русский](README.ru.md) · **简体中文** · [Español](README.es.md)

Marketplace MCP 是一个模块化的 [MCP](https://modelcontextprotocol.io) 服务器。智能体可以用同一套工具**跨平台搜索商品和比较报价**。

服务器内置 **plati.market** 和 **FunPay** 适配器。[可选模块](docs/modules.md)支持接入 Ozon、eBay 等 50 个商城，默认关闭。能列出搜索工具，并不代表能实时访问该商城的商品目录。

[兼容性矩阵](docs/integrations.md) · [公开的集成评审记录](docs/integrations.csv) · [推荐数据源](.github/ISSUE_TEMPLATE/integration.md)

[集成筛选标准](docs/selection.md) · [优秀项目与实践](docs/hall-of-fame.md)

## 为什么使用 Marketplace MCP

- **统一入口。** 智能体调用同一套工具，适配器处理不同平台的接口差异。
- **优先选择面向买家的数据源。** 优先使用平台支持的买家或合作伙伴 API。卖家的库存数据不能替代公开商品目录。
- **可供智能体读取的平台信息。** 通过 `list_platforms` 和 `platform_info` 查看访问方式、身份验证要求、限制和功能。
- **跨平台比价。** 把多个平台的报价转换成统一格式，再进行比较和排序。
- **默认只读。** 不修改或发布商品。请遵守 `robots.txt`、请求频率限制和许可协议。不要将密钥提交到仓库。

[文档目录](docs/README.md) · [Windows、macOS 和 Linux 安装指南](docs/quickstart.md) · [按地区查看平台](docs/platforms.md) · [路线图](docs/roadmap.md) · [参与贡献](CONTRIBUTING.md)

## 各市场支持情况

[区域目录](docs/regions.md)覆盖 45 个市场的 80 个平台标识，包括可选模块和浏览器链接。

| 市场 / 平台 | 国家或地区代码 | 搜索方式 |
| --- | --- | --- |
| 俄罗斯 | 🇷🇺 `RU` | 内置 Plati 和 FunPay。Magnit、Yandex Market、药店等可通过模块接入。区域搜索为 Ozon、Wildberries 和 Avito 返回浏览器链接。 |
| 日本 | 🇯🇵 `JP` | 内置 7-Eleven、FamilyMart 和 Lawson 的分类搜索。Rakuten 通过浏览器访问。 |
| 印度 · Amazon.in, Flipkart | 🇮🇳 `IN` | 两个平台均有可选模块，已验证实时印度卢比价格。 |
| 中国 | 🇨🇳 `CN` | 京东和淘宝可使用本地模块。区域搜索为淘宝、1688 和小红书返回链接。 |
| Amazon | 🇦🇪 `AE` · 🇦🇺 `AU` · 🇧🇪 `BE` · 🇧🇷 `BR` · 🇨🇦 `CA` · 🇩🇪 `DE` · 🇪🇬 `EG` · 🇪🇸 `ES` · 🇫🇷 `FR` · 🇬🇧 `GB` · 🇮🇪 `IE` · 🇮🇳 `IN` · 🇮🇹 `IT` · 🇯🇵 `JP` · 🇲🇽 `MX` · 🇳🇱 `NL` · 🇵🇱 `PL` · 🇸🇦 `SA` · 🇸🇪 `SE` · 🇸🇬 `SG` · 🇹🇷 `TR` · 🇺🇸 `US` · 🇿🇦 `ZA` | 以下市场可授权使用 Logimu: `AU BR CA DE ES FR GB IT JP MX US`. 其余市场通过浏览器访问。 |
| eBay | 🇦🇹 `AT` · 🇦🇺 `AU` · 🇧🇪 `BE` · 🇨🇦 `CA` · 🇨🇭 `CH` · 🇩🇪 `DE` · 🇪🇸 `ES` · 🇫🇷 `FR` · 🇬🇧 `GB` · 🇭🇰 `HK` · 🇮🇪 `IE` · 🇮🇹 `IT` · 🇲🇾 `MY` · 🇳🇱 `NL` · 🇵🇭 `PH` · 🇵🇱 `PL` · 🇸🇬 `SG` · 🇹🇼 `TW` · 🇺🇸 `US` | 美国可授权使用 API，其余市场通过浏览器访问。 |
| idealo | 🇦🇹 `AT` · 🇩🇪 `DE` · 🇪🇸 `ES` · 🇫🇷 `FR` · 🇬🇧 `GB` · 🇮🇹 `IT` | 可选服务，需要授权。 |
| Walmart (Logimu) | 🇺🇸 `US` | 可选服务，需要授权。 |
| Etsy, Facebook Marketplace, Depop, Poshmark, Keepa | 🇺🇸 `US` | 私有本地模块 |
| Wallapop, Vinted | 🇪🇸 `ES` | 私有本地模块 |
| AliExpress Canada | 🇨🇦 `CA` | 私有本地模块 |
| Digikala | 🇮🇷 `IR` | 可选模块，尚未验证实时搜索。 |
| Mercado Libre / Livre | 🇦🇷 `AR` · 🇧🇷 `BR` · 🇨🇱 `CL` · 🇨🇴 `CO` · 🇪🇨 `EC` · 🇲🇽 `MX` · 🇵🇪 `PE` · 🇺🇾 `UY` | 仅提供浏览器链接。 |
| Shopee | 🇧🇷 `BR` · 🇮🇩 `ID` · 🇲🇾 `MY` · 🇵🇭 `PH` · 🇸🇬 `SG` · 🇹🇭 `TH` · 🇹🇼 `TW` · 🇻🇳 `VN` | 仅提供浏览器链接。 |
| Lazada | 🇮🇩 `ID` · 🇲🇾 `MY` · 🇵🇭 `PH` · 🇸🇬 `SG` · 🇹🇭 `TH` · 🇻🇳 `VN` | 仅提供浏览器链接。 |
| Noon | 🇦🇪 `AE` · 🇪🇬 `EG` · 🇸🇦 `SA` | 仅提供浏览器链接。 |
| Jumia | 🇪🇬 `EG` · 🇰🇪 `KE` · 🇳🇬 `NG` | 仅提供浏览器链接。 |
| Coupang | 🇰🇷 `KR` | 仅提供浏览器链接。 |
| Kaspi | 🇰🇿 `KZ` | 仅提供浏览器链接。 |
| Trendyol | 🇹🇷 `TR` | 仅提供浏览器链接。 |

### 下一步计划

接入台湾和泰国的便利店，扩展印度市场，并验证 Coupang、Mercado Libre、Noon 和 Jumia 的直接搜索。在俄罗斯和日本，重点改进门店库存信息，区分普通价与会员价。

[社区路线图](docs/roadmap.md) · [推荐连接器](.github/ISSUE_TEMPLATE/integration.md)

## 通过 FaceToPlace Ecosystem MCP 搜索

无需本地安装即可进行只读搜索。将 MCP 客户端连接到 `https://facetoplace.app/eco`（Streamable HTTP），使用 `{"platform":"taobao","query":"茶叶","limit":3}` 调用 `marketplace_search`。在 Neron Agent 中，工具名为 `facetoplace_marketplace_search`。

已部署的平台以服务器当前的工具定义为准。部分平台返回本地浏览器搜索链接（`desktop_required`），而非商品列表。[配置与示例](docs/ecosystem.md)。如需全部工具，请按下文安装本地 stdio 服务。

`list_regions()` → `list_platforms(country="IN", category="electronics")` → `search_region(country="IN", category="electronics", query="kettle")`

## 安装

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

## 运行

```bash
PYTHONPATH=src .venv/bin/python -m marketplace_mcp.server
```

服务器通过 **stdio** 使用 MCP 协议通信。标准输出（stdout）仅用于协议消息，日志写入标准错误（stderr）。

### 不连接客户端，单独调用工具

下面的脚本通过 stdio 启动服务器，调用指定工具并输出 JSON 结果：

```bash
# 列出工具
.venv/bin/python scripts/mcp_call.py --list

# 以 JSON 格式传入参数
.venv/bin/python scripts/mcp_call.py funpay_chips_lots '{"chip_id": 34, "server": "havens"}'

# 以 key=value 形式传入参数，自动识别数字和布尔值
.venv/bin/python scripts/mcp_call.py funpay_gold server=havens limit=20
.venv/bin/python scripts/mcp_call.py search_plati query=diablo max_pages=1

# 显式指定类型：key:str=、key:int=、key:float=、key:bool=、key:json=
.venv/bin/python scripts/mcp_call.py funpay_category_lots category_id=1217 contains:str=12
.venv/bin/python scripts/mcp_call.py plati_period_offers query=spotify months:float=12 enrich=15

# 使用 --json 传入单个 JSON 对象
.venv/bin/python scripts/mcp_call.py --json search_plati '{"query":"spotify","months":12}'
```

## 工具列表

| 工具 | 功能 |
|---|---|
| `search_plati(query, max_pages=2, months=None, enrich=25, nearest=False)` | 通过公开的 `search.ashx` 搜索 plati.market，按 `id` 去重。指定 `months` 时返回对应订阅期限的价格。 |
| `plati_period_offers(query, months=12, max_pages=1, enrich=25, nearest=False)` | 按指定订阅期限（1、3、6、12 或 24 个月）查询 plati 报价，按价格升序排列。 |
| `search_funpay(query, max_categories=3, limit=50, contains=None, months=None, sort="price")` | 按游戏名称查找 FunPay 分区，再获取分区内的商品。`months` 按期限筛选；`sort` 可选 `price` 或 `price_desc`。 |
| `compare_offers(query, limit=10, max_pages=2, max_categories=3, months=None, exclude_noise=True)` | 合并两个内置平台的报价并按评分排序。`exclude_noise` 排除代练等服务，`months` 筛选订阅期限。 |
| `funpay_lot_details(offer_id, reviews_limit=25)` | 获取 FunPay 商品标题 `title`、订阅类型、详情字段、完整描述和卖家评价首页。返回 `guarantee` 和 `guarantee_title`；标题与描述中的承诺不一致时标记 `guarantee_mismatch`。 |
| `plati_lot_details(item_id, reviews_limit=10, reviews_page=1)` | 获取 plati 商品描述、价格、销量、卖家和评价，以及 `price_rub`、`periods`、`option_groups`、`price_variants`、`price_min_rub` 和 `price_max_rub`。具体规格的价格可能高于目录起价，请注意 `price_warning`。 |
| `plati_lot_options(item_id)` | 仅返回 plati 商品的选项组和各个规格，包括最终价格 `price_rub` 和附加费用 `modify`（如 `+18 USD`）。 |
| `get_lot_details(platform, lot_id, reviews_limit=10)` | 查询指定平台的商品详情，`platform` 为 `funpay` 或 `plati`。 |
| `funpay_categories(query, limit=50)` | 按名称查找 FunPay 游戏分区，返回供 `funpay_category_lots` 使用的 `id`。 |
| `funpay_category_lots(category_id, limit=50, contains=None, months=None, sort="price")` | 按分区 `id` 获取 FunPay 商品，默认按价格升序排列。 |
| `plati_categories(query="", limit=50)` | 按名称搜索 plati 游戏分类，返回供 `plati_category_lots` 使用的 `id`。 |
| `plati_category_lots(game_id, id_c=0, page=1, rows=24)` | 分页列出 plati 分类中的商品，每页按卢布价格从低到高排序。 |
| `get_categories(platform, query="", limit=50)` | 查询 `funpay` 或 `plati` 的分类。 |
| `get_category_lots(platform, category_id, limit=50, contains=None, id_c=0, page=1, months=None, sort="price")` | 获取所选平台指定分类中的商品。 |
| `funpay_chips_categories(query="", limit=50)` | 按游戏名称搜索 FunPay 游戏币或金币分类（`/chips/<id>/`），返回 `id`。 |
| `funpay_chips_lots(chip_id, server=None, limit=100)` | 按分类 `id` 获取游戏币报价，按价格升序排列。可用 `server` 筛选服务器。 |
| `funpay_gold(server, chip_id=0, query="world of warcraft", limit=100)` | 自动查找分类和游戏服务器，一次调用即可获得该服务器的游戏币报价。 |
| `list_platforms(include_external=True, country=None, category=None)` | 列出内置平台和外部 MCP，包括访问方式、币种、状态和来源。 |
| `platform_info(platform)` | 返回平台详情，包括访问方式、认证、限制、功能和来源。 |
| `search_marketplace(query, platforms=None, limit=20)` | 默认搜索内置平台。传入平台 ID 可搜索已启用的外部 MCP。 |
| `compare_marketplace(query, platforms=None, limit=10, exclude_noise=True)` | 比较所选平台的报价并排序。 |
| `external_servers(check=False)` | 列出 `config/external_servers.json` 中的外部 MCP。设置 `check=True` 可连接已启用的服务器并列出工具。 |
| `external_tools(server_id)` | 列出指定外部 MCP 的工具（`tools/list`）。 |

商品搜索关键词至少需要 3 个字符。

## 将外部 MCP 接入为购物平台

安装所需的[可选模块](docs/modules.md)，在 `config/external_servers.json` 的私有副本中启用选定的平台。也可以将已有第三方 MCP 的指定工具映射为搜索工具。

```bash
# 查看现有配置
.venv/bin/python scripts/mcp_call.py external_servers
# 配置并启用可信的数据源后，检查其工具
.venv/bin/python scripts/mcp_call.py external_servers check:bool=true
.venv/bin/python scripts/mcp_call.py external_tools server_id=ozon
# 搜索外部平台，平台 ID 来自 list_platforms
.venv/bin/python scripts/mcp_call.py search_marketplace query=iphone platforms:json='["ozon"]'
```

请通过私有配置文件接入可信的数据源。[外部 MCP 配置指南](docs/external-mcp.md)提供本地示例和可选管理工具说明。上游工具能执行的操作取决于服务提供方授予的权限。

**HTTP 403 不代表目录中没有商品。** 重试前请检查访问权限和地区限制。参阅[错误诊断、各平台的 SOCKS5 设置与 VPNBox](docs/network.md)。Marketplace MCP 不会自动切换网络线路。

## 分类与分类下的商品

先找到分类，再根据分类 ID 获取商品。

- **FunPay：** `funpay_categories("steam")` 返回 Steam 的各个分区（如激活码、含游戏的账号）及其 `id`。用 `funpay_category_lots(id)` 获取商品。
- **plati：** 游戏分类来自公开站点地图 `plati.market/games.xml`（`/games/<slug>/<id>/`）。`plati_categories("chatgpt")` 返回游戏及其 `id`。`plati_category_lots(id)` 通过内部目录接口 `asp/block_goods_category_2.asp` 分页查询。`id_c` 指定子分类，`0` 表示全部。无需密钥。
- **通用接口：** `get_categories` 和 `get_category_lots` 分别用于查询指定平台的分类和分类商品。

## 商品详情与评价

- **plati：** `api.digiseller.com` 以 JSON 格式提供商品数据（`api/products/<id>/data`）和评价（`api/reviews?seller_id=&product_id=`），无需密钥。返回纯文本描述、价格、销量、好评和差评数量及分页评价。
- **FunPay：** 没有单独的分页评价 API。适配器从商品页 `/lots/offer?id=N` 读取详情、描述和卖家评价（通常每页约 25 条），从 `price_guard` 读取卢布价格。

## 游戏币和金币（FunPay `/chips/`）

FunPay 将私服游戏币和金币放在货币分区（`/chips/<id>/`），而不是普通游戏分区。可用以下三个工具查询：

- `funpay_chips_categories("world of warcraft")` 从首页的 `/chips/<id>/` 链接获取分类及其 `id`。例如，`34` 对应 World of Warcraft (Free) Gold。
- `funpay_chips_lots(34, server="havens")` 按服务器名称片段或 `id` 筛选分类内的报价，按价格升序排列。
- `funpay_gold("havens")` 自动查找 WoW 游戏币分类（依次尝试 `RU/EU`、`US`、`Free`、Classic 等），返回目标服务器上的报价。

每条报价包含 `server`、`server_id`、`side`（阵营）、`seller_name`、`seller_id`、`seller_reviews`、`amount` 和 `price_rub`。**注意：** 有些分类按 1 金币计价，有些按 1,000 金币计价。工具保留原始计价单位，不自动换算。

## 订阅期限

比较订阅时，请按所需期限核对报价，不要只看起价。

- **plati：** 搜索接口 `search.ashx` 只返回基础价格 `initial`，有时对应新账号或一个月的订阅。`plati_period_offers(query, months=12, enrich=25)` 读取前 `enrich` 个商品的选项，仅返回期限完全匹配的报价，按该期限的价格 `period_price_rub` 从低到高排序。如果允许使用最接近的期限，请设置 `nearest=True`。也可以调用 `search_plati(query, months=12)`。
- **FunPay：** 期限通常写在标题中。`search_funpay`、`funpay_category_lots` 和 `get_category_lots` 使用 `months` 筛选包含对应期限的标题，例如 `12 months`、`1 year` 或俄语 `полгода`（半年）。匹配逻辑见 `src/marketplace_mcp/terms.py`。
- **跨平台比较：** `compare_offers(..., months=12)` 仅保留标题中包含指定期限的商品。

**注意：** 如果前 `enrich` 个商品没有所需选项，可增大 `enrich`，但每个商品都需要额外请求一次 plati。`compare_offers` 按标题筛选期限，返回的 `price_rub` 仍是基础价格。要获取 plati 指定期限的实际价格，请用 `plati_period_offers`。

## 嵌套选项与目录起价

plati 目录经常显示起价，实际价格取决于访问方式、套餐或期限。以商品 `6001598` 的示例数据为例，目录起价为 414 ₽，但选项 «ChatGPT PLUS + CODEX» 为 **2,163 ₽**，«ChatGPT PRO 500 (50X)» 为 **55,016 ₽**。

计算时，适配器以**常规价格** `prices.default.RUB` 为基础，而不是目录中的折扣价 `prices.initial`。美元附加费用（如 `modify` 为 `+18 USD`）按 `prices.default.RUB / prices.default.USD` 的比率换算后加到基础价格上，结果写入各个规格的 `price_rub`。

- `plati_lot_options(item_id)` 仅返回选项组、规格、`price_rub`、`modify` 和 `is_default`。
- `plati_lot_details(...)` 还返回 `option_groups`、扁平化的 `price_variants` 以及 `price_min_rub` 和 `price_max_rub`。如果最低规格价格高于目录价格，会返回 `price_warning`。

比较时应以具体规格的 `price_rub` 为准，而不是目录或搜索结果中的起价。

## 评分方式

`score = 0.7 × 价格得分 + 0.3 × 信誉得分`，权重见 `src/marketplace_mcp/compare.py`。

- **价格得分：** 在所有有卢布价格的报价中按价格排名，价格越低，得分越高。
- **信誉得分：** 按平台分别计算评价数（FunPay）或销量（plati）的百分位排名。FunPay 还会乘以卖家评分与 5 的比值。
- 没有卢布价格的报价不参与排名。

## 限制

- 仅对卢布报价进行排名。不支持自动换汇、下单或付款。详见[架构说明](docs/architecture.md)。
- FunPay 只能按游戏和分区搜索，不能直接搜索单件商品。许多标题使用俄语，`contains` 文本过滤条件为可选项。
- 频繁请求 FunPay 可能触发 HTTP 429。请求间隔为 1.5 秒，分区缓存保留 30 分钟，存放在 `.cache/` 中。
- `funpay.com/robots.txt` 禁止抓取 `/*/offer` 路径。`funpay_lot_details` 仅按 ID 请求单个商品页，不批量抓取。
- FunPay 商品页上的评价针对卖家，只读取第一页，没有单独的评价 API。
- plati 分类商品仅在当前页内按价格排序。服务器也会返回目录原始顺序。
- 获取 plati 卖家评分和评价需要合作伙伴密钥 `guid_agent`。没有密钥时，分类列表中的卖家评分为空，但仍有价格和卖家名称。
- `compare_offers` 默认启用 `exclude_noise=True`。`compare.py` 中的 `NOISE_PATTERNS` 会过滤代练、刷量、推广等服务和攻略文章。拉丁字母按单词边界匹配（`views` 不会匹配 `reviews`），西里尔字母按词干匹配。可扩展过滤规则，或设置 `exclude_noise=False` 关闭过滤。

## 测试

以下测试使用已保存的测试数据，无需联网：

```bash
.venv/bin/python tests/run_tests.py
```

`tests/build_fixtures.py` 从已保存的网站响应中提取精简的测试数据。

## 运行要求

- Python 3.10 或更高版本。
- `mcp`（1.x）：MCP 服务器。
- `funpayparsers==0.11.0`：解析 FunPay 商品。仅作为依赖安装，不将其源代码复制到本仓库（上游仓库未声明许可证）。

## 许可证

MIT，详见 [LICENSE](LICENSE)。
