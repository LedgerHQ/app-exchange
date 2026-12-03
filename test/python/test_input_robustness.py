from ragger.utils import RAPDU, prefix_with_len, create_currency_config
from ragger.backend import RaisePolicy

from exchange_client.client import ExchangeClient, Rate, SubCommand, Errors, Command
from exchange_client.transaction_builder import get_partner_curve, craft_and_sign_tx
from exchange_client.signing_authority import SigningAuthority, LEDGER_SIGNER
from exchange_client.cal_helper import sign_currency_conf
from exchange_client.ethereum import get_sub_config
from exchange_client.ethereum import create_currency_config as create_eth_currency_config
from apps.tezos import encode_address
from apps import cal as cal

CURRENCY_FROM = cal.ETH_CURRENCY_CONFIGURATION
CURRENCY_TO = cal.ETH_CURRENCY_CONFIGURATION

class TestRobustnessSET_PARTNER_KEY:

    def test_robustness_set_partner_key_name_too_long(self, backend):
        name = "PARTNER_NAME_123" # Too long
        ex = ExchangeClient(backend, Rate.FIXED, SubCommand.SWAP)
        partner = SigningAuthority(curve=get_partner_curve(SubCommand.SWAP), name=name)

        ex.init_transaction()
        backend.raise_policy = RaisePolicy.RAISE_NOTHING
        rapdu: RAPDU = ex.set_partner_key(partner.credentials)
        assert rapdu.status == Errors.INCORRECT_COMMAND_DATA

    def test_robustness_set_partner_key_name_too_short(self, backend):
        name = "PA" # Too short
        ex = ExchangeClient(backend, Rate.FIXED, SubCommand.SWAP)
        partner = SigningAuthority(curve=get_partner_curve(SubCommand.SWAP), name=name)

        ex.init_transaction()
        backend.raise_policy = RaisePolicy.RAISE_NOTHING
        rapdu: RAPDU = ex.set_partner_key(partner.credentials)
        assert rapdu.status == Errors.INCORRECT_COMMAND_DATA

    def test_robustness_set_partner_key_name_none(self, backend):
        name = "" # Nothing
        ex = ExchangeClient(backend, Rate.FIXED, SubCommand.SWAP)
        partner = SigningAuthority(curve=get_partner_curve(SubCommand.SWAP), name=name)

        ex.init_transaction()
        backend.raise_policy = RaisePolicy.RAISE_NOTHING
        rapdu: RAPDU = ex.set_partner_key(partner.credentials)
        assert rapdu.status == Errors.INCORRECT_COMMAND_DATA


