// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract Vault {
    mapping(address => uint256) public deposits;
    uint256 public totalDeposits;

    /*
        @spec deposit
        requires msg.value > 0;
        ensures deposits[msg.sender] == old(deposits[msg.sender]) + msg.value;
        ensures totalDeposits == old(totalDeposits) + msg.value;
        ensures address(this).balance == old(address(this).balance) + msg.value;
    */
    function deposit() public payable {
        require(msg.value > 0, "zero deposit");

        deposits[msg.sender] += msg.value;
        totalDeposits += msg.value;
    }

    /*
        @spec withdraw
        requires amount > 0;
        requires deposits[msg.sender] >= amount;
        ensures deposits[msg.sender] == old(deposits[msg.sender]) - amount;
        ensures totalDeposits == old(totalDeposits) - amount;
        ensures address(this).balance == old(address(this).balance) - amount;
    */
    function withdraw(uint256 amount) public {
        require(amount > 0, "zero amount");
        require(deposits[msg.sender] >= amount, "insufficient");

        deposits[msg.sender] -= amount;
        totalDeposits -= amount;
        payable(msg.sender).transfer(amount);
    }

    receive() external payable {}
}
