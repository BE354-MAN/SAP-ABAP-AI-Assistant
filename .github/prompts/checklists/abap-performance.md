# ABAP performance checklist (review area 12)

Check each item against the supplied code. For each finding, name the cost (for example "nested loop, cost grows with the product of both table sizes") and the data volume needed to confirm it. If the volume is unknown, use `Potential risk`.

- Internal tables:
  - Table type matches the access pattern: HASHED or SORTED for key reads on large tables; STANDARD only with a sorted key and BINARY SEARCH, or with a small size.
  - `READ TABLE ... WITH KEY` on a STANDARD table inside a LOOP, or a nested `LOOP AT` over two large tables.
  - `LOOP AT ... WHERE` or `TRANSPORTING NO FIELDS` missing where a filter or existence check is enough.
  - `DELETE`, `INSERT` or `SORT` inside a loop; `COLLECT`, `SORT` and `DELETE ADJACENT DUPLICATES` with the wrong keys.
- Loops and copies:
  - Work-area copies (`INTO wa`) where `ASSIGNING <fs>` would avoid copying large rows.
  - `MOVE-CORRESPONDING` or `INTO CORRESPONDING FIELDS` inside large loops.
  - String building (`CONCATENATE`, `&&`) inside loops; unnecessary copies of whole internal tables.
- Open SQL:
  - `SELECT *` or fields that are not used.
  - `SELECT SINGLE` or `UP TO n ROWS` where a key or limit is missing.
  - Filters done in ABAP that could be in the WHERE clause; aggregation or sorting done in ABAP instead of `GROUP BY` or `ORDER BY`.
  - `SELECT`, `UPDATE`, `DELETE` or `COMMIT WORK` inside a loop instead of set-based statements.
  - `FOR ALL ENTRIES` with a driver table that may be empty, or with duplicate keys.
  - `BYPASSING BUFFER` or buffering choices, where the table is read often.
- Memory and resources:
  - Large internal tables not cleared or freed after use; whole tables read when only a count or existence check is needed.
  - Data declared inside loops that could be declared once.
- Scalability:
  - `PACKAGE SIZE` or `UP TO n ROWS` for large extractions; parallel processing noted as a potential risk only.
- Measurement:
  - The review is static and does not measure runtime. Suggest ST05 (SQL trace), SAT or runtime analysis to confirm performance findings.
