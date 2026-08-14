# ShadowRFQ

**Private price discovery for FXRP liquidity, powered by Flare Confidential Compute.**

ShadowRFQ is a sealed RFQ engine for large trades. A requester publishes the pair, amount and deadline on Flare. Liquidity providers submit quotes through an FCC InstructionSender. Quotes are designed to remain private inside the TEE while the RFQ is open. At close, the engine reveals only the winning provider, winning price and commitment.

## Hackathon tracks
- **Confidential Compute Apps** — primary track.
- **Interoperable Asset Products** — FXRP/USDT0 settlement roadmap.

## Why it matters
Large traders often do not want to broadcast size and direction before execution. Public quote competition can also reveal market makers' pricing. ShadowRFQ separates **public coordination** from **private price discovery**.

## Judge quickstart
```bash
python -m unittest discover -s tests -v
python demo/server.py
```

Then open `docs/index.html` for the interactive product demo.

See **[`docs/JUDGES.md`](docs/JUDGES.md)** for a 60-second evaluation path.

## Repository
- `contracts/ShadowRFQInstructionSender.sol` — Flare FCC on-chain instruction sender.
- `contracts/interfaces/` — minimal FCC registry interfaces used by the sender.
- `demo/engine.py` — dependency-free reference implementation of confidential clearing logic.
- `demo/server.py` — local HTTP demo.
- `tests/test_engine.py` — privacy, clearing, deadline and authorization tests.
- `docs/architecture.md` — architecture and threat model.
- `docs/FCC_COMPATIBILITY.md` — mapping to Flare's official FCC scaffold.
- `docs/index.html` — static interactive demo, ready for GitHub Pages.
- `submission/DORAHACKS.md` — hackathon submission copy.

## Core privacy property
Before close, the public view exposes only RFQ metadata and `quote_count`. It does **not** reveal competing providers or prices. After close, only the selected provider, winning price and winning quote commitment are returned.

## Example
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
Flare's FCC extension model routes on-chain instructions from a registered `InstructionSender` into extension business logic running inside a TEE. ShadowRFQ uses one operation namespace:

- `SHADOW_RFQ / CREATE_RFQ`
- `SHADOW_RFQ / SUBMIT_QUOTE`
- `SHADOW_RFQ / CLOSE_RFQ`

The Solidity contract and reference clearing engine are intentionally separated so the privacy and clearing semantics can be tested locally without requiring a funded wallet or live TEE infrastructure.

## Prototype status
**Implemented and tested:** RFQ state machine, quote confidentiality boundary, deterministic clearing, commitments, authorization, deadline rules, FCC InstructionSender, local HTTP demo and CI tests.

**Not claimed as complete:** live Coston2 TEE deployment and atomic FXRP/USDT0 settlement. Those require participant-owned testnet keys, C2FLR and FCC proxy/TEE registration infrastructure. Deployment steps are documented in `docs/DEPLOYMENT.md`.

## Vision
Public settlement. Private competition. Better execution.
