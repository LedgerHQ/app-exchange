import pytest
import os
import json
from web3 import Web3
from ragger.error import ExceptionRAPDU

from exchange_client.client import PayinExtraDataID
from exchange_client.test_runner import ExchangeTestRunner, ALL_TESTS_EXCEPT_MEMO, THORSWAP_TESTS
from apps.ethereum import ARC_CHAIN_ID, ARC_USDC_TOKEN_ADDRESS_MARKER, ETH_PATH
from ledger_app_clients.ethereum.client import EthAppClient
from ledger_app_clients.ethereum.dynamic_networks import DynamicNetwork

from apps import cal as cal
from hashlib import sha256

contract_1 = bytes.fromhex("088890dc\
                            00000000000000000000000000000000000000000000000007252cc4958aa2f5\
                            00000000000000000000000000000000000000000000000000000000000000a0\
                            000000000000000000000000ac83cc67a4194f6f096813d0e1db323a358f8b28\
                            000000000000000000000000000000000000000000000000000000006673fce0\
                            0000000000000000000000005c69bee701ef814a2b6a3edd4b1652cb9cc5aa6f\
                            0000000000000000000000000000000000000000000000000000000000000002\
                            000000000000000000000000c02aaa39b223fe8d0a0e5c4f27ead9083c756cc2\
                            000000000000000000000000286675fed193e3cfb20bfa3ba12db56e9231a0f7")

# Different selector
contract_2 = bytes.fromhex("088890aa\
                            00000000000000000000000000000000000000000000000007252cc4958aa2f5\
                            00000000000000000000000000000000000000000000000000000000000000a0\
                            000000000000000000000000ac83cc67a4194f6f096813d0e1db323a358f8b28\
                            000000000000000000000000000000000000000000000000000000006673fce0\
                            0000000000000000000000005c69bee701ef814a2b6a3edd4b1652cb9cc5aa6f\
                            0000000000000000000000000000000000000000000000000000000000000002\
                            000000000000000000000000c02aaa39b223fe8d0a0e5c4f27ead9083c756cc2\
                            000000000000000000000000286675fed193e3cfb20bfa3ba12db56e9231a0f7")

# ExchangeTestRunner implementation for all Ethereum network
class GenericEthereumNetworkTests(ExchangeTestRunner):
    valid_destination_1 = "0xd692Cb1346262F584D17B4B470954501f6715a82"
    valid_destination_2 = "0x999999cf1046e68e36E1aA2E0E07105eDDD1f08E"
    valid_refund = "0xDad77910DbDFdE764fC21FCD4E74D71bBACA6D8D"
    valid_send_amount_1 = 10000000
    valid_send_amount_2 = 446739662
    valid_fees_1 = 100
    valid_fees_2 = 10078
    fake_refund = "abcdabcd"
    fake_payout = "abcdabcd"
    signature_refusal_error_code = 0x6001
    valid_payin_extra_data_1 = PayinExtraDataID.EVM_CALLDATA.to_bytes(1, byteorder='big') + sha256(contract_1).digest()
    valid_payin_extra_data_2 = PayinExtraDataID.EVM_CALLDATA.to_bytes(1, byteorder='big') + sha256(contract_2).digest()
    invalid_payin_extra_data = PayinExtraDataID.OP_RETURN.to_bytes(1, byteorder='big') + sha256(contract_1).digest()

    def perform_final_tx(self, destination, send_amount, fees, memo):
        app_client = EthAppClient(self.backend)

        if memo == self.valid_payin_extra_data_1:
            contract = contract_1
        elif memo == self.valid_payin_extra_data_2:
            contract = contract_2
        elif memo == self.invalid_payin_extra_data:
            contract = contract_1
        else:
            contract = None

        if contract is None:
            with app_client.sign(bip32_path=ETH_PATH,
                                 tx_params={
                                     "nonce": 0,
                                     "gasPrice": 1,
                                     "gas": fees,
                                     "to": destination,
                                     "value": send_amount,
                                     "chainId": self.chain_id,
                                 }):
                pass
        else:
            with app_client.sign(bip32_path=ETH_PATH,
                                 tx_params={
                                     "nonce": 0,
                                     "gasPrice": 1,
                                     "gas": fees,
                                     "to": destination,
                                     "value": send_amount,
                                     "chainId": self.chain_id,
                                     "data": contract,
                                 }):
                pass
        # TODO : assert signature validity


