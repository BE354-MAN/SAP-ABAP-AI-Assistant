from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

from pathlib import Path
out = str(Path(__file__).resolve().parent.parent / 'examples' / 'zreport_test' / 'ZREPORT_TEST_review_report.docx')
doc = Document()
sec = doc.sections[0]
sec.top_margin = Inches(0.7)
sec.bottom_margin = Inches(0.7)

title = doc.add_heading('ZREPORT_TEST Code Review Report', 0)
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
doc.add_paragraph('Source: zreport_test.asprog | Review date: 2026-12-09')

doc.add_heading('1. Overall Assessment', 1)
doc.add_paragraph('The report is well structured, but it will not activate as written. The matching logic can report false matches when bank or address data is missing, and it runs database reads even when no vendors are found.')
doc.add_paragraph('Highest-priority confirmed issues: F2, the LFBK select can read the whole table when no vendors are found, and F3, the bank check can treat missing bank data as matching.')
doc.add_paragraph('Quality level: Needs Improvement. Quality score: 5 / 10.')

doc.add_heading('2. Findings', 1)
findings = [
('F2 - Bank select runs with an empty driver table', 'High | Performance / Reliability | Confirmed', 'Location: FORM process_data, SELECT on LFBK with FOR ALL ENTRIES IN @gt_lfa1 (line 79).', 'RETURN in get_data does not stop process_data. When no vendors are found, FOR ALL ENTRIES with an empty gt_lfa1 reads the entire LFBK table.', 'A run with no matching vendors can read all bank data, which is slow and exposes more data than needed.', 'Wrap the LFBK select in IF gt_lfa1 IS NOT INITIAL, or exit process_data when gt_lfa1 is initial.'),
('F3 - Bank check compares only one record', 'High | Reliability | Confirmed', 'Location: process_data, Bank data check.', 'Only one bank row per partner is compared, and sy-subrc is not checked.', 'Pairs with different or missing bank data can be reported as matching.', 'Compare all bank rows per partner and agree the rule for missing bank data.'),
('F4 - Missing addresses treated as matching', 'High | Reliability / Error Handling | Confirmed', 'Location: process_data, Address check.', 'sy-subrc is not checked. Two missing address rows remain initial and compare as equal.', 'Pairs without address data are reported as matching.', 'Check sy-subrc and agree the rule for missing addresses.'),
('F5 - Unused variable lv_valid', 'Low | Code Quality | Confirmed', 'Location: process_data, DATA(lv_valid).', 'The variable is assigned but never used.', 'Dead code reduces maintainability.', 'Remove lv_valid or use it consistently.'),
('F6 - SELECT * on all tables', 'Medium | Performance | Confirmed', 'Location: get_data and process_data.', 'All columns are read although only selected fields are used.', 'Unnecessary data transfer and memory use.', 'Use explicit column lists.'),
('F7 - Unrestricted selection and no authorization check', 'Medium | Security | Potential risk', 'Location: so_lifnr, get_data and process_data.', 'An empty selection can read all vendors and master data is read without AUTHORITY-CHECK.', 'Sensitive data exposure or excessive data volume. Required authorization objects depend on the system.', 'Add the relevant authority checks and consider limiting the selection.'),
('F8 - Hard-coded texts', 'Low | Best Practices | Confirmed', 'Location: MESSAGE literals and All Data Matched.', 'User-facing texts are literals, and All Data Matched has a trailing space.', 'Translation and consistency are not supported.', 'Move texts to text symbols or a message class.'),
('F9 - Naming and legacy declaration style', 'Low | Code Quality | Confirmed', 'Location: TABLES statement and ls_/gs_ prefixes.', 'The code uses legacy declarations and inconsistent row variable naming.', 'The code is harder to maintain and diagnose.', 'Use DATA declarations and one naming convention.'),
('F10 - Duplicate FOR ALL ENTRIES keys', 'Low | Performance | Potential risk', 'Location: gt_kunnr and gt_adrnr.', 'Duplicate values may be inserted before the database reads.', 'Redundant database work; correctness is not directly affected.', 'Remove duplicates or use sorted/deleted-duplicate key tables.')
]
for title_text, meta, location, problem, impact, solution in findings:
    doc.add_heading(title_text, 2)
    p = doc.add_paragraph(meta)
    p.runs[0].bold = True
    doc.add_paragraph(location)
    doc.add_paragraph('Problem: ' + problem)
    doc.add_paragraph('Why it matters: ' + impact)
    doc.add_paragraph('Recommended solution: ' + solution)

doc.add_heading('3. Corrected Code Snippets', 1)
doc.add_paragraph("LOOP AT gt_lfa1 INTO DATA(ls_lfa1_adr) WHERE adrnr IS NOT INITIAL.\n  INSERT VALUE #( sign = 'I' option = 'EQ' low = ls_lfa1_adr-adrnr ) INTO TABLE gt_adrnr.\nENDLOOP.")

doc.add_heading('4. Optimization Recommendations', 1)
for item in [
'Guard the LFBK select against an empty gt_lfa1 (F2).',
'Replace SELECT * with explicit column lists (F6).',
'Remove duplicate FOR ALL ENTRIES keys (F10).',
'Agree the missing bank/address rules and fix F3/F4.',
'Add authorization checks and limit the selection (F7).']:
    doc.add_paragraph(item, style='List Number')

doc.add_heading('5. Suggested Test Cases', 1)
for item in [
'Compile and activate the program.',
'No vendors selected: no full LFBK read.',
'Matching vendor/customer pair: appears in the result.',
'Different bank accounts: excluded.',
'Missing address or bank data: follows the agreed rule.',
'Vendor without linked customer: skipped.',
'Several vendors sharing a customer: no duplicate output.',
'Empty selection: acceptable run time and data volume.'
]:
    doc.add_paragraph(item, style='List Number')

doc.add_heading('6. Final Verdict', 1)
doc.add_paragraph('Quality score: 5 / 10')
doc.add_paragraph('Summary: The report has a compile-blocking scope error, an unguarded database read, and matching logic that can report false matches. The remaining concerns are performance, authorization, and naming.')

doc.save(out)
print(out)
