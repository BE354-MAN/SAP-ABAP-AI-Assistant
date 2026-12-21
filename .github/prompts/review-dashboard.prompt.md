---
name: review-dashboard
description: Turn the latest /review result into an HTML dashboard and, if asked, a Word report.
---

# Review Dashboard and Word Report

Use the most recent `/review` result in this chat as the only source. Do not invent findings and do not change the ABAP source.

If there is no `/review` result in this chat, say so and ask the user to run `/review` first.

## Input to read from the review

- Quality score and Final Verdict.
- Overall Assessment (quality level and highest-priority confirmed issue).
- Each finding: ID, title, Severity, Category, Status (Confirmed / Potential risk), Location, Problem, Why it matters, Recommended solution.
- For each finding: the exact source lines at risk (copied verbatim from the reviewed file) and the fixed code for those lines.
- Corrected code snippets, optimization recommendations, and test cases.

## Output files (always, for every program)

Use `<name>` = the reviewed object name in lower case (for example `zreport_test`). Write the files into the repository version folder `<repo>/code/<name>/vNNN/` used by the latest `/review` (`<repo>` = local clone of https://github.com/BE354-MAN/SAP-ABAP-AI-Assistant, default `%USERPROFILE%\SAP-ABAP-AI-Assistant`). Never write them into the SAP project folder.

1. `review_data.json` - the review data in the JSON format below. This is the single source of truth.
2. `<name>_review_dashboard.html` - built from the repository template by running this command in the terminal:

   ```powershell
   powershell -NoProfile -ExecutionPolicy Bypass -File <repo>\.github\templates\build_dashboard.ps1 -Json <repo>\code\<name>\vNNN\review_data.json -Out <repo>\code\<name>\vNNN\<name>_review_dashboard.html
   ```

   Never retype or rewrite the template yourself; the script copies it unchanged and inserts the JSON. If the script cannot be run, tell the user to open `<repo>/.github/templates/review_dashboard_template.html` and load the JSON with **Open JSON**.

When the review is re-run on the same version, overwrite both files in that version folder. Then commit and push them (`git -C <repo> add code/<name>`, `git -C <repo> commit`, `git -C <repo> push`). A dashboard in live mode picks up the new JSON automatically.

The template uses a black and green theme and contains the logo embedded as an image (`<img id="logo" src="data:image/jpeg;base64,...">`). Copy the template byte-for-byte: keep the logo `<img>`, the CSS and the JavaScript unchanged, and only fill the `review-data` script tag.

### JSON format

```json
{
  "report": { "name": "ZREPORT_TEST", "source": "zreport_test.asprog", "date": "YYYY-MM-DD", "objectType": "ABAP Report" },
  "score": 5,
  "overall": { "assessment": "...", "highestPriority": "...", "qualityLevel": "Needs Improvement" },
  "changes": { "resolved": ["F1"], "new": ["F5"], "stillOpen": ["F2"], "codeChanges": "Summary of the source changes since the previous version." },
  "findings": [
    {
      "id": "F1", "title": "...", "severity": "High", "category": "Performance", "status": "Confirmed",
      "location": "Lines 79-83 (FORM process_data)",
      "problem": "...", "why": "...", "solution": "...",
      "riskCode": "exact source lines that contain the problem",
      "fixCode": "the corrected version of those lines"
    }
  ],
  "correctedCode": [ { "title": "...", "code": "..." } ],
  "optimization": [ "..." ],
  "tests": [ "..." ],
  "verdict": { "summary": "..." }
}
```

Rules:
- `severity` is one of Critical, High, Medium, Low. `status` is Confirmed or Potential risk.
- `changes` lists finding IDs compared with the previous version: `new`, `resolved`, `stillOpen`. Use empty arrays and `"codeChanges": ""` for a first review.
- `riskCode` must be copied from the source, not paraphrased. `fixCode` must preserve existing functionality.
- The JSON must be valid (double quotes, `\n` for line breaks, `\"` for quotes inside strings).

## Dashboard features (provided by the template)

KPI tiles, severity bar chart, category donut, filterable findings with "Code at risk" and "Fixed code" side by side, corrected code, optimization, test cases, and buttons for Download Word (.doc), Mail to dev, Download JSON, Print / PDF, Open JSON and Go live (auto-refresh when the JSON file changes).

**Mail to dev** asks for the developer's e-mail address (remembered for the next time) and downloads an e-mail draft (`<name>_vNNN_review_mail.eml`) with a short summary of the score and findings in the body and the Word report attached. Opening the `.eml` file in Outlook shows the draft ready to send. An optional `"mailTo"` field in `review_data.json` pre-fills the address.

## Word report

The dashboard's **Download Word** button produces the Word report. Create a separate `<name>_review_report.docx` only if the user explicitly asks for a .docx file; then use python-docx with these headings, in order:
1. Overall Assessment
2. Findings (one heading per finding, with its fields)
3. Corrected Code Snippets
4. Optimization Recommendations
5. Suggested Test Cases
6. Final Verdict

Use python-docx if it is available. If it is not, tell the user to run `pip install python-docx`, or offer to save the report as `review_report.html` that can be opened and saved as Word.

## Final response

After the dashboard is built, open it in the user's default browser by running `Start-Process "<repo>\code\<name>\vNNN\<name>_review_dashboard.html"` in the terminal.

List the file paths created and say how to open them. Keep the response short.