# ExchangeTestRunner implementation for MON Network
class MONTests(GenericEthereumNetworkTests):
    chain_id = 143
    currency_configuration = cal.MON_CURRENCY_CONFIGURATION

    def perform_final_tx(self, destination, send_amount, fees, memo):
        # Start by sending Network information (name, ticker, but no icon because useless here)
        app_client = EthAppClient(self.backend)
        app_client.provide_network_information(DynamicNetwork("Monad", "MON", self.chain_id))
        # Then perform normal transaction
        super().perform_final_tx(destination, send_amount, fees, memo)

    def perform_final_tx_no_conf(self, destination, send_amount, fees, memo):
        super().perform_final_tx(destination, send_amount, fees, memo)

    def perform_final_tx_bad_ticker(self, destination, send_amount, fees, memo):
        EthAppClient(self.backend).provide_network_information(DynamicNetwork("Monad", "MO", self.chain_id))
        super().perform_final_tx(destination, send_amount, fees, memo)

class TestsMON:
    @pytest.mark.parametrize('test_to_run', ALL_TESTS_EXCEPT_MEMO)
    def test_mon(self, backend, exchange_navigation_helper, test_to_run):
        MONTests(backend, exchange_navigation_helper).run_test(test_to_run)

    def test_mon_no_conf(self, backend, exchange_navigation_helper): 
        test_class = MONTests(backend, exchange_navigation_helper)
        test_class.perform_final_tx = test_class.perform_final_tx_no_conf
        with pytest.raises(ExceptionRAPDU) as e:
            test_class.run_test("fund_valid_1")
        assert e.value.status == 0x6001  # Signature refusal error code

    def test_mon_bad_ticker(self, backend, exchange_navigation_helper):
        test_class = MONTests(backend, exchange_navigation_helper)
        test_class.perform_final_tx = test_class.perform_final_tx_bad_ticker
        with pytest.raises(ExceptionRAPDU) as e:
            test_class.run_test("fund_valid_1")
        assert e.value.status == 0x6001  # Signature refusal error code



# ExchangeTestRunner implementation for native ETH
class EthereumTests(GenericEthereumNetworkTests):
    chain_id = 1
    currency_configuration = cal.ETH_CURRENCY_CONFIGURATION

    # A lone NATIVE extra data byte does not replace the memo: Ethereum receives the memo and refuses it
    def perform_test_swap_memo_with_native_extra_data(self):
        self.perform_valid_swap_from_custom(self.valid_destination_1,
                                            self.valid_send_amount_1,
                                            self.valid_fees_1,
                                            "testmemo",
                                            payin_extra_data=PayinExtraDataID.NATIVE.to_bytes(1, byteorder='big'))
        with pytest.raises(ExceptionRAPDU) as e:
            self.perform_coin_specific_final_tx(self.valid_destination_1, self.valid_send_amount_1, self.valid_fees_1, None)
        assert e.value.status == self.wrong_extra_data_error_code
        self.assert_exchange_is_started()

class TestsEthereum:
    @pytest.mark.parametrize('test_to_run', ALL_TESTS_EXCEPT_MEMO + ["swap_memo_with_native_extra_data"])
    def test_ethereum(self, backend, exchange_navigation_helper, test_to_run):
        EthereumTests(backend, exchange_navigation_helper).run_test(test_to_run)



# ExchangeTestRunner implementation for BSC on ETH application
class BSCTests(GenericEthereumNetworkTests):
    chain_id = 56
    currency_configuration = cal.BNB_CURRENCY_CONFIGURATION

    def perform_final_tx(self, destination, send_amount, fees, memo):
        # Start by sending Network information (name, ticker, but no icon because useless here)
        app_client = EthAppClient(self.backend)
        app_client.provide_network_information(DynamicNetwork("BNB Smart Chain", "BNB", self.chain_id))
        # Then perform normal transaction
        super().perform_final_tx(destination, send_amount, fees, memo)

