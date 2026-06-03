// SPDX-License-Identifier: UNLICENSED
pragma solidity ^0.8.13;

contract MyToken {
    mapping(address => uint256) public balanceOf;
    uint256 public totalSupply;

    /*
    @spec
    requires amount > 0;
    requires to != address(0);
    ensures balanceOf[to] == old(balanceOf[to]) + amount;
    ensures totalSupply == old(totalSupply) + amount;
    */
    function mint(address to, uint256 amount) public {
        balanceOf[to] += amount;
        totalSupply += amount;
    }

    /*
    @spec transfer
    requires amount > 0;
    requires balanceOf[msg.sender] >= amount;
    requires to != address(0);
    ensures balanceOf[msg.sender] == old(balanceOf[msg.sender]) - amount;
    ensures balanceOf[to] == old(balanceOf[to]) + amount;
    ensures totalSupply == old(totalSupply);
    */
    function transfer(address to, uint256 amount) public {
        require(balanceOf[msg.sender] >= amount, "not enough");

        balanceOf[msg.sender] -= amount;
        balanceOf[to] += amount;
    }
}
