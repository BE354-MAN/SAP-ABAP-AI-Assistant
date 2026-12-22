---
name: review-dashboard
description: Turn the latest /review result into an HTML dashboard (review_data.json, publish_review.ps1) and, if asked, a Word report.
---

# Review Dashboard and Word Report

Use the most recent `/review` result in this chat as the only source. Do not invent findings and do not change the ABAP source.

If there is no `/review` result in this chat, say so and ask the user to run `/review` first.

## Input to read from the review

- Quality score, quality level and Final Verdict.
- Overall Assessment (quality level, highest-priority confirmed issue, changes since the previous version).
- Each finding: ID, title, Severity, Category, Status (Confirmed / Potential risk), Lifecycle (Open / Accepted risk / Won't fix), Location, Problem, Why it matters, Recommended solution.
- For each finding: the exact source lines at risk (copied verbatim from the reviewed file) and the fixed code for those lines.
- Corrected code snippets, optimization recommendations, test cases and static checks.

## Output files

Everything goes into the repository version folder `<repo>/code/<name>/vNNN/`, where `<name>` is the object name in lower case. Never write them into the SAP project folder.

1. `review_data.json`: written by you, in the format below. It is the single source of truth.
2. `publish_review.ps1` (see `/review`, Step 4) does the rest: it sets `version`, `reviewedAt` (real clock), `report.date`, `gate` and `history` (from `versions.json`), checks the JSON, builds the dashboard from the template, writes the version README and the repository index, commits and pushes, and opens the dashboard.

Never retype or rewrite the template yourself. If the script cannot run, tell the user to open `<repo>/.github/templates/review_dashboard_template.html` and load the JSON with **Open JSON**.

## JSON format

```json
{
  "report": { "name": "ZTEST_CODE", "source": "ztest_code.asprog", "date": "YYYY-MM-DD", "objectType": "ABAP Report" },
  "score": 7,
  "overall": { "assessment": "...", "highestPriority": "...", "qualityLevel": "Good" },
  "changes": { "resolved": ["F5"], "new": ["F10"], "stillOpen": ["F1"], "codeChanges": "Summary of the source changes since the previous version." },
  "findings": [
    {
      "id": "F1", "title": "...", "severity": "High", "category": "Performance", "status": "Confirmed", "lifecycle": "Open",
      "location": "Lines 79-83 (FORM process_data)",
      "problem": "...", "why": "...", "solution": "...",
      "riskCode": "exact source lines that contain the problem",
      "fixCode": "the corrected version of those lines"
    }
  ],
  "correctedCode": [ { "title": "...", "code": "..." } ],
  "optimization": [ "..." ],
  "tests": [ "..." ],
  "staticChecks": [ "ATC not run - no results supplied" ],
  "mailTo": "developer@example.com",
  "verdict": { "summary": "..." }
}
```

Fields set by the script (do not write them): `version`, `reviewedAt`, `report.date`, `gate`, `history`.

Rules:
- `severity` is one of Critical, High, Medium, Low.
- `status` is Confirmed or Potential risk. `lifecycle` is Open, Accepted risk or Won't fix.
- `changes` lists finding IDs compared with the previous version: `new`, `resolved`, `stillOpen`. Use empty arrays and `"codeChanges": ""` for a first review.
- IDs are stable: never reuse an ID for a different finding.
- `riskCode` must be copied from the source, not paraphrased. `fixCode` must preserve existing functionality. Use `n/a` when there is no code.
- `staticChecks` is a list of strings. Use `ATC not run - no results supplied` when no results exist.
- `mailTo` is optional and pre-fills the address in the Mail to dev button.
- The JSON must be valid (double quotes, `\n` for line breaks, `\"` for quotes inside strings).

## Dashboard features (provided by the template)

KPI tiles (score, version, quality gate, findings, confirmed, potential risk, Critical/High), score trend chart across versions, severity bar chart, category donut, filterable findings with lifecycle badge, "Code at risk" and "Fixed code" side by side, changes from the previous version, corrected code, optimization, test cases, static checks, verdict, and buttons for Download Word (.doc), Mail to dev, Download JSON, Print / PDF, Open JSON and Go live (auto-refresh when the JSON file changes).

**Mail to dev** asks for the developer's e-mail address (remembered for the next time) and downloads an e-mail draft (`<name>_vNNN_review_mail.eml`) with a short summary in the body and the Word report attached. Opening the `.eml` file in Outlook shows the draft ready to send.

## Word report

The dashboard's **Download Word** button produces the Word report as `.doc` (HTML-based, opens in Word). It has these headings, in order:
1. Overall Assessment (with quality gate)
2. Findings (one heading per finding, including lifecycle)
3. Corrected Code Snippets
4. Optimization Recommendations
5. Suggested Test Cases
6. Static Checks
7. Final Verdict

Create a separate `<name>_review_report.docx` only if the user explicitly asks for a .docx file. Then use python-docx with the same headings. If python-docx is not installed, tell the user to run `pip install python-docx`.

## Final response

List the file paths created and say how to open them (the dashboard opens automatically after publishing). Keep the response short.
