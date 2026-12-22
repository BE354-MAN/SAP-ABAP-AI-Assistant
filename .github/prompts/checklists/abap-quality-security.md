# ABAP code quality, error handling and security checklist (review areas 1, 2, 5, 9)

Use only evidence from the supplied code. Mark anything that depends on configuration, data or the authorization model as `Potential risk`.

- Code quality:
  - Naming follows the local convention (for example `lv_`, `lt_`, `ls_`, `gv_`); keyword case and indentation are consistent.
  - Unused variables, types, forms, function calls and includes.
  - Duplicate logic that could be one routine.
  - Commented-out code left in the source.
  - Empty or placeholder header comment; missing event block (for example `START-OF-SELECTION`) where the logic runs.
- Logic:
  - `sy-subrc` not checked after `SELECT`, `READ TABLE`, `CALL FUNCTION` or `CALL METHOD`.
  - `BINARY SEARCH` used on a table that is not sorted by the searched key.
  - Loop variables or work areas declared but not used; results not cleared between loop passes.
- Exceptions:
  - Classic exceptions: `EXCEPTIONS ... OTHERS` present, and `sy-subrc` checked afterwards.
  - Class-based exceptions: `TRY ... CATCH` present around calls that can raise `CX_*`.
  - Messages or log output that hide the failure (for example a message that prints a value after a failed call).
- Security:
  - `AUTHORITY-CHECK` present before reading or changing sensitive data; the object and fields match the data (`Potential risk` if the authorization model is not supplied).
  - Dynamic Open SQL or dynamic WHERE clauses built from strings or user input (injection risk).
  - Hard-coded credentials, client or system IDs, host names, e-mail addresses or other sensitive values.
  - Sensitive data written to output, messages, logs or files.
  - Input values used without validation (for example a unit key or a quantity that can be negative or empty).
- Testability:
  - ABAP Unit test class present for the logic (`Potential risk` if not visible in the supplied code).
- Static checks:
  - State whether ATC or the Code Inspector was run and give the results. If no results were supplied, write `ATC not run - no results supplied`.