class TestsBSC:
    @pytest.mark.parametrize('test_to_run', ALL_TESTS_EXCEPT_MEMO)
    def test_bsc(self, backend, exchange_navigation_helper, test_to_run):
        BSCTests(backend, exchange_navigation_helper).run_test(test_to_run)



# ExchangeTestRunner implementation for Eth token DAI
class DAITests(GenericEthereumNetworkTests):
    currency_configuration = cal.DAI_CURRENCY_CONFIGURATION
    DAI_ADDRESS = bytes.fromhex("5d3a536e4d6dbd6114cc1ead35777bab948e3643")

    with open(f"{os.path.dirname(__file__)}/apps/erc20.json", encoding="utf-8") as file:
        contract = Web3().eth.contract(
            abi=json.load(file),
            address=DAI_ADDRESS
        )

    def perform_final_tx(self, destination, send_amount, fees, memo):
        app_client = EthAppClient(self.backend)

        # Named apart from the class' `contract`, the DAI contract itself, which the standard
        # (non-crosschain) branch below still needs
        if memo == self.valid_payin_extra_data_1:
            calldata = contract_1
        elif memo == self.valid_payin_extra_data_2:
            calldata = contract_2
        elif memo == self.invalid_payin_extra_data:
            calldata = contract_1
        else:
            calldata = None

        if calldata is None:
            app_client.provide_token_metadata("DAI", self.DAI_ADDRESS, 18, 1)
            with app_client.sign(bip32_path=ETH_PATH,
                                 tx_params={
                                    "nonce": 0,
                                    "gasPrice": 1,
                                    "gas": fees,
                                    "to": self.contract.address,
                                    "chainId": 1,
                                    "data": self.contract.encode_abi("transfer", [destination, send_amount]),
                                 }):
                pass
        else:
            with app_client.sign(bip32_path=ETH_PATH,
                                 tx_params={
                                     "nonce": 0,
                                     "gasPrice": 1,
                                     "gas": fees,
                                     "to": destination,
                                     "value": 0,
                                     "chainId": 1,
                                     "data": calldata,
                                 }):
                pass

class TestsDAI:
    @pytest.mark.parametrize('test_to_run', ALL_TESTS_EXCEPT_MEMO)
    def test_dai(self, backend, exchange_navigation_helper, test_to_run):
        DAITests(backend, exchange_navigation_helper).run_test(test_to_run)