class TestRobustnessCHECK_ADDRESS:
    tx_infos = {
        "payin_address": b"GCKUD4BHIYSAYHU7HBB5FDSW6CSYH3GSOUBPWD2KE7KNBERP4BSKEJDV",
        "payin_extra_id": b"",
        "refund_address": b"abcdabcd",
        "refund_extra_id": b"",
        "payout_address": b"0xDad77910DbDFdE764fC21FCD4E74D71bBACA6D8D",
        "payout_extra_id": b"",
        "currency_from": CURRENCY_FROM.ticker,
        "currency_to": CURRENCY_TO.ticker,
        "amount_to_provider": int.to_bytes(1000, length=8, byteorder='big'),
        "amount_to_wallet": b"\246\333t\233+\330\000",
    }
    fees = 100

    def _restart_test(self, backend, ex):
        partner = SigningAuthority(curve=get_partner_curve(SubCommand.SWAP), name="Default name")
        transaction_id = ex.init_transaction().data
        ex.set_partner_key(partner.credentials)
        ex.check_partner_key(LEDGER_SIGNER.sign(partner.credentials))
        tx, tx_signature = craft_and_sign_tx(SubCommand.SWAP, self.tx_infos, transaction_id, self.fees, partner)
        ex.process_transaction(tx)
        ex.check_transaction_signature(tx_signature)

    def test_robustness_check_payout_address(self, backend):
        ex = ExchangeClient(backend, Rate.FIXED, SubCommand.SWAP)

        payout_currency_conf = CURRENCY_TO.conf
        signed_payout_conf = sign_currency_conf(payout_currency_conf)
        payout_currency_derivation_path = CURRENCY_TO.packed_derivation_path
        refund_currency_conf = CURRENCY_FROM.conf
        signed_refund_conf = sign_currency_conf(refund_currency_conf)
        refund_currency_derivation_path = CURRENCY_FROM.packed_derivation_path

        payloads_to_test = (
            # Nothing
            b'',
            # Empty payout_currency_conf
            prefix_with_len(b'') + signed_payout_conf + prefix_with_len(payout_currency_derivation_path),
            # No signed_payout_conf
            prefix_with_len(payout_currency_conf) + b'' + prefix_with_len(payout_currency_derivation_path),
            # Empty payout_currency_derivation_path
            prefix_with_len(payout_currency_conf) + signed_payout_conf + prefix_with_len(b''),
            # Trailing bytes
            prefix_with_len(payout_currency_conf) + signed_payout_conf + prefix_with_len(payout_currency_derivation_path) + b"a",
        )

        for payout_payload in payloads_to_test:
            backend.raise_policy = RaisePolicy.RAISE_ALL_BUT_0x9000
            self._restart_test(backend, ex)
            backend.raise_policy = RaisePolicy.RAISE_NOTHING
            rapdu = ex._exchange(Command.CHECK_PAYOUT_ADDRESS, payload=payout_payload)
            assert rapdu.status == Errors.INCORRECT_COMMAND_DATA

    def test_robustness_check_refund_address(self, backend):
        ex = ExchangeClient(backend, Rate.FIXED, SubCommand.SWAP)

        payout_currency_conf = CURRENCY_TO.conf
        signed_payout_conf = sign_currency_conf(payout_currency_conf)
        payout_currency_derivation_path = CURRENCY_TO.packed_derivation_path
        refund_currency_conf = CURRENCY_FROM.conf
        signed_refund_conf = sign_currency_conf(refund_currency_conf)
        refund_currency_derivation_path = CURRENCY_FROM.packed_derivation_path

        payloads_to_test = (
            # Nothing
            b'',
            # Empty refund_currency_conf
            prefix_with_len(b'') + signed_refund_conf + prefix_with_len(refund_currency_derivation_path),
            # No signed_refund_conf
            prefix_with_len(refund_currency_conf) + b'' + prefix_with_len(refund_currency_derivation_path),
            # Empty refund_currency_derivation_path
            prefix_with_len(refund_currency_conf) + signed_refund_conf + prefix_with_len(b''),
            # Trailing bytes
            prefix_with_len(refund_currency_conf) + signed_refund_conf + prefix_with_len(refund_currency_derivation_path) + b"a",
        )
        payout_payload = prefix_with_len(payout_currency_conf) \
                         + signed_payout_conf \
                         + prefix_with_len(payout_currency_derivation_path)

        for refund_payload in payloads_to_test:
            backend.raise_policy = RaisePolicy.RAISE_ALL_BUT_0x9000
            self._restart_test(backend, ex)
            ex._exchange(Command.CHECK_PAYOUT_ADDRESS, payload=payout_payload)
            backend.raise_policy = RaisePolicy.RAISE_NOTHING
            rapdu = ex._exchange(Command.CHECK_REFUND_ADDRESS_AND_DISPLAY, payload=refund_payload)
            assert rapdu.status == Errors.INCORRECT_COMMAND_DATA

    def test_robustness_coin_configuration(self, backend):
        ex = ExchangeClient(backend, Rate.FIXED, SubCommand.SWAP)

        currency_conf_to_test = (
            # Ticker missing
            create_currency_config("", "ethereum"),
            # Ticker too long
            create_currency_config("abcdefghij", "ethereum"),
            # Appname missing
            create_currency_config("ETH", ""),
            # Appname too small
            create_currency_config("ETH", "ab"),
            # Appname too small
            create_currency_config("ETH", "abcdefghijklmnopqrstuvwxyz0123456"),
        )

        for conf in currency_conf_to_test:
            backend.raise_policy = RaisePolicy.RAISE_ALL_BUT_0x9000
            self._restart_test(backend, ex)
            payload = prefix_with_len(conf) + sign_currency_conf(conf) + prefix_with_len(CURRENCY_TO.packed_derivation_path)
            backend.raise_policy = RaisePolicy.RAISE_NOTHING
            rapdu = ex._exchange(Command.CHECK_PAYOUT_ADDRESS, payload=payload)
            assert rapdu.status == Errors.INCORRECT_COMMAND_DATA

    def test_sub_config_above_64_bytes(self, backend):
        ex = ExchangeClient(backend, Rate.FIXED, SubCommand.SWAP)

        # 65 bytes and 145 bytes (max guaranteed fit in one 255-byte APDU with ticker "ETH",
        # app "Ethereum", a 73-byte DER signature, and the 21-byte derivation path).
        for sub_config_size in (65, 145):
            conf = create_eth_currency_config("ETH", "Ethereum", b"\x00" * sub_config_size)
            payload = prefix_with_len(conf) + sign_currency_conf(conf) + prefix_with_len(CURRENCY_TO.packed_derivation_path)
            assert len(payload) <= 255

            backend.raise_policy = RaisePolicy.RAISE_ALL_BUT_0x9000
            self._restart_test(backend, ex)
            backend.raise_policy = RaisePolicy.RAISE_NOTHING
            rapdu = ex._exchange(Command.CHECK_PAYOUT_ADDRESS, payload=payload)
            # parse_coin_config accepts the size; Ethereum rejects the dummy sub-config content.
            assert rapdu.status == Errors.AMOUNT_FORMATTING_FAILED

    def test_currency_normalization_correct(self, backend):
        ex = ExchangeClient(backend, Rate.FIXED, SubCommand.SWAP)

        # This tickers should be normalized and accepted
        payout_currency_conf_to_test = (
            create_eth_currency_config("eth", "Ethereum", get_sub_config("ETH", 18, 1, "ETH", 18)),
            create_eth_currency_config("Eth", "Ethereum", get_sub_config("ETH", 18, 1, "ETH", 18)),
        )
        refund_currency_conf_to_test = (
            create_eth_currency_config("eth", "Ethereum", get_sub_config("ETH", 18, 1, "ETH", 18)),
            create_eth_currency_config("eTh", "Ethereum", get_sub_config("ETH", 18, 1, "ETH", 18)),
        )

        for payout_conf in payout_currency_conf_to_test:
            for refund_conf in refund_currency_conf_to_test:
                payout_payload = prefix_with_len(payout_conf) + sign_currency_conf(payout_conf) + prefix_with_len(CURRENCY_TO.packed_derivation_path)
                refund_payload = prefix_with_len(refund_conf) + sign_currency_conf(refund_conf) + prefix_with_len(CURRENCY_FROM.packed_derivation_path)

                backend.raise_policy = RaisePolicy.RAISE_ALL_BUT_0x9000
                self._restart_test(backend, ex)
                ex._exchange(Command.CHECK_PAYOUT_ADDRESS, payload=payout_payload)
                backend.raise_policy = RaisePolicy.RAISE_NOTHING
                rapdu = ex._exchange(Command.CHECK_REFUND_ADDRESS_AND_DISPLAY, payload=refund_payload)
                # The address is false on purpose to prevent from having to handle the UI
                # What we want to test is before the actual address check by Ethereum
                assert rapdu.status == Errors.INVALID_ADDRESS

    def test_currency_normalization_incorrect(self, backend):
        ex = ExchangeClient(backend, Rate.FIXED, SubCommand.SWAP)

        # This time the tickers must not match with the conf given in tx_infos
        currency_conf_to_test = (
            create_currency_config("Ethh", "Ethereum"),
            create_currency_config("ET ", "Ethereum"),
            create_currency_config("XLM", "Ethereum"),
        )
        for conf in currency_conf_to_test:
            backend.raise_policy = RaisePolicy.RAISE_ALL_BUT_0x9000
            self._restart_test(backend, ex)
            payout_payload = prefix_with_len(conf) + sign_currency_conf(conf) + prefix_with_len(CURRENCY_TO.packed_derivation_path)
            backend.raise_policy = RaisePolicy.RAISE_NOTHING
            rapdu = ex._exchange(Command.CHECK_PAYOUT_ADDRESS, payload=payout_payload)
            assert rapdu.status == Errors.INCORRECT_COMMAND_DATA


