# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.2.0] - 2026-10-15

### Removed

- `PayinExtraDataID.SOL_TEMPLATE`, Exchange no longer accepts a 37 bytes `payin_extra_data`

### Added

- Optional `payin_extra_data` argument in `perform_valid_swap_from_custom()` of the test runner

## [0.1.0] - 2025-12-10

### Change

- Added the THORSWAP only test filter in runner

## [0.0.6] - 2025-12-10

### Change

- Adapt eth client for latest eth binary (Ethereum subconfig contains now the fees ticker & decimal for Dynamic Networks management)

## [0.0.5] - 2025-09-18

### Fix

- Cross-feed support

## [0.0.4] - 2025-06-04

### Fix

- First PyPi publish

## [0.0.3] - 2025-05-30

### Fix

- Fix issue when publishing to PyPi (https://github.com/pypa/twine/issues/1216)

## [0.0.1] - 2025-05-30

### Added

- Initial version
