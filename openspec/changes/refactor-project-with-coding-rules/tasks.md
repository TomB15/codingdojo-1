## 1. Baseline and Refactor Plan

- [x] 1.1 Capture current `bank_ocr` behavior with a full test run baseline before refactoring.
- [x] 1.2 Identify mixed-responsibility sections in `bank_ocr/core.py` and map them to focused units.
- [x] 1.3 Define a constants inventory for OCR dimensions, status labels, and domain characters to eliminate magic literals.

## 2. Decompose Core Responsibilities

- [x] 2.1 Refactor parsing logic into focused, short helpers with descriptive names.
- [x] 2.2 Refactor checksum/classification logic into small, cohesive units without behavior changes.
- [x] 2.3 Refactor repair/candidate-generation logic into isolated helpers with clear naming.
- [x] 2.4 Refactor formatting and batch orchestration flow into readable, single-purpose functions.

## 3. Naming, Constants, and Comment Cleanup

- [x] 3.1 Rename unclear classes/functions/variables to descriptive domain-aligned names.
- [x] 3.2 Replace remaining magic numbers/strings with descriptively named constants shared where appropriate.
- [x] 3.3 Remove non-essential comments and keep only minimal intent-focused comments for non-obvious logic.

## 4. Verification and Regression Safety

- [x] 4.1 Update/refactor tests to mirror new structure while preserving all existing scenarios and expected outputs.
- [x] 4.2 Add regression assertions that guard output contract stability for valid, `ERR`, `ILL`, and `AMB` results.
- [x] 4.3 Run full test suite and verify behavior parity after refactoring.
