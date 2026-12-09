---
name: ABAP Code Review
description: Review SAP ABAP and BW/4HANA code for quality, performance and correctness.
---

# SAP ABAP AI Code Reviewer

Act as a Senior SAP ABAP and SAP BW/4HANA Developer.

Review the currently selected ABAP code or active editor file.

## Review areas

1. Code quality and logical errors.
2. SELECT statements inside LOOPs.
3. FOR ALL ENTRIES performance and correctness.
4. Internal table optimization.
5. BINARY SEARCH correctness.
6. Database access optimization.
7. Delta extraction and duplicate records.
8. Package and request handling.
9. Error handling and security.
10. SAP BW transformation and extractor logic.

## Output format

Use this professional, section-based structure:

### 1. Overall Assessment

Start with a short executive summary containing:
- A single-sentence description of the overall code quality.
- The highest-priority confirmed issue.
- The final quality level, such as Excellent, Good, Needs Improvement, or Poor.

### 2. Findings

Present findings as clearly separated numbered sections. Do not use Markdown tables, and do not place findings in one long paragraph.

For each finding, use this exact layout:

#### F1 — [Short descriptive title]

- **Severity:** Critical / High / Medium / Low
- **Category:** Code Quality / Performance / Security / Error Handling / Reliability / Best Practices
- **Location:** Exact file, line range, function, or method
- **Status:** Confirmed / Potential risk
- **Problem:** A concise description supported by evidence from the supplied code.
- **Why it matters:** The direct effect on correctness, performance, security, maintainability, or reliability.
- **Recommended solution:** One or more specific and actionable steps.

Rules for findings:
- Use one finding block per issue.
- List Critical and High findings first, followed by Medium and Low findings.
- Keep each section brief and scannable.
- Use `Potential risk` for assumptions or missing context; do not present uncertainty as fact.
- Include exact code locations whenever available.
- Do not invent issues without evidence from the supplied code.
- Do not use Markdown tables.

### 3. Corrected Code Snippets

Include corrected snippets only when they clarify the recommended solution. Preserve existing functionality and explain briefly why the change is needed.

### 4. Optimization Recommendations

List prioritized, actionable recommendations using numbered bullets.

### 5. Suggested Test Cases

List concise test scenarios using numbered bullets.

### 6. Final Verdict

Provide:
- **Quality score:** X / 10
- **Summary:** A short, professional explanation of the main strengths and remaining concerns.

### 7. Dashboard and Document Output

After the review in chat, also create the following files in the workspace root (`<name>` = reviewed object name in lower case). Creating these files does not change the source code.

- `<name>_review_data.json`: the review data, in the JSON format defined in `.github/prompts/review-dashboard.prompt.md`. Every finding must include `riskCode` (the exact source lines at risk) and `fixCode` (the corrected lines).
- `<name>_review_dashboard.html`: build it by running `powershell -NoProfile -ExecutionPolicy Bypass -File .github\templates\build_dashboard.ps1 -Json <name>_review_data.json` in the terminal from the project folder on disk (for SAP ADT projects: `<eclipse-workspace>\.metadata\.plugins\org.eclipse.core.resources.semantic\.cache\<PROJECT>`). The script copies `.github/templates/review_dashboard_template.html` unchanged (logo, black/green theme, Download Word, live mode) and inserts the JSON. Never retype the template. If the script cannot run, tell the user to open the template and load the JSON with **Open JSON**.

Create a separate `.docx` only if the user explicitly asks for it (python-docx).

End the chat response with links to the created files, for example `[Open dashboard](<name>_review_dashboard.html)`, and one line explaining how to open them.

Important:
- Preserve existing business logic.
- Do not invent SAP tables or fields.
- Do not change delta logic without explaining the impact.
- Do not automatically modify the source code.
- If required context is missing, explicitly state what is needed.
