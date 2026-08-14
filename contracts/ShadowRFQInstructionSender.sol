// SPDX-License-Identifier: MIT
pragma solidity ^0.8.27;

import {ITeeExtensionRegistry} from "./interfaces/ITeeExtensionRegistry.sol";
import {ITeeMachineRegistry} from "./interfaces/ITeeMachineRegistry.sol";

/// @title ShadowRFQInstructionSender
/// @notice On-chain entry point for private RFQs executed in Flare Confidential Compute.
/// @dev Designed as a drop-in customization of Flare's official fce-extension-scaffold.
contract ShadowRFQInstructionSender {
    bytes32 public constant OP_TYPE_RFQ = bytes32("SHADOW_RFQ");
    bytes32 public constant OP_COMMAND_CREATE = bytes32("CREATE_RFQ");
    bytes32 public constant OP_COMMAND_QUOTE = bytes32("SUBMIT_QUOTE");
    bytes32 public constant OP_COMMAND_CLOSE = bytes32("CLOSE_RFQ");

    ITeeExtensionRegistry public immutable TEE_EXTENSION_REGISTRY;
    ITeeMachineRegistry public immutable TEE_MACHINE_REGISTRY;
    uint256 private constant FIRST_PUBLIC_EXTENSION_ID = 0x10000;
    uint256 private _extensionId;

    struct CreateRFQMessage {
        bytes32 rfqId;
        address requester;
        bytes32 baseAsset;
        bytes32 quoteAsset;
        uint256 amountE8;
        uint64 deadline;
        bool requesterBuys;
    }

    struct QuoteMessage {
        bytes32 rfqId;
        address provider;
        uint256 priceE8;
    }

    struct CloseRFQMessage {
        bytes32 rfqId;
        address requester;
    }

    event RFQInstructionSent(bytes32 indexed rfqId, bytes32 indexed command, address indexed actor);

    constructor(ITeeExtensionRegistry teeExtensionRegistry, ITeeMachineRegistry teeMachineRegistry) {
        require(address(teeExtensionRegistry) != address(0), "zero extension registry");
        require(address(teeMachineRegistry) != address(0), "zero machine registry");
        require(address(teeExtensionRegistry).code.length > 0, "extension registry has no code");
        require(address(teeMachineRegistry).code.length > 0, "machine registry has no code");
        TEE_EXTENSION_REGISTRY = teeExtensionRegistry;
        TEE_MACHINE_REGISTRY = teeMachineRegistry;
    }

    function setExtensionId() external {
        require(_extensionId == 0, "extension id already set");
        uint256 c = TEE_EXTENSION_REGISTRY.nextPublicExtensionId();
        for (uint256 i = FIRST_PUBLIC_EXTENSION_ID; i < c; ++i) {
            if (TEE_EXTENSION_REGISTRY.getTeeExtensionInstructionsSender(i) == address(this)) {
                _extensionId = i;
                return;
            }
        }
        revert("extension id not found");
    }

    function createRFQ(
        bytes32 rfqId,
        bytes32 baseAsset,
        bytes32 quoteAsset,
        uint256 amountE8,
        uint64 deadline,
        bool requesterBuys
    ) external payable {
        require(deadline > block.timestamp, "deadline in past");
        require(amountE8 > 0, "zero amount");
        _send(
            OP_COMMAND_CREATE,
            abi.encode(CreateRFQMessage(rfqId, msg.sender, baseAsset, quoteAsset, amountE8, deadline, requesterBuys)),
            rfqId
        );
    }

    function submitQuote(bytes32 rfqId, uint256 priceE8) external payable {
        require(priceE8 > 0, "zero price");
        _send(OP_COMMAND_QUOTE, abi.encode(QuoteMessage(rfqId, msg.sender, priceE8)), rfqId);
    }

    function closeRFQ(bytes32 rfqId) external payable {
        _send(OP_COMMAND_CLOSE, abi.encode(CloseRFQMessage(rfqId, msg.sender)), rfqId);
    }

    function _send(bytes32 command, bytes memory message, bytes32 rfqId) internal {
        address[] memory teeIds = TEE_MACHINE_REGISTRY.getRandomTeeIds(_getExtensionId(), 1);
        address[] memory cosigners = new address[](0);
        ITeeExtensionRegistry.TeeInstructionParams memory params = ITeeExtensionRegistry.TeeInstructionParams({
            opType: OP_TYPE_RFQ,
            opCommand: command,
            message: message,
            cosigners: cosigners,
            cosignersThreshold: 0,
            claimBackAddress: msg.sender
        });
        TEE_EXTENSION_REGISTRY.sendInstructions{value: msg.value}(teeIds, params);
        emit RFQInstructionSent(rfqId, command, msg.sender);
    }

    function _getExtensionId() internal view returns (uint256) {
        require(_extensionId != 0, "extension id is not set");
        return _extensionId;
    }
}
