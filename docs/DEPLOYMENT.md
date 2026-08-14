# Deployment checklist

The code package is designed so the only credential-bound steps are performed by the participant.

## 1. GitHub
Create a public repository named `shadowrfq` and upload this package.

## 2. FCC scaffold integration
Use Flare's official `flare-foundation/fce-extension-scaffold` as the deployment base. Replace its `contracts/InstructionSender.sol` with `contracts/ShadowRFQInstructionSender.sol`, then map the reference engine's CREATE/QUOTE/CLOSE business rules into the chosen scaffold language handler.

## 3. Coston2 wallet
Use a fresh hackathon wallet. Never paste the private key into ChatGPT or commit it. Put it only in the local scaffold `.env` as documented by Flare.

## 4. Faucet + deploy
Fund the wallet with Coston2 test tokens from Flare's faucet, then run the official scaffold setup/deployment flow. Record:
- InstructionSender contract address
- extension ID
- public proxy URL
- test transaction hashes

## 5. Demo link
For the static prototype, publish `web/` using GitHub Pages or any static host. The page is deliberately labeled as a prototype and does not claim to be the live TEE deployment.

## 6. DoraHacks
Paste `submission/DORAHACKS.md`, add the public GitHub repo, demo URL, and any Coston2 addresses/transactions generated above.
