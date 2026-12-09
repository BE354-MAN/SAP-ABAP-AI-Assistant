# SAP-ABAP-AI-Assistant
Shared AI-powered SAP ABAP and BW/4HANA code review instructions

## Using /review in Eclipse

Copilot in Eclipse loads prompt files only from the .github folder of the open project.
To use /review in an SAP project:

1. Clone this repository: git clone https://github.com/BE354-MAN/SAP-ABAP-AI-Assistant.git
2. Copy the folders `.github/prompts` and `.github/templates` into the `.github` folder of your project.
3. Commit them to the project so that everyone working on it gets /review and the same dashboard.
4. Type / in the Copilot chat and select review.

## Review dashboard (same template for every program)

After a review, /review creates two files for the reviewed object `<name>`:

- `<name>_review_data.json` - the review result (findings with "code at risk" and "fixed code").
- `<name>_review_dashboard.html` - built from `.github/templates/review_dashboard_template.html` by

      powershell -NoProfile -ExecutionPolicy Bypass -File .github\templates\build_dashboard.ps1 -Json <name>_review_data.json

The template is the same for every program: VW logo (embedded), black and green theme, KPI tiles,
severity and category charts, filterable findings with the code at risk next to the fixed code,
and these buttons:

- **Download Word** - downloads the full review as a Word document (.doc).
- **Download JSON**, **Print / PDF**, **Open JSON**.
- **Go live** - select the `<name>_review_data.json` file; the dashboard refreshes automatically
  (every 3 seconds) whenever the file changes. Needs Microsoft Edge or Google Chrome.

For SAP ADT projects the project folder on disk is
`<eclipse-workspace>\.metadata\.plugins\org.eclipse.core.resources.semantic\.cache\<PROJECT>`.

Example: `dashboard/examples/zreport_test/zreport_test_review_dashboard.html`.

### Updating the dashboard

The review does not run automatically when the ABAP code changes:

1. Change the ABAP code.
2. Run /review again. It rewrites `<name>_review_data.json` and `<name>_review_dashboard.html`.
3. A dashboard in **Go live** mode updates by itself; otherwise reload the browser tab.

## Python tools (optional)

`dashboard/tools/build_review_outputs.py` builds a dashboard (same template, copied from
`dashboard/template/`) and a `.docx` report from a `review_data.json` that uses line `ranges`:

    pip install python-docx
    python dashboard/tools/build_review_outputs.py dashboard/examples/<program>/review_data.json