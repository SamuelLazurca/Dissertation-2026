// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract ERC20Like {
    mapping(address => uint256) public balanceOf;
    mapping(address => mapping(address => uint256)) public allowance;
    uint256 public totalSupply;

    /*
        @spec transfer
        requires amount > 0;
        requires balanceOf[msg.sender] >= amount;
        requires to != address(0);
        ensures balanceOf[msg.sender] == old(balanceOf[msg.sender]) - amount;
        ensures balanceOf[to] == old(balanceOf[to]) + amount;
        ensures totalSupply == old(totalSupply);
    */
    function transfer(address to, uint256 amount) public returns (bool) {
        require(balanceOf[msg.sender] >= amount, "not enough");
        require(to != address(0), "zero address");

        balanceOf[msg.sender] -= amount;
        balanceOf[to] += amount;
        return true;
    }

    /*
        @spec approve
        requires spender != address(0);
        ensures allowance[msg.sender][spender] == amount;
        ensures balanceOf[msg.sender] == old(balanceOf[msg.sender]);
        ensures totalSupply == old(totalSupply);
    */
    function approve(address spender, uint256 amount) public returns (bool) {
        allowance[msg.sender][spender] = amount;
        return true;
    }

    /*
        @spec transferFrom
        requires from != address(0);
        requires to != address(0);
        requires amount > 0;
        requires allowance[from][msg.sender] >= amount;
        requires balanceOf[from] >= amount;
        ensures allowance[from][msg.sender] == old(allowance[from][msg.sender]) - amount;
        ensures balanceOf[from] == old(balanceOf[from]) - amount;
        ensures balanceOf[to] == old(balanceOf[to]) + amount;
        ensures totalSupply == old(totalSupply);
    */
    function transferFrom(
        address from,
        address to,
        uint256 amount
    ) public returns (bool) {
        require(allowance[from][msg.sender] >= amount, "not allowed");
        require(balanceOf[from] >= amount, "not enough");
        require(to != address(0), "zero address");

        allowance[from][msg.sender] -= amount;
        balanceOf[from] -= amount;
        balanceOf[to] += amount;
        return true;
    }
}