# ExchangeTestRunner implementation for a network whose native gas currency shares its ticker
# with the ERC-20 token being swapped (e.g. Arc mainnet, where both the native currency and the
# bridged token are ticker "USDC").
class ArcUSDCTests(GenericEthereumNetworkTests):
    chain_id = ARC_CHAIN_ID
    currency_configuration = cal.ARC_USDC_CURRENCY_CONFIGURATION

    def perform_final_tx(self, destination, send_amount, fees, memo):
        app_client = EthAppClient(self.backend)
        app_client.provide_network_information(DynamicNetwork("Arc", "USDC", self.chain_id))

        if memo == self.valid_payin_extra_data_1:
            contract = contract_1
        elif memo == self.valid_payin_extra_data_2:
            contract = contract_2
        elif memo == self.invalid_payin_extra_data:
            contract = contract_1
        else:
            contract = None

        # Spending the "USDC" token on Arc is always a calldata-routed token transfer, so no
        # native value is attached, unlike a genuine native-currency crosschain swap.
        tx_params = {
            "nonce": 0,
            "gasPrice": 1,
            "gas": fees,
            "to": destination,
            "value": 0,
            "chainId": self.chain_id,
        }
        if contract is not None:
            tx_params["data"] = contract
        with app_client.sign(bip32_path=ETH_PATH, tx_params=tx_params):
            pass

    # Replay a valid crosschain swap, but attach the given native value to the final transaction
    # instead of the zero value a token transfer carries.
    def perform_thorswap_with_value(self, value, expect_refusal):
        self.perform_valid_thorswap_from_custom(self.valid_destination_1,
                                                self.valid_send_amount_1,
                                                self.valid_fees_1,
                                                self.valid_payin_extra_data_1)

        app_client = EthAppClient(self.backend)
        app_client.provide_network_information(DynamicNetwork("Arc", "USDC", self.chain_id))
        tx_params = {
            "nonce": 0,
            "gasPrice": 1,
            "gas": self.valid_fees_1,
            "to": self.valid_destination_1,
            "value": value,
            "chainId": self.chain_id,
            "data": contract_1,
        }
        if expect_refusal:
            with pytest.raises(ExceptionRAPDU) as e:
                with app_client.sign(bip32_path=ETH_PATH, tx_params=tx_params):
                    pass
            assert e.value.status == self.signature_refusal_error_code
        else:
            with app_client.sign(bip32_path=ETH_PATH, tx_params=tx_params):
                pass
        self.assert_exchange_is_started()

    # Replay a valid standard swap, but send a plain native transfer of the given value instead of
    # the calldata that spends the token, and expect a refusal.
    def perform_swap_with_native_transfer(self, value):
        self.perform_valid_swap_from_custom(self.valid_destination_1,
                                            self.valid_send_amount_1,
                                            self.valid_fees_1,
                                            "")

        app_client = EthAppClient(self.backend)
        app_client.provide_network_information(DynamicNetwork("Arc", "USDC", self.chain_id))
        with pytest.raises(ExceptionRAPDU) as e:
            with app_client.sign(bip32_path=ETH_PATH,
                                 tx_params={
                                     "nonce": 0,
                                     "gasPrice": 1,
                                     "gas": self.valid_fees_1,
                                     "to": self.valid_destination_1,
                                     "value": value,
                                     "chainId": self.chain_id,
                                 }):
                pass
        assert e.value.status == self.signature_refusal_error_code
        self.assert_exchange_is_started()


