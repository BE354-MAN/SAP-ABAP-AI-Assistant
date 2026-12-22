# ABAP CDS and DDIC checklist (review area 11)

Apply to CDS data definitions (`.asddls`, `.apddls`) and DDIC objects.

- Keys: key fields are contiguous and start at the first position, and the declared key is unique in the output.
- GROUP BY: every non-aggregated field is grouped, and aggregates use valid syntax (for example COUNT DISTINCT).
- NULL handling: aggregates over left outer joins, and whether NULL results are acceptable.
- Semantics: amount and quantity fields have currency or unit annotations.
- Access control: the authorizationCheck setting matches the data sensitivity, and a DCL exists where required.
- Scale: large views have selection parameters or filters.
- Consumer needs: preserveKey is set where consumers depend on keys.
