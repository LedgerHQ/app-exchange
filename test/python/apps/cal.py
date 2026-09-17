from exchange_client.cal_helper import CurrencyConfiguration


# Eth family
from exchange_client.ethereum import ETH_PACKED_DERIVATION_PATH, ETH_CONF
from .ethereum import MON_PACKED_DERIVATION_PATH, MON_CONF
from .ethereum import ETC_PACKED_DERIVATION_PATH, ETC_CONF
from .ethereum import BSC_PACKED_DERIVATION_PATH, BSC_CONF
from .ethereum import DAI_PACKED_DERIVATION_PATH, DAI_CONF
from .ethereum import ARC_USDC_PACKED_DERIVATION_PATH, ARC_USDC_CONF, ARC_USDC_WITH_ADDRESS_CONF
from .ethereum import ARC_USDC_NATIVE_DECIMALS_CONF, ARC_USDC_NATIVE_DECIMALS_WITH_ADDRESS_CONF
from .celo import CELO_CONF, CELO_PACKED_DERIVATION_PATH

from .litecoin import LTC_PACKED_DERIVATION_PATH, LTC_CONF
from .bitcoin import BTC_PACKED_DERIVATION_PATH, BTC_CONF
from .stellar import XLM_PACKED_DERIVATION_PATH, XLM_CONF
from .tezos import XTZ_PACKED_DERIVATION_PATH, XTZ_CONF
from .polkadot import DOT_PACKED_DERIVATION_PATH, DOT_CONF
from .ton import TON_PACKED_DERIVATION_PATH, TON_CONF, TON_USDTON_CONF
from .tron import TRX_PACKED_DERIVATION_PATH, TRX_CONF
from .tron import TRX_USDT_CONF, TRX_USDC_CONF, TRX_TUSD_CONF, TRX_USDD_CONF
from .cosmos import COSMOS_PACKED_DERIVATION_PATH, COSMOS_CONF
from .near import NEAR_PACKED_DERIVATION_PATH, NEAR_CONF
from .aptos import APTOS_PACKED_DERIVATION_PATH, APTOS_CONF
from .kaspa import KAS_PACKED_DERIVATION_PATH, KAS_CONF



# Define a configuration for each currency used in our tests: native coins and tokens

# Ethereum, Ethereum clones, and Ethereum tokens
ETH_CURRENCY_CONFIGURATION = CurrencyConfiguration(ticker="ETH", conf=ETH_CONF, packed_derivation_path=ETH_PACKED_DERIVATION_PATH)
ETC_CURRENCY_CONFIGURATION = CurrencyConfiguration(ticker="ETC", conf=ETC_CONF, packed_derivation_path=ETC_PACKED_DERIVATION_PATH)
BNB_CURRENCY_CONFIGURATION = CurrencyConfiguration(ticker="BNB", conf=BSC_CONF, packed_derivation_path=BSC_PACKED_DERIVATION_PATH)
DAI_CURRENCY_CONFIGURATION = CurrencyConfiguration(ticker="DAI", conf=DAI_CONF, packed_derivation_path=DAI_PACKED_DERIVATION_PATH)
CELO_CURRENCY_CONFIGURATION = CurrencyConfiguration(ticker="CELO", conf=CELO_CONF, packed_derivation_path=CELO_PACKED_DERIVATION_PATH)
MON_CURRENCY_CONFIGURATION = CurrencyConfiguration(ticker="MON", conf=MON_CONF, packed_derivation_path=MON_PACKED_DERIVATION_PATH)
# Same ticker as the network's native currency on purpose: see ARC_CHAIN_ID in apps/ethereum.py
ARC_USDC_CURRENCY_CONFIGURATION = CurrencyConfiguration(ticker="USDC", conf=ARC_USDC_CONF, packed_derivation_path=ARC_USDC_PACKED_DERIVATION_PATH)
ARC_USDC_WITH_ADDRESS_CURRENCY_CONFIGURATION = CurrencyConfiguration(ticker="USDC", conf=ARC_USDC_WITH_ADDRESS_CONF, packed_derivation_path=ARC_USDC_PACKED_DERIVATION_PATH)
ARC_USDC_NATIVE_DECIMALS_CURRENCY_CONFIGURATION = CurrencyConfiguration(ticker="USDC", conf=ARC_USDC_NATIVE_DECIMALS_CONF, packed_derivation_path=ARC_USDC_PACKED_DERIVATION_PATH)
ARC_USDC_NATIVE_DECIMALS_WITH_ADDRESS_CURRENCY_CONFIGURATION = CurrencyConfiguration(ticker="USDC", conf=ARC_USDC_NATIVE_DECIMALS_WITH_ADDRESS_CONF, packed_derivation_path=ARC_USDC_PACKED_DERIVATION_PATH)

