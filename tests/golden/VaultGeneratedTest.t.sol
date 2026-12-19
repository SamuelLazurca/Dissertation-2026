// SPDX-License-Identifier: UNLICENSED
pragma solidity ^0.8.13;

import "forge-std/Test.sol";
import "../src/Vault.sol";

contract VaultGeneratedTest is Test {
    Vault internal target;

    function setUp() public {
        target = new Vault();
    }

    function test_deposit_success() public {
        address sender = makeAddr("sender");

        vm.assume((msg.value) > (0));

        uint256 old_deposit_1 = target.deposits(sender);
        uint256 old_deposit_2 = totalDeposits;
        uint256 old_deposit_3 = address(this).balance;

        vm.prank(sender);
        target.deposit();

        assertEq(target.deposits(sender), (old_deposit_1) + (msg.value));
        assertEq(totalDeposits, (old_deposit_2) + (msg.value));
        assertEq(address(this).balance, (old_deposit_3) + (msg.value));
    }

    function test_deposit_negative_1() public {
        address sender = makeAddr("sender");

        vm.assume((msg.value) <= (0));

        uint256 old_deposit_1 = target.deposits(sender);
        uint256 old_deposit_2 = totalDeposits;
        uint256 old_deposit_3 = address(this).balance;

        vm.expectRevert();

        vm.prank(sender);
        target.deposit();

    }

    function test_withdraw_success(uint256 amount) public {
        address sender = makeAddr("sender");

        vm.assume((amount) > (0));
        vm.assume((target.deposits(sender)) >= (amount));

        uint256 old_withdraw_1 = target.deposits(sender);
        uint256 old_withdraw_2 = totalDeposits;
        uint256 old_withdraw_3 = address(this).balance;

        vm.prank(sender);
        target.withdraw(amount);

        assertEq(target.deposits(sender), (old_withdraw_1) - (amount));
        assertEq(totalDeposits, (old_withdraw_2) - (amount));
        assertEq(address(this).balance, (old_withdraw_3) - (amount));
    }

    function test_withdraw_negative_1(uint256 amount) public {
        address sender = makeAddr("sender");

        vm.assume((target.deposits(sender)) >= (amount));
        vm.assume((amount) <= (0));

        uint256 old_withdraw_1 = target.deposits(sender);
        uint256 old_withdraw_2 = totalDeposits;
        uint256 old_withdraw_3 = address(this).balance;

        vm.expectRevert();

        vm.prank(sender);
        target.withdraw(amount);

    }

    function test_withdraw_negative_2(uint256 amount) public {
        address sender = makeAddr("sender");

        vm.assume((amount) > (0));
        vm.assume((target.deposits(sender)) < (amount));

        uint256 old_withdraw_1 = target.deposits(sender);
        uint256 old_withdraw_2 = totalDeposits;
        uint256 old_withdraw_3 = address(this).balance;

        vm.expectRevert();

        vm.prank(sender);
        target.withdraw(amount);

    }

}
