## 1. OCR Parsing Foundation

- [x] 1.1 Implement canonical 3x3 glyph mapping for digits `0-9` and unknown fallback to `?`.
- [x] 1.2 Implement entry parsing that reads 4-line OCR records and splits each record into 9 glyph cells.
- [x] 1.3 Add unit tests for decoding all digits and mixed sample `123456789`.

## 2. Account Validation and Status Classification

- [x] 2.1 Implement checksum validator using right-to-left digit weighting `(d1..d9)` mod 11.
- [x] 2.2 Implement account classification rules for valid, `ERR`, and `ILL` states prior to repair.
- [x] 2.3 Add tests for known valid and invalid checksum cases from kata examples.

## 3. One-Stroke Repair Engine

- [x] 3.1 Implement one-stroke candidate generation by adding/removing one `|` or `_` in a single glyph.
- [x] 3.2 Implement candidate filtering to keep only fully numeric, checksum-valid accounts.
- [x] 3.3 Implement ambiguity resolution: unique candidate replaces original, multiple candidates emit `AMB` with sorted list.
- [x] 3.4 Add tests for `ERR`/`ILL` recovery, unrecoverable `ILL`, and required `AMB` examples.

## 4. End-to-End Processing and Output

- [x] 4.1 Implement batch processor that transforms OCR input files into one output row per account.
- [x] 4.2 Implement output formatter that emits `"<account>"`, `"<account> ERR"`, `"<account> ILL"`, or `"<account> AMB [..]"`.
- [x] 4.3 Add end-to-end tests using provided use cases to verify full pipeline behavior.
