// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract ArrayExample {
    uint256[] public values;

    /*
        @spec pushValue
        requires x > 0;
        ensures values.length == old(values.length) + 1;
        ensures values[values.length - 1] == x;
    */
    function pushValue(uint256 x) public {
        require(x > 0, "x must be positive");
        values.push(x);
    }

    /*
        @spec popValue
        requires values.length > 0;
        ensures values.length == old(values.length) - 1;
    */
    function popValue() public {
        require(values.length > 0, "empty");
        values.pop();
    }
}
