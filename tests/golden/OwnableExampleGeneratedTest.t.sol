// SPDX-License-Identifier: UNLICENSED
pragma solidity ^0.8.13;

import "forge-std/Test.sol";
import "../src/OwnableExample.sol";

contract OwnableExampleGeneratedTest is Test {
    OwnableExample internal target;

    function setUp() public {
        target = new OwnableExample();
    }

    function test_transferOwnership_success(address newOwner) public {
        address sender = makeAddr("sender");

        vm.assume((sender) == (owner));
        vm.assume((newOwner) != (address(0)));

        uint256 old_transferOwnership_1 = owner;

        vm.prank(sender);
        target.transferOwnership(newOwner);

        assertEq(owner, newOwner);
        assertTrue((old_transferOwnership_1) != (owner));
    }

    function test_transferOwnership_negative_1(address newOwner) public {
        address sender = makeAddr("sender");

        vm.assume((newOwner) != (address(0)));
        vm.assume((sender) != (owner));

        uint256 old_transferOwnership_1 = owner;

        vm.expectRevert();

        vm.prank(sender);
        target.transferOwnership(newOwner);

    }

    function test_transferOwnership_negative_2(address newOwner) public {
        address sender = makeAddr("sender");

        vm.assume((sender) == (owner));
        vm.assume((newOwner) == (address(0)));

        uint256 old_transferOwnership_1 = owner;

        vm.expectRevert();

        vm.prank(sender);
        target.transferOwnership(newOwner);

    }

    function test_onlyOwnerCheck_success() public {
        address sender = makeAddr("sender");

        vm.assume((sender) == (owner));

        uint256 old_onlyOwnerCheck_1 = owner;

        vm.prank(sender);
        target.onlyOwnerCheck();

        assertEq(owner, old_onlyOwnerCheck_1);
    }

    function test_onlyOwnerCheck_negative_1() public {
        address sender = makeAddr("sender");

        vm.assume((sender) != (owner));

        uint256 old_onlyOwnerCheck_1 = owner;

        vm.expectRevert();

        vm.prank(sender);
        target.onlyOwnerCheck();

    }

}
