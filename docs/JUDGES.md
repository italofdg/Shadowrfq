# ShadowRFQ — Judge Quickstart

## 60-second evaluation

1. Read the problem statement in the root `README.md`.
2. Run `python -m unittest discover -s tests -v` — no dependencies required.
3. Open `docs/index.html` (or `web/index.html`) to see the interactive sealed-quote demo.
4. Inspect `contracts/ShadowRFQInstructionSender.sol` for the Flare FCC instruction gateway.
5. Read `docs/architecture.md` for threat model and privacy boundary.

## What is implemented

- Sealed RFQ state machine for BUY and SELL requests.
- Confidential quote storage in the reference TEE engine.
- Deterministic best-price selection and tie-breaking.
- Quote commitments without public quote leakage.
- Requester/provider authorization checks.
- Duplicate quote protection and deadline enforcement.
- Solidity FCC InstructionSender using `SHADOW_RFQ` operations.
- Dependency-free local HTTP demo and automated tests.

## FCC mapping

| Layer | ShadowRFQ |
|---|---|
| Solidity OP type | `SHADOW_RFQ` |
| Commands | `CREATE_RFQ`, `SUBMIT_QUOTE`, `CLOSE_RFQ` |
| On-chain gateway | `ShadowRFQInstructionSender.sol` |
| Confidential business logic | `demo/engine.py` |
| Target runtime | Flare Confidential Compute TEE extension |
| First asset pair | FXRP / USDT0 |

## Honest prototype boundary

The hackathon repository implements and tests the confidential clearing logic and the on-chain FCC instruction gateway. A participant-funded Coston2 deployment and full TEE/proxy registration are documented as the next deployment step; the repository does not claim a live testnet deployment that has not been performed.
