## Context

The Bank OCR kata requires converting fixed-width 3x3 ASCII glyphs into 9-digit account numbers, then applying checksum validation and output status rules. Input is batch-oriented (roughly 500 entries per file), each entry spanning 4 lines where the fourth line is blank. The design must support deterministic parsing, explicit illegible digit handling, and post-processing correction for `ERR`/`ILL` accounts by toggling a single stroke (`|` or `_`).

## Goals / Non-Goals

**Goals:**
- Provide a clear pipeline: parse OCR entry -> decode digits -> validate checksum -> classify output status.
- Ensure unknown digit shapes are represented as `?` and produce `ILL`.
- Implement one-stroke mutation search for `ERR`/`ILL` entries and return exactly one corrected account when unique.
- Return `AMB` with sorted candidate accounts when multiple valid corrections exist.
- Keep modules small and testable with direct mapping to kata test fixtures.

**Non-Goals:**
- Optimizing for non-kata OCR layouts (variable-width fonts, proportional spacing, non-9-digit accounts).
- Probabilistic recognition or machine-learning based disambiguation.
- File transport concerns outside reading OCR text and writing result lines.

## Decisions

1. **Use canonical 3x3 glyph dictionary for decoding**
   - Represent each digit as a 9-character key from 3x3 cells.
   - Rationale: direct lookup is simple, deterministic, and easy to test.
   - Alternative considered: per-segment bitmask model. Rejected for initial implementation because dictionary lookup is easier to read and aligns with kata guidance.

2. **Model account processing as staged pure functions**
   - `split_entries` -> `decode_account` -> `checksum_status` -> `repair_candidates` -> `format_output`.
   - Rationale: each stage can be unit-tested independently and reused in integration tests.
   - Alternative considered: single monolithic parser function. Rejected due to reduced testability and harder debugging.

3. **Generate repair candidates by one-cell toggles over each 3x3 digit**
   - For each digit cell, toggle one character between space and (`|` or `_`) where valid, then decode and validate.
   - Deduplicate candidates and only keep checksum-valid 9-digit results.
   - Rationale: satisfies user story 4 exactly (add/remove one stroke), and works for both `ERR` and `ILL`.
   - Alternative considered: precomputed "neighbors" map per digit. Rejected initially because toggling the raw glyph naturally handles illegible source glyphs and avoids incomplete neighbor tables.

4. **Status precedence and output contract**
   - If account is directly decodable and checksum-valid -> output digits only.
   - Else compute corrections:
     - one valid candidate -> output corrected digits only
     - multiple valid candidates -> output original digits/status `AMB` with candidate list
     - none, and original had `?` -> `ILL`
     - none, and original fully numeric but invalid checksum -> `ERR`
   - Rationale: preserves observed kata output rules while enabling deterministic behavior.

## Risks / Trade-offs

- **[Risk] Ambiguity ordering inconsistency** -> Mitigation: sort candidate strings lexicographically before emitting `AMB`.
- **[Risk] Off-by-one in checksum digit positions** -> Mitigation: explicit tests for known valid/invalid account examples and position-weight tests.
- **[Risk] Over-generation in repair search** -> Mitigation: strict one-toggle-per-candidate rule and set-based deduplication.
- **[Trade-off] Raw toggle search is broader than curated neighbor map** -> Gains completeness for malformed glyphs, at slight runtime overhead acceptable for ~500 entries.
