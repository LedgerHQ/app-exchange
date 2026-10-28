from ragger.bip import pack_derivation_path

from exchange_client.ethereum import get_sub_config, create_currency_config
from exchange_client.ethereum import ETH_PATH

# Monad (MON) configuration
MON_CONF = create_currency_config("MON", "Ethereum", get_sub_config("MON", 18, 143, "MON", 18))
MON_PACKED_DERIVATION_PATH = pack_derivation_path(ETH_PATH)

# Use Ethereum app
BSC_CONF = create_currency_config("BNB", "Ethereum", get_sub_config("BNB", 18, 56, "BNB", 18))
BSC_PACKED_DERIVATION_PATH = pack_derivation_path(ETH_PATH)

ETC_PATH = "m/44'/61'/0'/0/0"
ETC_CONF = create_currency_config("ETC", "Ethereum Classic", get_sub_config("ETC", 18, 61, "ETC", 18))
ETC_PACKED_DERIVATION_PATH = pack_derivation_path(ETC_PATH)

# ERC-20 token on the app's own chain, without the optional token contract address
DAI_CONF = create_currency_config("DAI", "Ethereum", get_sub_config("DAI", 18, 1, "ETH", 18))
DAI_PACKED_DERIVATION_PATH = pack_derivation_path(ETH_PATH)

# Arc-like network whose native gas currency shares its ticker ("USDC") with the ERC-20 token being swapped.
# Chain id is an arbitrary placeholder, not the real Arc mainnet id:
# it only needs to be a network the Ethereum app doesn't already know about, provided dynamically below.
ARC_CHAIN_ID = 91827364
ARC_USDC_CONF = create_currency_config("USDC", "Ethereum", get_sub_config("USDC", 6, ARC_CHAIN_ID, "USDC", 18))
ARC_USDC_PACKED_DERIVATION_PATH = pack_derivation_path(ETH_PATH)

# This marker represents the ERC-20 address supplied by the trusted CAL configuration. ThorSwap
# calls a router, so this address is not expected to match the transaction destination.
ARC_USDC_TOKEN_ADDRESS_MARKER = bytes.fromhex("00112233445566778899aabbccddeeff00112233")
ARC_USDC_WITH_ADDRESS_CONF = create_currency_config(
    "USDC",
    "Ethereum",
    get_sub_config("USDC", 6, ARC_CHAIN_ID, "USDC", 18, ARC_USDC_TOKEN_ADDRESS_MARKER))

# Same pair of configurations, with the token sharing the native currency's 18 decimals so that a
# swapped amount and a native value of the same magnitude format identically. They differ by the
# contract address only, which is what makes them a pair: see TestsArcUSDCTokenAddressIsDecisive.
ARC_USDC_NATIVE_DECIMALS_CONF = create_currency_config(
    "USDC",
    "Ethereum",
    get_sub_config("USDC", 18, ARC_CHAIN_ID, "USDC", 18))
ARC_USDC_NATIVE_DECIMALS_WITH_ADDRESS_CONF = create_currency_config(
    "USDC",
    "Ethereum",
    get_sub_config("USDC", 18, ARC_CHAIN_ID, "USDC", 18, ARC_USDC_TOKEN_ADDRESS_MARKER))
