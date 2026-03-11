## Why

The bank's OCR ingest stream currently produces 3x3 glyph text that is not translated into usable account numbers, preventing automated downstream validation and reporting. We need a deterministic Bank OCR pipeline now so scanned batches can be parsed, validated, and triaged with clear statuses (`ERR`, `ILL`, `AMB`).

## What Changes

- Add parsing for fixed-format OCR entries (4 lines per entry, 9 digits per account) into normalized account numbers.
- Add checksum validation using the Bank OCR rule to classify valid and invalid numbers.
- Add result formatting that emits one output line per account with optional status markers (`ERR`, `ILL`).
- Add single-stroke correction logic (add/remove one `|` or `_`) for `ERR`/`ILL` entries and emit corrected account, `AMB`, or `ILL` as required.
- Add kata-aligned test coverage for canonical examples and ambiguity cases.

## Capabilities

### New Capabilities
- `bank-ocr-account-processing`: Parse OCR account entries, validate checksum, classify status, and attempt single-stroke correction with deterministic output rules.

### Modified Capabilities
- None.

## Impact

- Affected code: new Bank OCR parser/validator modules, correction engine, and tests.
- APIs: introduces a processing interface that accepts OCR text entries and returns formatted account results.
- Dependencies/systems: no external services required; uses in-repo test fixtures for kata examples.
