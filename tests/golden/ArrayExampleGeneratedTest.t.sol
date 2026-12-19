// SPDX-License-Identifier: UNLICENSED
pragma solidity ^0.8.13;

import "forge-std/Test.sol";
import "../src/ArrayExample.sol";

contract ArrayExampleGeneratedTest is Test {
    ArrayExample internal target;

    function setUp() public {
        target = new ArrayExample();
    }

    function test_pushValue_success(uint256 x) public {
        address sender = makeAddr("sender");

        vm.assume((x) > (0));

        uint256 old_pushValue_1 = values.length;

        vm.prank(sender);
        target.pushValue(x);

        assertEq(values.length, (old_pushValue_1) + (1));
        assertEq(target.values((values.length) - (1)), x);
    }

    function test_pushValue_negative_1(uint256 x) public {
        address sender = makeAddr("sender");

        vm.assume((x) <= (0));

        uint256 old_pushValue_1 = values.length;

        vm.expectRevert();

        vm.prank(sender);
        target.pushValue(x);

    }

    function test_popValue_success() public {
        address sender = makeAddr("sender");

        vm.assume((values.length) > (0));

        uint256 old_popValue_1 = values.length;

        vm.prank(sender);
        target.popValue();

        assertEq(values.length, (old_popValue_1) - (1));
    }

    function test_popValue_negative_1() public {
        address sender = makeAddr("sender");

        vm.assume((values.length) <= (0));

        uint256 old_popValue_1 = values.length;

        vm.expectRevert();

        vm.prank(sender);
        target.popValue();

    }

}
