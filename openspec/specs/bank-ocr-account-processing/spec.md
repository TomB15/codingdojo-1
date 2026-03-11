## Purpose

Define behavior for parsing OCR account entries, validating checksums, formatting output status markers, and one-stroke account repair.

## Requirements

### Requirement: Parse OCR entries into account digits
The system SHALL parse OCR input as entries of exactly 4 lines, where the first 3 lines encode a 9-digit account number in fixed-width 3x3 glyph cells and the fourth line is blank.

#### Scenario: Parse a valid OCR entry
- **WHEN** the system receives a correctly formatted 4-line OCR entry representing 9 recognizable glyphs
- **THEN** it returns a 9-character numeric account string decoded from those glyphs

#### Scenario: Mark illegible glyphs during parsing
- **WHEN** one or more 3x3 glyphs do not match any known digit pattern
- **THEN** each unmatched glyph position is represented as `?` in the parsed account string

### Requirement: Validate account checksum
The system SHALL validate parsed 9-digit numeric accounts using the checksum formula `(d1 + 2*d2 + ... + 9*d9) mod 11 = 0`, where `d1` is the rightmost digit and `d9` is the leftmost digit.

#### Scenario: Checksum valid account
- **WHEN** the parsed account contains only digits and satisfies the checksum formula
- **THEN** the account is classified as valid with no error status

#### Scenario: Checksum invalid account
- **WHEN** the parsed account contains only digits and does not satisfy the checksum formula
- **THEN** the account is classified with status `ERR`

### Requirement: Emit formatted output with OCR status markers
The system SHALL emit one output row per account entry, containing the account text followed by an optional status column.

#### Scenario: Output valid account row
- **WHEN** an account is valid and unambiguous
- **THEN** the output row contains only the 9-digit account number

#### Scenario: Output illegible account row
- **WHEN** an account contains one or more `?` and cannot be uniquely repaired
- **THEN** the output row contains the account text followed by `ILL`

### Requirement: Repair illegible or invalid accounts with one-stroke edits
For accounts initially classified as `ERR` or `ILL`, the system SHALL search candidate accounts formed by adding or removing exactly one pipe (`|`) or underscore (`_`) in a single digit glyph and retain candidates that decode to 9 digits with valid checksum.

#### Scenario: Unique valid repair
- **WHEN** exactly one valid checksum account can be produced by a one-stroke glyph edit
- **THEN** the system outputs the repaired account with no status suffix

#### Scenario: Multiple valid repairs
- **WHEN** more than one valid checksum account can be produced by one-stroke glyph edits
- **THEN** the system outputs the original account with status `AMB` and the candidate list

#### Scenario: No valid repair for invalid numeric account
- **WHEN** an `ERR` account has no valid checksum candidates from one-stroke edits
- **THEN** the system keeps status `ERR`
