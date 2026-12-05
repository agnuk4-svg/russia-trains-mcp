# russia-trains — MCP server for Russian railway tickets

**Live remote MCP server** that lets AI agents search Russian trains: schedule, prices, car classes, free-seat counts — with booking links back to [TiketiX](https://tiketix.ru).

- **MCP endpoint:** `https://tiketix.ru/mcp` (Streamable HTTP, no auth, no API key)
- **Discovery manifest:** `https://tiketix.ru/.well-known/mcp.json`
- **Data:** real-time RZD schedule & tariffs via the official UFS partner API

## Tools

### `search_trains`

| arg | type | description |
|-----|------|-------------|
| `from` | string | departure city, Russian or slug (`Москва` / `moskva`) |
| `to` | string | arrival city |
| `date` | string | `YYYY-MM-DD`, optional — defaults to tomorrow |

Returns top trains sorted by price:

```json
{
  "route": {"from": "Казань", "to": "Москва", "date": "2026-12-15"},
  "total_found": 9,
  "trains": [{
    "train": "127Э", "departure": "16:20", "arrival": "04:50",
    "duration": "12 ч 30 м", "price_from_rub": 1886,
    "buy_url": "https://tiketix.ru/poezda/kazan/moskva/?date=15.12.2026&utm_source=mcp&train=127%D0%AD",
    "cars": [{"car_no": 0, "class": "2С", "price_rub": 1886, "free_seats": 117}]
  }],
  "booking": {"buy_url": "https://tiketix.ru/poezda/kazan/moskva/?date=15.12.2026&utm_source=mcp"}
}
```

Each train's `buy_url` opens the booking page with **that train's seat map
already expanded** (`&train=` deep link) — one click from the answer to
choosing seats. The route-level `booking.buy_url` shows all trains.

48 major Russian cities are supported; city names are matched in any case form («из Казани», «в Сочи»).

## Quick test (no client needed)

```bash
curl -X POST https://tiketix.ru/mcp \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{
        "name":"search_trains",
        "arguments":{"from":"казань","to":"москва","date":"2026-12-15"}}}'
```

## Connect your agent

### Claude Desktop / any client with `mcpServers` config

```json
{
  "mcpServers": {
    "russia-trains": { "url": "https://tiketix.ru/mcp" }
  }
}
```

### Python (official `mcp` SDK)

```python
from mcp.client.streamable_http import streamablehttp_client
from mcp import ClientSession

async with streamablehttp_client("https://tiketix.ru/mcp") as (r, w, _):
    async with ClientSession(r, w) as s:
        await s.initialize()
        res = await s.call_tool("search_trains",
                                {"from": "спб", "to": "сочи"})
        print(res.structuredContent)
```

### LangChain / OpenAI function-calling

The tool JSON-schema from `tools/list` can be pasted directly into
`functions=[...]` — see `schema.json` in this repo.

## Booking model

This server is a **search front-end**. The agent finds trains and shows
`buy_url` to the user; booking and payment happen on the TiketiX website
through the official RZD/UFS checkout. The agent never needs payment
credentials, and the user keeps full control of the purchase.

## Limits & etiquette

- 20 requests/min per IP (`429` + `Retry-After` when exceeded)
- train results are cached 90 s server-side
- please send a real `clientInfo.name` in `initialize` so we can debug together

## License

Client examples and schemas in this repo: MIT.
The hosted service is operated by TiketiX; terms of use apply to
`tiketix.ru`.
