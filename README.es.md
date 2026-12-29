# Marketplace MCP

[English](README.md) · [Русский](README.ru.md) · [简体中文](README.zh-CN.md) · **Español**

Servidor [MCP](https://modelcontextprotocol.io) modular para **buscar y comparar ofertas entre
marketplaces** a través de una única superficie de herramientas.

Actualmente están integrados **plati.market** y **FunPay**. Cualquier otra plataforma puede
añadirse de dos formas: como **adaptador nativo** (un pequeño módulo en este repositorio) o
**montando un MCP de marketplace de terceros dentro de este servidor** (Ozon, Avito, Yandex
Market, Taobao, eBay, …). La capa común oculta las diferencias entre APIs, scrapers,
autenticación, divisas y formatos de lotes, de modo que un agente puede buscar en un marketplace
o comparar ofertas entre varios.

[Matriz de compatibilidad](docs/integrations.md) · [Registro de decisiones](docs/integrations.csv) · [Proponer una fuente](.github/ISSUE_TEMPLATE/integration.md)

[Criterios de selección](docs/selection.md) · [Salón de la fama](docs/hall-of-fame.md)

## Por qué

- **Un único punto de entrada.** El agente llama a las mismas herramientas; las diferencias de
  plataforma quedan detrás de los adaptadores.
- **Fuentes para compradores.** Preferimos una API para compradores o socios. El inventario de un vendedor no sustituye a un catálogo público.
- **Descrito para agentes.** Cada plataforma expone metadatos legibles por máquina (tipo de
  acceso, autenticación, límites, capacidades) vía `list_platforms` / `platform_info`.
- **Comparación entre plataformas.** Búsqueda y ranking de ofertas de varios marketplaces en un
  modelo normalizado.
- **Solo lectura por defecto.** Sin escrituras ni publicaciones; respeto a `robots.txt`, límites
  de tasa y licencias. Los secretos no viven en el repositorio.

[Documentación](docs/README.md) · [Instalación en Windows, macOS y Linux](docs/quickstart.md) · [Plataformas por región](docs/platforms.md) · [Planes](docs/roadmap.md) · [Contribuir](CONTRIBUTING.md)

## Cobertura por país

[Catálogo regional](docs/regions.md): 80 identificadores en 45 mercados, incluidos módulos opcionales y enlaces al navegador.

| Mercado / plataformas | Códigos de país | Cómo buscar |
| --- | --- | --- |
| Rusia | 🇷🇺 `RU` | Plati y FunPay integrados. Módulos opcionales para Magnit, Yandex Market, farmacias y más. La búsqueda regional devuelve enlaces para Ozon, Wildberries y Avito. |
| Japón | 🇯🇵 `JP` | Búsqueda por categoría en 7-Eleven, FamilyMart y Lawson. Rakuten se abre en el navegador. |
| India · Amazon.in, Flipkart | 🇮🇳 `IN` | Módulo opcional para ambas tiendas; precios en INR verificados en vivo. |
| China | 🇨🇳 `CN` | Módulos locales para JD y Taobao. La búsqueda regional devuelve enlaces para Taobao, 1688 y Xiaohongshu. |
| Amazon | 🇦🇪 `AE` · 🇦🇺 `AU` · 🇧🇪 `BE` · 🇧🇷 `BR` · 🇨🇦 `CA` · 🇩🇪 `DE` · 🇪🇬 `EG` · 🇪🇸 `ES` · 🇫🇷 `FR` · 🇬🇧 `GB` · 🇮🇪 `IE` · 🇮🇳 `IN` · 🇮🇹 `IT` · 🇯🇵 `JP` · 🇲🇽 `MX` · 🇳🇱 `NL` · 🇵🇱 `PL` · 🇸🇦 `SA` · 🇸🇪 `SE` · 🇸🇬 `SG` · 🇹🇷 `TR` · 🇺🇸 `US` · 🇿🇦 `ZA` | Logimu con autorización: `AU BR CA DE ES FR GB IT JP MX US`. Navegador en los demás mercados. |
| eBay | 🇦🇹 `AT` · 🇦🇺 `AU` · 🇧🇪 `BE` · 🇨🇦 `CA` · 🇨🇭 `CH` · 🇩🇪 `DE` · 🇪🇸 `ES` · 🇫🇷 `FR` · 🇬🇧 `GB` · 🇭🇰 `HK` · 🇮🇪 `IE` · 🇮🇹 `IT` · 🇲🇾 `MY` · 🇳🇱 `NL` · 🇵🇭 `PH` · 🇵🇱 `PL` · 🇸🇬 `SG` · 🇹🇼 `TW` · 🇺🇸 `US` | API con autorización en EE. UU.; navegador en los demás mercados. |
| idealo | 🇦🇹 `AT` · 🇩🇪 `DE` · 🇪🇸 `ES` · 🇫🇷 `FR` · 🇬🇧 `GB` · 🇮🇹 `IT` | Servicio opcional con autorización. |
| Walmart (Logimu) | 🇺🇸 `US` | Servicio opcional con autorización. |
| Etsy, Facebook Marketplace, Depop, Poshmark, Keepa | 🇺🇸 `US` | Módulos locales privados |
| Wallapop, Vinted | 🇪🇸 `ES` | Módulos locales privados |
| AliExpress Canada | 🇨🇦 `CA` | Módulos locales privados |
| Digikala | 🇮🇷 `IR` | Módulo opcional; búsqueda en vivo aún sin verificar. |
| Mercado Libre / Livre | 🇦🇷 `AR` · 🇧🇷 `BR` · 🇨🇱 `CL` · 🇨🇴 `CO` · 🇪🇨 `EC` · 🇲🇽 `MX` · 🇵🇪 `PE` · 🇺🇾 `UY` | Solo enlace al navegador. |
| Shopee | 🇧🇷 `BR` · 🇮🇩 `ID` · 🇲🇾 `MY` · 🇵🇭 `PH` · 🇸🇬 `SG` · 🇹🇭 `TH` · 🇹🇼 `TW` · 🇻🇳 `VN` | Solo enlace al navegador. |
| Lazada | 🇮🇩 `ID` · 🇲🇾 `MY` · 🇵🇭 `PH` · 🇸🇬 `SG` · 🇹🇭 `TH` · 🇻🇳 `VN` | Solo enlace al navegador. |
| Noon | 🇦🇪 `AE` · 🇪🇬 `EG` · 🇸🇦 `SA` | Solo enlace al navegador. |
| Jumia | 🇪🇬 `EG` · 🇰🇪 `KE` · 🇳🇬 `NG` | Solo enlace al navegador. |
| Coupang | 🇰🇷 `KR` | Solo enlace al navegador. |
| Kaspi | 🇰🇿 `KZ` | Solo enlace al navegador. |
| Trendyol | 🇹🇷 `TR` | Solo enlace al navegador. |

### Próximos objetivos

Añadir tiendas de conveniencia en Taiwán y Tailandia, ampliar la oferta en India y probar la búsqueda directa en Coupang, Mercado Libre, Noon y Jumia. En Rusia y Japón queremos precisar la disponibilidad por tienda y distinguir precios normales de descuentos por fidelidad.

[Hoja de ruta comunitaria](docs/roadmap.md) · [Proponer un conector](.github/ISSUE_TEMPLATE/integration.md)

## Búsqueda mediante FaceToPlace Ecosystem MCP

Para buscar sin instalar el servidor local, conecta tu cliente MCP a `https://facetoplace.app/eco` (Streamable HTTP). Llama a `marketplace_search` con `{"platform":"ebay","query":"camera","limit":3}`. En Neron Agent la herramienta se llama `facetoplace_marketplace_search`.

Consulta el esquema activo para conocer las rutas disponibles. Algunas devuelven un enlace para el navegador local (`desktop_required`) en lugar de ofertas. [Configuración y ejemplos](docs/ecosystem.md). Para usar todas las herramientas, instala el servidor stdio local.

`list_regions()` → `list_platforms(country="IN", category="electronics")` → `search_region(country="IN", category="electronics", query="kettle")`

## Instalación

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

## Ejecución

```bash
PYTHONPATH=src .venv/bin/python -m marketplace_mcp.server
```

El servidor habla MCP por **stdio**. Solo el protocolo MCP va a stdout; los logs van a stderr.

### Llamar a una sola herramienta sin cliente

Cuando el servidor no está conectado a un cliente, usa el script runner (arranca el servidor por
stdio e imprime el resultado JSON):

```bash
# listar herramientas
.venv/bin/python scripts/mcp_call.py --list

# argumentos como JSON
.venv/bin/python scripts/mcp_call.py funpay_chips_lots '{"chip_id": 34, "server": "havens"}'

# argumentos como pares key=value (números/booleanos se convierten)
.venv/bin/python scripts/mcp_call.py funpay_gold server=havens limit=20
.venv/bin/python scripts/mcp_call.py search_plati query=diablo max_pages=1

# forzar tipo: key:str=, key:int=, key:float=, key:bool=, key:json=
.venv/bin/python scripts/mcp_call.py funpay_category_lots category_id=1217 contains:str=12
.venv/bin/python scripts/mcp_call.py plati_period_offers query=spotify months:float=12 enrich=15

# un único objeto JSON (flag --json)
.venv/bin/python scripts/mcp_call.py --json search_plati '{"query":"spotify","months":12}'
```

## Herramientas

| Herramienta | Qué hace |
|---|---|
| `search_plati(query, max_pages=2, months=None, enrich=25, nearest=False)` | Búsqueda en plati.market vía el público `search.ashx`. Se eliminan duplicados por `id`. Con `months` devuelve el precio de ese plazo (ver «Plazos de suscripción»). |
| `plati_period_offers(query, months=12, max_pages=1, enrich=25, nearest=False)` | Precios de plati para un plazo concreto (1/3/6/12/24 meses), del más barato. |
| `search_funpay(query, max_categories=3, limit=50, contains=None, months=None, sort="price")` | Busca secciones de FunPay por nombre de juego y luego lotes de la sección. `months` deja solo lotes con ese plazo; `sort` = `price`/`price_desc`. |
| `compare_offers(query, limit=10, max_pages=2, max_categories=3, months=None, exclude_noise=True)` | Combina ambas plataformas y devuelve lo mejor por score. `exclude_noise` descarta boosts/servicios; `months` mantiene el plazo requerido. |
| `funpay_lot_details(offer_id, reviews_limit=25)` | Detalles del lote en FunPay: **nombre del lote (`title`)**, tipo de suscripción, campos de la ficha, descripción completa y reseñas del vendedor (primera página). Devuelve `guarantee` / `guarantee_title` y marca `guarantee_mismatch` cuando título y descripción no coinciden. |
| `plati_lot_details(item_id, reviews_limit=10, reviews_page=1)` | Detalles del artículo en plati: descripción, precio, ventas, vendedor y reseñas. Además `price_rub`, `periods`, `option_groups` / `price_variants` (todas las opciones anidadas con precio final), `price_min_rub` / `price_max_rub`. Cuidado: el catálogo muestra «desde», el precio real del variante es mayor — ver `price_warning`. |
| `plati_lot_options(item_id)` | Solo las opciones anidadas de un artículo de plati: cada grupo y variante con su `price_rub` final y el recargo `modify` (p. ej. «+18 USD»). |
| `get_lot_details(platform, lot_id, reviews_limit=10)` | Detalles del lote en la plataforma elegida: `platform` = `funpay` o `plati`. |
| `funpay_categories(query, limit=50)` | Busca secciones de FunPay (juegos) por nombre; devuelve `id` para `funpay_category_lots`. |
| `funpay_category_lots(category_id, limit=50, contains=None, months=None, sort="price")` | Lotes de la sección de FunPay por `id`, del más barato. |
| `plati_categories(query="", limit=50)` | Busca categorías de plati (juegos) por nombre; devuelve `id` para `plati_category_lots`. |
| `plati_category_lots(game_id, id_c=0, page=1, rows=24)` | Lotes de una categoría de plati, paginados, precio en ₽ (del más barato). |
| `get_categories(platform, query="", limit=50)` | Categorías en la plataforma elegida: `platform` = `funpay` o `plati`. |
| `get_category_lots(platform, category_id, limit=50, contains=None, id_c=0, page=1, months=None, sort="price")` | Lotes de la categoría en la plataforma elegida. |
| `funpay_chips_categories(query="", limit=50)` | Categorías de moneda/oro de FunPay (`/chips/<id>/`) por nombre de juego; devuelve `id`. |
| `funpay_chips_lots(chip_id, server=None, limit=100)` | Lotes de moneda de FunPay por `id`, del más barato; `server` filtra por nombre de servidor. |
| `funpay_gold(server, chip_id=0, query="world of warcraft", limit=100)` | Oro/moneda de un servidor concreto en una llamada: elige la categoría y encuentra el servidor. |
| `list_platforms(include_external=True, country=None, category=None)` | Lista de plataformas: integradas (plati, funpay) **y MCP externos** — con acceso, divisa, estado y fuente. |
| `platform_info(platform)` | Descripción completa de la plataforma para el agente: acceso, autenticación, límites, capacidades, fuente. |
| `search_marketplace(query, platforms=None, limit=20)` | Busca en las plataformas integradas por defecto. Indica los identificadores para incluir MCP externos habilitados. |
| `compare_marketplace(query, platforms=None, limit=10, exclude_noise=True)` | Compara y clasifica las ofertas de las plataformas seleccionadas. |
| `external_servers(check=False)` | MCP externos de `config/external_servers.json`; `check=True` conecta y muestra sus herramientas. |
| `external_tools(server_id)` | Herramientas de un MCP externo (`tools/list`). |

Las consultas deben tener al menos 3 caracteres.

## MCP externos como plataformas

Los [módulos opcionales](docs/modules.md) ofrecen 50 perfiles de búsqueda, incluidos Ozon y eBay. Instala el módulo y activa los perfiles en una copia privada de `config/external_servers.json`. Están desactivados por defecto. Detectar una herramienta no garantiza acceso al catálogo en vivo.

```bash
# qué está configurado
.venv/bin/python scripts/mcp_call.py external_servers
# después de configurar y activar un proveedor de confianza
.venv/bin/python scripts/mcp_call.py external_servers check:bool=true
.venv/bin/python scripts/mcp_call.py external_tools server_id=ozon
# buscar en una plataforma externa (id de list_platforms)
.venv/bin/python scripts/mcp_call.py search_marketplace query=iphone platforms:json='["ozon"]'
```

Configura los proveedores de confianza en un perfil privado. Consulta el [ejemplo y las herramientas administrativas](docs/external-mcp.md). Los permisos del proveedor determinan las operaciones disponibles.

**HTTP 403 no significa que el catálogo esté vacío.** Comprueba los permisos y la disponibilidad regional. Consulta la [guía de errores, SOCKS5 por tienda y VPNBox](docs/network.md). El servidor no cambia de ruta automáticamente.

## Categorías y lotes de sección

Dos pasos: encontrar una categoría y luego obtener sus lotes.

- **FunPay.** `funpay_categories("steam")` devuelve secciones de Steam («Claves», «Cuentas con
  juegos», …) con `id`. `funpay_category_lots(id)` devuelve los lotes de la sección.
- **plati.** Las categorías son juegos del sitemap público `plati.market/games.xml`
  (`/games/<slug>/<id>/`). `plati_categories("chatgpt")` devuelve juegos con `id`;
  `plati_category_lots(id)` pagina los lotes de un juego vía el endpoint interno del catálogo
  `asp/block_goods_category_2.asp` (`id_c` — subcategoría dentro del juego, 0 = todas). Sin clave.
- **Comunes.** `get_categories` y `get_category_lots` hacen lo mismo para una plataforma elegida en
  una sola llamada.

## Detalles del lote y reseñas

- **plati.** `api.digiseller.com` (mismo motor) sirve públicamente los datos del artículo
  (`api/products/<id>/data`) y las reseñas (`api/reviews?seller_id=&product_id=`) como JSON, sin
  clave. Devuelve la descripción (HTML → texto), precio, ventas, conteo de reseñas buenas/malas y
  reseñas paginadas.
- **FunPay.** No hay API de reseñas paginada, así que los detalles vienen de la página del lote
  `/lots/offer?id=N`: campos de la ficha, descripción y reseñas del vendedor (normalmente ~25 por
  página). El precio en ₽ se lee del campo `price_guard`.

## Moneda y oro (FunPay `/chips/`)

El oro y la moneda de servidores privados viven en la sección «Moneda» de FunPay (`/chips/<id>/`),
no en las secciones de juegos. Tres herramientas lo cubren:

- `funpay_chips_categories("world of warcraft")` → categorías de moneda con `id` (p. ej. `34` =
  «World of Warcraft (Free) Gold»). La lista viene de los enlaces `/chips/<id>/` de la portada.
- `funpay_chips_lots(34, server="havens")` → lotes de la categoría filtrados por servidor
  (subcadena del nombre o su `id`), del más barato.
- `funpay_gold("havens")` → lo mismo en una llamada: encuentra la categoría de moneda de WoW
  (prueba `RU/EU`, `US`, `Free`, Classic, …) y devuelve lotes del servidor pedido.

Un lote de moneda contiene: `server`, `server_id`, `side` (facción), `seller_name`, `seller_id`,
`seller_reviews`, `amount` y `price_rub`. **Nota:** en algunas categorías el precio es «por 1 de
oro», en otras «por 1k»; la unidad se toma de la etiqueta y no se recalcula.

## Plazos de suscripción (periods)

Para buscar y comparar suscripciones por plazo en lugar del precio base:

- **plati.** La búsqueda (`search.ashx`) solo devuelve el precio base `initial`, que para algunos
  artículos es «cuenta nueva» o 1 mes. El precio real del plazo vive en las opciones del artículo.
  `plati_period_offers(query, months=12, enrich=25)` obtiene las opciones de los primeros `enrich`
  artículos y devuelve solo los que tienen el plazo exacto `months`, con precio para ese plazo
  (`period_price_rub`), del más barato. `nearest=True` toma el plazo más cercano si falta el exacto.
  `search_plati(query, months=12)` da el mismo resultado.
- **FunPay.** El plazo está en el título del lote, así que `months` en `search_funpay`,
  `funpay_category_lots`, `get_category_lots` filtra lotes por mención del plazo («12 months»,
  «1 year», «12 MONTHS», «полгода»). La lógica está en `src/marketplace_mcp/terms.py`.
- **Comunes.** `compare_offers(..., months=12)` conserva solo lotes con ese plazo.

**Avisos.** `enrich` limita la profundidad: si el plazo requerido no está entre los primeros
`enrich` artículos, no aparecerá — aumenta `enrich` (cada artículo es una petición a plati).
`compare_offers` con `months` filtra por título, pero el precio en su respuesta es el base
(`price_rub`); el precio exacto del plazo viene de `plati_period_offers`.

## Opciones anidadas y la trampa del «desde»

plati a menudo muestra un precio «desde» en el catálogo, mientras que el coste real depende de una
opción anidada (tipo de acceso, plan, plazo). Por ejemplo, el lote `6001598`: catálogo «desde
414 ₽», pero la opción «ChatGPT PLUS + CODEX» cuesta **2163 ₽** y «ChatGPT PRO 500 (50X)» —
**55 016 ₽**.

Cómo se calcula: el recargo del variante (`modify`, p. ej. `+18 USD`) se suma al precio base
**regular** `prices.default.RUB` (no al `prices.initial` con descuento mostrado en el catálogo),
convertido a `prices.default.RUB / prices.default.USD`. El resultado está en el `price_rub` de cada
variante.

- `plati_lot_options(item_id)` — solo opciones: grupos, variantes, `price_rub`, `modify`,
  `is_default`.
- `plati_lot_details(...)` añade `option_groups`, un `price_variants` plano,
  `price_min_rub`/`price_max_rub` y `price_warning` cuando el mínimo del variante supera el precio
  del catálogo.

Regla: no confíes en el precio del catálogo/búsqueda — usa el `price_rub` de un variante concreto.

## Cómo se calcula el score

`score = 0.7 × precio + 0.3 × confianza` (pesos en `src/marketplace_mcp/compare.py`).

- **Precio** — por rango entre todas las ofertas con precio en ₽. Más barato, más alto.
- **Confianza** — número de reseñas (FunPay) o ventas (plati), en percentiles dentro de su
  plataforma. Para FunPay se multiplica además por la valoración del vendedor / 5.
- Las ofertas sin precio en ₽ no se clasifican.

## Limitaciones

- La comparación solo clasifica precios en rublos. No hay conversión de divisas, pedidos ni pagos. Consulta la [arquitectura](docs/architecture.md).

- En FunPay no hay búsqueda de lotes, solo por juego y sección. Los lotes suelen estar en ruso, así
  que el filtro de texto `contains` es opcional.
- FunPay devuelve 429 con peticiones frecuentes. Pausa de 1.5 s, caché de sección 30 min (guardada
  en `.cache/`).
- `funpay.com/robots.txt` prohíbe `/*/offer` — páginas individuales de lote. `funpay_lot_details`
  solo obtiene un lote concreto por id (sin rastreo masivo).
- Las reseñas en la página del lote de FunPay son las del vendedor, solo la primera página; no hay
  API de reseñas aparte.
- Los lotes de categoría de plati se ordenan por precio dentro de la página; el servidor también
  devuelve el orden original del catálogo.
- Los datos del vendedor de plati (valoración con reseñas) requieren la clave de socio `guid_agent`.
  Sin clave, la valoración del vendedor en los lotes de categoría está vacía (precio y nombre del
  vendedor sí están).
- `compare_offers` con `exclude_noise=True` (por defecto) descarta boosts y servicios mediante una
  lista de exclusión en `compare.py` (`NOISE_PATTERNS`): «listens», «followers», «likes», más
  artículos «advice» y servicios «popularity»/«saves». Los tokens latinos se comparan por límites
  de palabra (así `views` no captura `reviews`); los cirílicos por raíz. La lista puede ampliarse;
  `exclude_noise=False` la desactiva.

## Tests

Offline, sobre fixtures guardadas (no se necesita red):

```bash
.venv/bin/python tests/run_tests.py
```

`tests/build_fixtures.py` construye fixtures recortadas a partir de respuestas guardadas de los
sitios.

## Requisitos

- Python 3.10+
- `mcp` (1.x) — servidor MCP.
- `funpayparsers==0.11.0` — parseo de lotes de FunPay. Se usa como dependencia; el código de la
  biblioteca no se incluye (licencia no declarada en su repositorio).

## Licencia

MIT — ver [LICENSE](LICENSE).
