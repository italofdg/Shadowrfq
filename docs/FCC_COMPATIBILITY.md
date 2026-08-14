# FCC scaffold compatibility

ShadowRFQ follows the Flare Confidential Compute extension pattern documented by Flare:

1. Users call a registered Solidity `InstructionSender`.
2. The sender selects a TEE with `TeeMachineRegistry.getRandomTeeIds`.
3. It submits a `TeeInstructionParams` payload to `TeeExtensionRegistry.sendInstructions`.
4. The extension routes by matching `opType` and `opCommand` values.
5. Confidential business logic runs inside the TEE and returns only the minimum result needed on-chain.

## Operation namespace

- `opType`: `SHADOW_RFQ`
- `CREATE_RFQ`: create public RFQ metadata and private state container.
- `SUBMIT_QUOTE`: accept a provider quote into confidential state.
- `CLOSE_RFQ`: select the best quote and reveal only the winner, price, and commitment.

The local Python engine is deliberately dependency-free so judges can validate business semantics quickly. For production, these handlers are intended to be placed into Flare's official `fce-extension-scaffold` handler layer while keeping the Solidity operation constants identical.
