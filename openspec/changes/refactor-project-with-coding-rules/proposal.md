## Why

Current project code works functionally but does not consistently follow team refactoring standards, making it harder to read, maintain, and safely extend. We need a focused refactor now to align the codebase with `coding-rules.md` and reduce long-term maintenance risk.

## What Changes

- Refactor core modules to enforce single responsibility and smaller methods/classes without changing external behavior.
- Rename unclear symbols to descriptive names for functions, classes, variables, and constants.
- Remove magic literals by extracting repeated or domain-critical values into named constants.
- Normalize formatting and keep comments minimal and high-signal.
- Preserve existing behavior through regression tests while improving internal structure.

## Capabilities

### New Capabilities
- `project-code-style-conformance`: Define and enforce refactoring standards based on `coding-rules.md` across implementation and tests.

### Modified Capabilities
- `bank-ocr-account-processing`: Clarify internal structure and naming of OCR processing implementation while preserving all existing input/output behavior.

## Impact

- Affected code: `bank_ocr/` modules and associated tests.
- APIs: no intended public interface or behavior changes.
- Dependencies/systems: no new external dependencies expected; relies on existing test suite for regression safety.