def test_currency_normalization_fund(backend, exchange_navigation_helper):
    partner = SigningAuthority(curve=get_partner_curve(SubCommand.FUND), name="Default name")
    tx_infos = {
        "user_id": "Jon Wick",
        "account_name": "My account 00",
        "in_currency": "ETH",
        "in_amount": int.to_bytes(10000000, length=4, byteorder='big'),
        "in_address": "GB5ZQJYKSZP3JOMOCWCBI7SPQUBW6ZL3642FUB7IYNAOC2EQMAFXI3P2",
    }
    fees = 100
    currency_conf_to_test = (
        create_eth_currency_config("eth", "Ethereum", get_sub_config("ETH", 18, 1, "ETH", 18)),
        create_eth_currency_config("eTh", "Ethereum", get_sub_config("ETH", 18, 1, "ETH", 18)),
    )

    for conf in currency_conf_to_test:
        ex = ExchangeClient(backend, Rate.FIXED, SubCommand.FUND)
        transaction_id = ex.init_transaction().data
        backend.wait_for_home_screen()
        ex.set_partner_key(partner.credentials)
        ex.check_partner_key(LEDGER_SIGNER.sign(partner.credentials))
        tx, tx_signature = craft_and_sign_tx(SubCommand.FUND, tx_infos, transaction_id, fees, partner)
        ex.process_transaction(tx)
        ex.check_transaction_signature(tx_signature)

        payload = prefix_with_len(conf) + sign_currency_conf(conf) + prefix_with_len(CURRENCY_TO.packed_derivation_path)
        backend.raise_policy = RaisePolicy.RAISE_NOTHING
        with ex._exchange_async(Command.CHECK_PAYOUT_ADDRESS, payload=payload):
            exchange_navigation_helper.simple_accept()


