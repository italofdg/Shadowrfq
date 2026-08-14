// SPDX-License-Identifier: MIT
pragma solidity ^0.8.27;

/// @notice Minimal interface required to select TEE machines for an FCC extension.
interface ITeeMachineRegistry {
    function getRandomTeeIds(uint256 extensionId, uint256 count)
        external
        view
        returns (address[] memory);
}
