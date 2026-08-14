# Project name
ShadowRFQ

# Selected bounty / track
1. Confidential Compute Apps
2. Interoperable Asset Products

# Short product description
ShadowRFQ is a private request-for-quote market for FXRP liquidity. Traders publish an RFQ on Flare, while liquidity providers submit prices that remain confidential inside Flare Confidential Compute. After the deadline, the confidential engine selects the best quote and reveals only the winner, execution price and a cryptographic commitment. Losing quotes stay private.

# Target users
- XRP/FXRP whales and treasury desks
- OTC desks
- Market makers and liquidity providers
- Wallets/DeFi applications that need private price discovery for larger trades

# Problem
Large on-chain trades leak intent. A public RFQ tells the market the user's direction and size, while public competing quotes expose LP pricing. That information can worsen execution and discourages institutional liquidity providers from competing aggressively.

# How ShadowRFQ uses Flare
The product uses Flare Confidential Compute as the private execution layer. The on-chain `ShadowRFQInstructionSender` submits CREATE_RFQ, SUBMIT_QUOTE and CLOSE_RFQ instructions to an FCC extension. The TEE holds quote data privately, applies deterministic clearing rules and returns the minimal close result. This cannot be replaced with a normal public smart contract without losing the core privacy property.

The product is designed around FXRP/USDT0 as its first settlement pair, linking XRP liquidity to Flare's interoperable-asset ecosystem. Atomic settlement is the next implementation milestone after the private price-discovery primitive.

# What was built
- RFQ domain model and deterministic clearing engine
- Quote privacy model: open RFQs expose count/commitments, not competitor prices
- BUY and SELL clearing modes
- Deterministic tie handling
- Requester/provider authorization rules
- Quote commitments
- Flare FCC `InstructionSender` Solidity contract
- Local HTTP demo
- Automated tests
- Architecture and threat model

# Technical architecture
1. Requester calls the Solidity instruction sender on Flare/Coston2.
2. FCC routes the instruction to the ShadowRFQ TEE extension.
3. LP quotes are stored only in confidential extension state.
4. Public state while open exposes metadata + quote count, not quote values.
5. At close, TEE selects best quote (lowest for BUY, highest for SELL).
6. Winner, winning price and commitment are revealed.
7. Roadmap: verify TEE close result on-chain and atomically settle FXRP/USDT0.

# Demo
The repository contains a dependency-free reference demo and test suite. Run:
`python -m unittest discover -s tests -v`
then `python demo/server.py`.

# Roadmap
- Deploy the FCC extension and instruction sender on Coston2
- Add verified TEE result relay to settlement contract
- Atomic FXRP/USDT0 settlement
- Quote revisions, baskets and minimum-fill constraints
- Confidential allowlists and institutional policy logic
- Integrate wallet/OTC front ends

# Why continue after the hackathon
Private price discovery is a reusable primitive rather than a one-off demo. The same architecture can power OTC FXRP execution, treasury swaps, private auctions, procurement, liquidation auctions and institutional routing where participants need public settlement but private competition.
