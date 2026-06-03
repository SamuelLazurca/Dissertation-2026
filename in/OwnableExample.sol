// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract OwnableExample {
    address public owner;

    constructor() {
        owner = msg.sender;
    }

    /*
        @spec transferOwnership
        requires msg.sender == owner;
        requires newOwner != address(0);
        ensures owner == newOwner;
        ensures old(owner) != owner;
    */
    function transferOwnership(address newOwner) public {
        require(msg.sender == owner, "not owner");
        require(newOwner != address(0), "zero address");

        owner = newOwner;
    }

    /*
        @spec onlyOwnerCheck
        requires msg.sender == owner;
        ensures owner == old(owner);
    */
    function onlyOwnerCheck() public view returns (address) {
        return owner;
    }
}
