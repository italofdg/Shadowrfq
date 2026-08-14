# ShadowRFQ

**Private price discovery for FXRP liquidity, powered by Flare Confidential Compute.**

ShadowRFQ is a sealed RFQ engine for large trades. A requester publishes the pair, amount and deadline on Flare. Liquidity providers submit quotes through an FCC instruction sender. Quotes remain private inside the TEE while the RFQ is open. At close, the engine reveals only the winning provider, winning price and commitment.

## Hackathon tracks
- Confidential Compute Apps
- Interoperable Asset Products (FXRP/USDT0 settlement roadmap)

## Why it matters
Large traders often do not want to broadcast size and direction before execution. Public quote competition can also reveal market makers' pricing. ShadowRFQ separates **public coordination** from **private price discovery**.

## Repository
- `contracts/ShadowRFQInstructionSender.sol` — Flare FCC on-chain instruction sender, designed for the official FCE scaffold.
- `demo/engine.py` — dependency-free reference implementation of TEE business logic.
- `demo/server.py` — local HTTP demo.
- `tests/test_engine.py` — privacy/clearing/authorization tests.
- `docs/architecture.md` — architecture and threat model.
- `submission/DORAHACKS.md` — ready-to-paste hackathon submission.

## Run the reference demo
```bash
python -m unittest discover -s tests -v
python demo/server.py
```

Create an RFQ:
```bash
curl -X POST http://127.0.0.1:8080/rfq \
  -H 'content-type: application/json' \
  -d '{"rfq_id":"fxrp-001","requester":"0xBuyer","base_asset":"FXRP","quote_asset":"USDT0","amount":"10000","deadline":2000000000,"requester_buys":true}'
```

Submit two private quotes:
```bash
curl -X POST http://127.0.0.1:8080/quote -H 'content-type: application/json' -d '{"rfq_id":"fxrp-001","provider":"0xLP1","price":"2.15"}'
curl -X POST http://127.0.0.1:8080/quote -H 'content-type: application/json' -d '{"rfq_id":"fxrp-001","provider":"0xLP2","price":"2.10"}'
```

Until closing, `GET /rfq/fxrp-001` exposes the quote count but not prices/providers.

## FCC integration
Flare's official FCC scaffold routes on-chain instructions from an `InstructionSender` contract into an HTTP extension running within a TEE. `ShadowRFQInstructionSender.sol` follows that interface with `SHADOW_RFQ` operations for create, quote and close. The reference engine contains the domain logic to place inside the scaffold's extension handler.

## Status
Hackathon prototype. The reference engine and tests are complete; Coston2 deployment requires a participant wallet/private key and faucet funds and should be performed from the official Flare FCC scaffold.
