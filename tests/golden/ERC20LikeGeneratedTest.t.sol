// SPDX-License-Identifier: UNLICENSED
pragma solidity ^0.8.13;

import "forge-std/Test.sol";
import "../src/ERC20Like.sol";

contract ERC20LikeGeneratedTest is Test {
    ERC20Like internal target;

    function setUp() public {
        target = new ERC20Like();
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

    function test_approve_success(address spender, uint256 amount) public {
        address sender = makeAddr("sender");

        vm.assume((spender) != (address(0)));

        uint256 old_approve_1 = target.balanceOf(sender);
        uint256 old_approve_2 = totalSupply;

        vm.prank(sender);
        target.approve(spender, amount);

        assertEq(target.allowance(sender, spender), amount);
        assertEq(target.balanceOf(sender), old_approve_1);
        assertEq(totalSupply, old_approve_2);
    }

    function test_approve_negative_1(address spender, uint256 amount) public {
        address sender = makeAddr("sender");

        vm.assume((spender) == (address(0)));

        uint256 old_approve_1 = target.balanceOf(sender);
        uint256 old_approve_2 = totalSupply;

        vm.expectRevert();

        vm.prank(sender);
        target.approve(spender, amount);

    }

    function test_transferFrom_success(address from, address to, uint256 amount) public {
        address sender = makeAddr("sender");

        vm.assume((from) != (address(0)));
        vm.assume((to) != (address(0)));
        vm.assume((amount) > (0));

        vm.prank(sender);
        target.approve(sender, (amount) + (1));
        target.mint(sender, (amount) + (1));

        uint256 old_transferFrom_1 = target.allowance(from, sender);
        uint256 old_transferFrom_2 = target.balanceOf(from);
        uint256 old_transferFrom_3 = target.balanceOf(to);
        uint256 old_transferFrom_4 = totalSupply;

        vm.prank(sender);
        target.transferFrom(from, to, amount);

        assertEq(target.allowance(from, sender), (old_transferFrom_1) - (amount));
        assertEq(target.balanceOf(from), (old_transferFrom_2) - (amount));
        assertEq(target.balanceOf(to), (old_transferFrom_3) + (amount));
        assertEq(totalSupply, old_transferFrom_4);
    }

    function test_transferFrom_negative_1(address from, address to, uint256 amount) public {
        address sender = makeAddr("sender");

        vm.assume((to) != (address(0)));
        vm.assume((amount) > (0));
        vm.assume((from) == (address(0)));

        vm.prank(sender);
        target.approve(sender, (amount) + (1));
        target.mint(sender, (amount) + (1));

        uint256 old_transferFrom_1 = target.allowance(from, sender);
        uint256 old_transferFrom_2 = target.balanceOf(from);
        uint256 old_transferFrom_3 = target.balanceOf(to);
        uint256 old_transferFrom_4 = totalSupply;

        vm.expectRevert();

        vm.prank(sender);
        target.transferFrom(from, to, amount);

    }

    function test_transferFrom_negative_2(address from, address to, uint256 amount) public {
        address sender = makeAddr("sender");

        vm.assume((from) != (address(0)));
        vm.assume((amount) > (0));
        vm.assume((to) == (address(0)));

        vm.prank(sender);
        target.approve(sender, (amount) + (1));
        target.mint(sender, (amount) + (1));

        uint256 old_transferFrom_1 = target.allowance(from, sender);
        uint256 old_transferFrom_2 = target.balanceOf(from);
        uint256 old_transferFrom_3 = target.balanceOf(to);
        uint256 old_transferFrom_4 = totalSupply;

        vm.expectRevert();

        vm.prank(sender);
        target.transferFrom(from, to, amount);

    }

    function test_transferFrom_negative_3(address from, address to, uint256 amount) public {
        address sender = makeAddr("sender");

        vm.assume((from) != (address(0)));
        vm.assume((to) != (address(0)));
        vm.assume((amount) <= (0));

        vm.prank(sender);
        target.approve(sender, (amount) + (1));
        target.mint(sender, (amount) + (1));

        uint256 old_transferFrom_1 = target.allowance(from, sender);
        uint256 old_transferFrom_2 = target.balanceOf(from);
        uint256 old_transferFrom_3 = target.balanceOf(to);
        uint256 old_transferFrom_4 = totalSupply;

        vm.expectRevert();

        vm.prank(sender);
        target.transferFrom(from, to, amount);

    }

    function test_transferFrom_negative_4(address from, address to, uint256 amount) public {
        address sender = makeAddr("sender");

        vm.assume((from) != (address(0)));
        vm.assume((to) != (address(0)));
        vm.assume((amount) > (0));
        vm.assume((target.allowance(from, sender)) < (amount));

        target.mint(sender, (amount) + (1));

        uint256 old_transferFrom_1 = target.allowance(from, sender);
        uint256 old_transferFrom_2 = target.balanceOf(from);
        uint256 old_transferFrom_3 = target.balanceOf(to);
        uint256 old_transferFrom_4 = totalSupply;

        vm.expectRevert();

        vm.prank(sender);
        target.transferFrom(from, to, amount);

    }

    function test_transferFrom_negative_5(address from, address to, uint256 amount) public {
        address sender = makeAddr("sender");

        vm.assume((from) != (address(0)));
        vm.assume((to) != (address(0)));
        vm.assume((amount) > (0));
        vm.assume((target.balanceOf(from)) < (amount));

        vm.prank(sender);
        target.approve(sender, (amount) + (1));

        uint256 old_transferFrom_1 = target.allowance(from, sender);
        uint256 old_transferFrom_2 = target.balanceOf(from);
        uint256 old_transferFrom_3 = target.balanceOf(to);
        uint256 old_transferFrom_4 = totalSupply;

        vm.expectRevert();

        vm.prank(sender);
        target.transferFrom(from, to, amount);

    }

}
