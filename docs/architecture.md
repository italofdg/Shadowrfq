# ShadowRFQ Architecture

## Problem
Public order books and public RFQ systems expose trading intent before execution. For large XRP/FXRP trades this can leak size, direction, and liquidity-provider pricing, creating information leakage and adverse selection.

## Design
1. **On-chain request** — requester creates an RFQ through `ShadowRFQInstructionSender` on Flare/Coston2.
2. **Confidential quote intake** — liquidity providers submit quotes through the same contract. The Flare TEE infrastructure routes instructions to a ShadowRFQ compute extension.
3. **TEE-only state** — provider identity and quote price are held inside the confidential extension. Open-RFQ public state exposes metadata, quote count, and per-submission commitment only.
4. **Deterministic clearing** — after deadline, the TEE chooses the lowest quote for BUY RFQs or highest quote for SELL RFQs. Earliest timestamp is the deterministic tie-breaker.
5. **Minimal reveal** — only winner, winning price, quote count, and winning commitment are returned on close. Losing quotes remain confidential.
6. **Settlement path** — production version settles FXRP/USDT0 on Flare after the close result is relayed/verified; the hackathon prototype focuses on the private price-discovery primitive.

## Why Flare
Flare Confidential Compute is not decorative in this design: without a TEE, the application cannot preserve quote secrecy while still computing a verifiable winner. FXRP gives the product a concrete interoperable XRP use case on Flare.

## Threat model
- Requester must not see quotes before close.
- Liquidity providers must not see competitor quotes.
- A provider cannot submit more than one quote per RFQ in the reference engine.
- Requester cannot quote their own RFQ.
- Only the requester can close an RFQ.
- Commitments make the revealed winning quote linkable to its accepted submission without exposing losing quotes.

## Next steps
- Complete the official FCC scaffold adapter and Coston2 deployment.
- Add TEE result signature/attestation verification before settlement.
- Atomic FXRP/USDT0 settlement and optional escrow.
- Quote revision policy and multi-asset baskets.
- Institutional allowlists and policy rules inside confidential compute.
