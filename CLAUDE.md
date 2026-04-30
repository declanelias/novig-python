# Novig Python CLI

## Project Overview
Interactive CLI for the Novig sports-betting exchange API (EMM v2).
Mirrors the architecture of `../polymarket-python/`.

## Architecture Principles

### Self-Documenting Code
- Every meaningful operation lives in a named function.
- `main()` is skeletal: authenticate -> create client -> start shell.
- Comments are reserved for *why*, never *what*.

### Modularity & Encapsulation
- One file = one responsibility. No file exceeds ~200 lines.
- `flows/` contains user interaction workflows; `display.py` owns Rich formatting.

### Extensibility
- New features slot in without modifying existing code.
- Config and constants live in `config.py`.

### Code Style
- Python 3.10+ (match statements, type hints).
- Type hints on all function signatures.
- Small functions. If a function does two things, it's two functions.

## API Reference (Novig EMM v2)

### Auth
OAuth2 client credentials flow via `auth.py`.
Env vars: `NOVIG_CLIENT_ID`, `NOVIG_CLIENT_SECRET`, `NOVIG_ENV` (QA/PROD).

### Key Endpoints
- `GET /nbx/v2/emm/account/balance` -- balance, openPositionCost, openOrderCost, credit
- `GET /nbx/v2/emm/markets/open?marketType=MONEY&league=NBA` -- open markets
- `GET /nbx/v2/emm/markets/{marketId}` -- single market
- `GET /nbx/v2/emm/book/{marketId}` -- order book with outcome ladders
- `GET /nbx/v2/emm/orders/all` -- all orders with filters
- `POST /nbx/v2/emm/orders/place` -- place single order
- `POST /nbx/v2/emm/orders/batch` -- batch place orders
- `DELETE /nbx/v2/emm/kill` -- cancel all open orders

### Data Structures
- **Market**: id, description, type, strike, volume, status, isConsensus, event{game{league, homeTeam, awayTeam}}, outcomes[{id, status, index}]
- **Order**: id, marketId, outcomeId, price (0-1 probability), qty (min currency units), originalQty, currency (CASH/COIN), status, timestamp, flags
- **Balance**: balance, openPositionCost, openOrderCost, credit, currency

### Order Parameters
- `price`: decimal probability (0.001 - 0.999)
- `qty`: positive int, minimal currency units (CASH: 1 unit = $0.01, COIN: 1 unit = 1 coin)
- `tif`: GTC, GTT, IOC, FOK
- `ttl`: milliseconds (required for GTT)
- `flags`: max 8 chars metadata

## Rules
- No 1000-line files. Ever.
- Every public function gets a type-hinted signature.
- Keep `main()` skeletal.
