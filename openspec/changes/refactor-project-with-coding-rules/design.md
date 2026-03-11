## Context

The project currently contains working Bank OCR functionality, but the codebase needs consistency with the team refactoring rules in `coding-rules.md`: single responsibility, short methods/classes, descriptive names, standard formatting, minimal comments, and replacing magic literals with named constants. The change is primarily internal and quality-focused, so behavior must remain stable while structure improves.

## Goals / Non-Goals

**Goals:**
- Apply `coding-rules.md` to production code and tests in a consistent, auditable way.
- Refactor `bank_ocr` modules into clearer responsibilities with smaller units.
- Improve naming clarity and remove magic constants without altering public behavior.
- Retain or improve regression coverage to prove behavior is unchanged.

**Non-Goals:**
- Adding new Bank OCR product features.
- Changing established input/output contracts for parsing, validation, or formatting.
- Introducing new third-party dependencies solely for refactor style enforcement.

## Decisions

1. **Refactor by responsibility boundaries first**
   - Split mixed concerns (parsing, validation, repair, formatting) into cohesive helpers/modules as needed.
   - Rationale: this directly enforces single responsibility and makes later renaming safer.
   - Alternative: rename-only refactor first. Rejected because names without structural boundaries still leave high coupling.

2. **Codify domain literals as named constants**
   - Move OCR dimensions, line counts, status tokens, and character sets into descriptive constants.
   - Rationale: removes hidden assumptions and supports simpler tests.
   - Alternative: keep inline literals for brevity. Rejected due to readability and maintainability risks.

3. **Use regression tests as refactor guardrails**
   - Maintain current test scenarios and add focused regression checks for unchanged output formatting and status behavior.
   - Rationale: minimizes functional risk while enabling aggressive internal cleanup.
   - Alternative: rely on manual review only. Rejected because subtle behavior regressions are easy to miss.

4. **Keep comments sparse and intent-focused**
   - Prefer expressive names and decomposition over explanatory comments; keep comments only for non-obvious domain constraints.
   - Rationale: aligns with coding rules and reduces comment drift.

## Risks / Trade-offs

- **[Risk] Refactor introduces subtle behavior regressions** -> Mitigation: run full test suite after each refactor slice and keep small incremental commits/tasks.
- **[Risk] Over-fragmentation from short methods** -> Mitigation: split only when it improves readability and ownership boundaries.
- **[Risk] Inconsistent interpretation of coding rules** -> Mitigation: define explicit checklist tasks and acceptance tests tied to each rule.
- **[Trade-off] More constants and helper functions increase file count** -> Gains readability and maintainability at the cost of extra navigation.