class TestAliasAppname:

    def test_currency_alias(self, backend):
        partner = SigningAuthority(curve=get_partner_curve(SubCommand.SWAP), name="Default name")
        tx_infos = {
            "payin_address": b"0xd692Cb1346262F584D17B4B470954501f6715a82",
            "payin_extra_id": b"",
            "refund_address": b"0xDad77910DbDFdE764fC21FCD4E74D71bBACA6D8D",
            "refund_extra_id": b"",
            "payout_address": "tz1YPjCVqgimTAPmxZX9egDeTFRCmrTRqmp9",
            "payout_extra_id": b"",
            "currency_from": "ETH",
            "currency_to": "XTZ",
            "amount_to_provider": int.to_bytes(1000, length=8, byteorder='big'),
            "amount_to_wallet": b"\246\333t\233+\330\000",
        }
        fees = 100

        xtz_conf = cal.XTZ_CURRENCY_CONFIGURATION.conf # "Tezos"
        xtz_conf_alias = create_currency_config("XTZ", "Tezos Wallet")
        for conf in xtz_conf, xtz_conf_alias:
            ex = ExchangeClient(backend, Rate.FIXED, SubCommand.SWAP)
            transaction_id = ex.init_transaction().data
            backend.wait_for_home_screen()
            ex.set_partner_key(partner.credentials)
            ex.check_partner_key(LEDGER_SIGNER.sign(partner.credentials))
            tx, tx_signature = craft_and_sign_tx(SubCommand.SWAP, tx_infos, transaction_id, fees, partner)
            ex.process_transaction(tx)
            ex.check_transaction_signature(tx_signature)

            # If the alias does not work, CHECK_PAYOUT_ADDRESS will crash
            payload = prefix_with_len(conf) + LEDGER_SIGNER.sign(conf) + prefix_with_len(cal.XTZ_CURRENCY_CONFIGURATION.packed_derivation_path)
            ex._exchange(Command.CHECK_PAYOUT_ADDRESS, payload=payload)