class TestsArcUSDC:
    # Only the crosschain scenarios are run in full: a legitimate standard swap of this token is
    # an ERC-20 transfer, and perform_final_tx() above does not build that calldata. Standard mode
    # is not out of reach of the ticker collision though, and is covered by the targeted refusal
    # further down.
    @pytest.mark.parametrize('test_to_run', THORSWAP_TESTS)
    def test_arc_usdc(self, backend, exchange_navigation_helper, test_to_run):
        ArcUSDCTests(backend, exchange_navigation_helper).run_test(test_to_run)

    def test_arc_usdc_thorswap_rejects_unexpected_value(self, backend, exchange_navigation_helper):
        # This token is spent through the calldata, so the transaction carries no native value.
        # Anything else must be refused.
        test_class = ArcUSDCTests(backend, exchange_navigation_helper)
        test_class.perform_thorswap_with_value(test_class.valid_send_amount_1 // 2, expect_refusal=True)

    def test_arc_usdc_swap_rejects_a_native_transfer_matching_the_token_amount(self, backend, exchange_navigation_helper):
        # A standard swap of this token is a calldata transfer, which carries no native value.
        # The host instead sends a plain native transfer of the same number of units and no
        # calldata at all: the token has 6 decimals and the native currency 18, so both format to
        # the same "10 USDC" and only the raw value tells the two spends apart.
        test_class = ArcUSDCTests(backend, exchange_navigation_helper)
        test_class.perform_swap_with_native_transfer(test_class.valid_send_amount_1 * 10**12)

    def test_arc_usdc_thorswap_rejects_a_native_value_colliding_with_the_token_amount(self, backend, exchange_navigation_helper):
        # The token has 6 decimals and the native currency 18, so a native value of the swapped
        # amount scaled by that difference renders as the very same "10 USDC" the user validated.
        # Accepting it would sign a spend of the native currency on top of the calldata's token
        # transfer, for a single validated intent.
        test_class = ArcUSDCTests(backend, exchange_navigation_helper)
        test_class.perform_thorswap_with_value(test_class.valid_send_amount_1 * 10**12, expect_refusal=True)


# Same ticker collision, but the configuration also carries the contract address of the swapped
# token: the Ethereum app identifies the token without comparing tickers, so no ambiguity is left
# and the transaction value must be zero.
class ArcUSDCWithAddressTests(ArcUSDCTests):
    currency_configuration = cal.ARC_USDC_WITH_ADDRESS_CURRENCY_CONFIGURATION


class TestsArcUSDCWithAddress:
    @pytest.mark.parametrize('test_to_run', THORSWAP_TESTS)
    def test_arc_usdc_with_address(self, backend, exchange_navigation_helper, test_to_run):
        ArcUSDCWithAddressTests(backend, exchange_navigation_helper).run_test(test_to_run)

    def test_arc_usdc_with_address_thorswap_rejects_unexpected_value(self, backend, exchange_navigation_helper):
        test_class = ArcUSDCWithAddressTests(backend, exchange_navigation_helper)
        test_class.perform_thorswap_with_value(test_class.valid_send_amount_1 // 2, expect_refusal=True)

    def test_arc_usdc_with_address_thorswap_rejects_swapped_amount_as_value(self, backend, exchange_navigation_helper):
        # The swapped amount as a native value is what the ticker-only heuristic used to expect.
        # Once the contract address identifies the token, it must be refused too.
        test_class = ArcUSDCWithAddressTests(backend, exchange_navigation_helper)
        test_class.perform_thorswap_with_value(test_class.valid_send_amount_1, expect_refusal=True)


def test_arc_usdc_with_address_config_ends_with_the_token_address():
    # The app reads the contract address as the trailing 20 bytes of the sub configuration, with
    # no length prefix
    assert cal.ARC_USDC_WITH_ADDRESS_CONF.endswith(ARC_USDC_TOKEN_ADDRESS_MARKER)


# The same collision once more, with the token sharing the native currency's 18 decimals so that
# the swapped amount formats identically whether the app reads it as a token amount or as a native
# value. Played without and with the contract address, this pair isolates what the address changes:
# the two classes differ by those 20 bytes only, and the very same transaction goes from accepted
# to refused.
class ArcUSDCNativeDecimalsTests(ArcUSDCTests):
    currency_configuration = cal.ARC_USDC_NATIVE_DECIMALS_CURRENCY_CONFIGURATION


class ArcUSDCNativeDecimalsWithAddressTests(ArcUSDCTests):
    currency_configuration = cal.ARC_USDC_NATIVE_DECIMALS_WITH_ADDRESS_CURRENCY_CONFIGURATION


class TestsArcUSDCTokenAddressIsDecisive:
    def test_arc_usdc_thorswap_accepts_swapped_amount_as_value_without_the_token_address(self, backend, exchange_navigation_helper):
        # Without the contract address, the app cannot rule out that the native currency is being
        # spent, so it still accepts the swapped amount as the transaction value. This is what
        # keeps genuine native crosschain swaps working.
        test_class = ArcUSDCNativeDecimalsTests(backend, exchange_navigation_helper)
        test_class.perform_thorswap_with_value(test_class.valid_send_amount_1, expect_refusal=False)

    def test_arc_usdc_thorswap_rejects_swapped_amount_as_value_with_the_token_address(self, backend, exchange_navigation_helper):
        # With the contract address, the app knows a token is being spent and requires a zero
        # value, so the transaction accepted just above is now refused.
        test_class = ArcUSDCNativeDecimalsWithAddressTests(backend, exchange_navigation_helper)
        test_class.perform_thorswap_with_value(test_class.valid_send_amount_1, expect_refusal=True)

    def test_arc_usdc_thorswap_rejects_a_zero_value_without_the_token_address(self, backend, exchange_navigation_helper):
        # The mirror of the first case: nothing identifies a token here, so the native currency is
        # what is being spent and the validated amount is required. A zero value is not a second
        # acceptable form of the same swap.
        test_class = ArcUSDCNativeDecimalsTests(backend, exchange_navigation_helper)
        test_class.perform_thorswap_with_value(0, expect_refusal=True)
