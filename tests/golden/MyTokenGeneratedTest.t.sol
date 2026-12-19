// SPDX-License-Identifier: UNLICENSED
pragma solidity ^0.8.13;

import "forge-std/Test.sol";
import "../src/MyToken.sol";

contract MyTokenGeneratedTest is Test {
    MyToken internal target;

    function setUp() public {
        target = new MyToken();
    }

    function test_mint_success(address to, uint256 amount) public {
        address sender = makeAddr("sender");

        vm.assume((amount) > (0));
        vm.assume((to) != (address(0)));

        uint256 old_mint_1 = target.balanceOf(to);
        uint256 old_mint_2 = totalSupply;

        vm.prank(sender);
        target.mint(to, amount);

        assertEq(target.balanceOf(to), (old_mint_1) + (amount));
        assertEq(totalSupply, (old_mint_2) + (amount));
    }

    function test_mint_negative_1(address to, uint256 amount) public {
        address sender = makeAddr("sender");

        vm.assume((to) != (address(0)));
        vm.assume((amount) <= (0));

        uint256 old_mint_1 = target.balanceOf(to);
        uint256 old_mint_2 = totalSupply;

        vm.expectRevert();

        vm.prank(sender);
        target.mint(to, amount);

    }

    function test_mint_negative_2(address to, uint256 amount) public {
        address sender = makeAddr("sender");

        vm.assume((amount) > (0));
        vm.assume((to) == (address(0)));

        uint256 old_mint_1 = target.balanceOf(to);
        uint256 old_mint_2 = totalSupply;

        vm.expectRevert();

        vm.prank(sender);
        target.mint(to, amount);

    }

    function test_transfer_success(address to, uint256 amount) public {
        address sender = makeAddr("sender");

        vm.assume((amount) > (0));
        vm.assume((to) != (address(0)));

        target.mint(sender, (amount) + (1));

        uint256 old_transfer_1 = target.balanceOf(sender);
        uint256 old_transfer_2 = target.balanceOf(to);
        uint256 old_transfer_3 = totalSupply;

        vm.prank(sender);
        target.transfer(to, amount);

        assertEq(target.balanceOf(sender), (old_transfer_1) - (amount));
        assertEq(target.balanceOf(to), (old_transfer_2) + (amount));
        assertEq(totalSupply, old_transfer_3);
    }

    function test_transfer_negative_1(address to, uint256 amount) public {
        address sender = makeAddr("sender");

        vm.assume((to) != (address(0)));
        vm.assume((amount) <= (0));

        target.mint(sender, (amount) + (1));

        uint256 old_transfer_1 = target.balanceOf(sender);
        uint256 old_transfer_2 = target.balanceOf(to);
        uint256 old_transfer_3 = totalSupply;

        vm.expectRevert();

        vm.prank(sender);
        target.transfer(to, amount);

    }

    function test_transfer_negative_2(address to, uint256 amount) public {
        address sender = makeAddr("sender");

        vm.assume((amount) > (0));
        vm.assume((to) != (address(0)));
        vm.assume((target.balanceOf(sender)) < (amount));

        uint256 old_transfer_1 = target.balanceOf(sender);
        uint256 old_transfer_2 = target.balanceOf(to);
        uint256 old_transfer_3 = totalSupply;

        vm.expectRevert();

        vm.prank(sender);
        target.transfer(to, amount);

    }

    function test_transfer_negative_3(address to, uint256 amount) public {
        address sender = makeAddr("sender");

        vm.assume((amount) > (0));
        vm.assume((to) == (address(0)));

        target.mint(sender, (amount) + (1));

        uint256 old_transfer_1 = target.balanceOf(sender);
        uint256 old_transfer_2 = target.balanceOf(to);
        uint256 old_transfer_3 = totalSupply;

        vm.expectRevert();

        vm.prank(sender);
        target.transfer(to, amount);

    }

}