# Tron and Tron tokens
TRX_CURRENCY_CONFIGURATION = CurrencyConfiguration(ticker="TRX", conf=TRX_CONF, packed_derivation_path=TRX_PACKED_DERIVATION_PATH)
USDT_CURRENCY_CONFIGURATION = CurrencyConfiguration(ticker="USDT", conf=TRX_USDT_CONF, packed_derivation_path=TRX_PACKED_DERIVATION_PATH)
USDC_CURRENCY_CONFIGURATION = CurrencyConfiguration(ticker="USDC", conf=TRX_USDC_CONF, packed_derivation_path=TRX_PACKED_DERIVATION_PATH)
TUSD_CURRENCY_CONFIGURATION = CurrencyConfiguration(ticker="TUSD", conf=TRX_TUSD_CONF, packed_derivation_path=TRX_PACKED_DERIVATION_PATH)
USDD_CURRENCY_CONFIGURATION = CurrencyConfiguration(ticker="USDD", conf=TRX_USDD_CONF, packed_derivation_path=TRX_PACKED_DERIVATION_PATH)

BTC_CURRENCY_CONFIGURATION = CurrencyConfiguration(ticker="BTC", conf=BTC_CONF, packed_derivation_path=BTC_PACKED_DERIVATION_PATH)
LTC_CURRENCY_CONFIGURATION = CurrencyConfiguration(ticker="LTC", conf=LTC_CONF, packed_derivation_path=LTC_PACKED_DERIVATION_PATH)
XLM_CURRENCY_CONFIGURATION = CurrencyConfiguration(ticker="XLM", conf=XLM_CONF, packed_derivation_path=XLM_PACKED_DERIVATION_PATH)
XTZ_CURRENCY_CONFIGURATION = CurrencyConfiguration(ticker="XTZ", conf=XTZ_CONF, packed_derivation_path=XTZ_PACKED_DERIVATION_PATH)
DOT_CURRENCY_CONFIGURATION = CurrencyConfiguration(ticker="DOT", conf=DOT_CONF, packed_derivation_path=DOT_PACKED_DERIVATION_PATH)
TON_CURRENCY_CONFIGURATION = CurrencyConfiguration(ticker="GRAM", conf=TON_CONF, packed_derivation_path=TON_PACKED_DERIVATION_PATH)
TON_USDT_CURRENCY_CONFIGURATION = CurrencyConfiguration(ticker="USDT", conf=TON_USDTON_CONF, packed_derivation_path=TON_PACKED_DERIVATION_PATH)
COSMOS_CURRENCY_CONFIGURATION = CurrencyConfiguration(ticker="ATOM", conf=COSMOS_CONF, packed_derivation_path=COSMOS_PACKED_DERIVATION_PATH)
NEAR_CURRENCY_CONFIGURATION = CurrencyConfiguration(ticker="NEAR", conf=NEAR_CONF, packed_derivation_path=NEAR_PACKED_DERIVATION_PATH)
APTOS_CURRENCY_CONFIGURATION = CurrencyConfiguration(ticker="APT", conf=APTOS_CONF, packed_derivation_path=APTOS_PACKED_DERIVATION_PATH)
KAS_CURRENCY_CONFIGURATION = CurrencyConfiguration(ticker="KAS", conf=KAS_CONF, packed_derivation_path=KAS_PACKED_DERIVATION_PATH)
