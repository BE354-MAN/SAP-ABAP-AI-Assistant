# SAP-ABAP-AI-Assistant
Shared AI-powered SAP ABAP and BW/4HANA code review instructions

## Using /review in Eclipse

Copilot in Eclipse loads prompt files only from the .github folder of the open project.
To use /review in an SAP project:

1. Clone this repository: git clone https://github.com/BE354-MAN/SAP-ABAP-AI-Assistant.git
2. Copy the folders `.github/prompts` and `.github/templates` into the `.github` folder of your project.
3. Commit them to the project so that everyone working on it gets /review and the same dashboard.
4. Type / in the Copilot chat and select review.

## How /review works (versions in this repository)

`/review` stores everything in this repository, in `code/<name>/`, and never in the SAP project folder:

1. **Save the code:** `git pull`, then copy the current source into the next version folder `code/<name>/vNNN/`, commit and push. If the code is unchanged since the latest version, no new version is created.
2. **Compare:** diff the new version with the previous version in the repository, and compare with the previous `review_data.json` (New / Resolved / Still open findings).
3. **Review:** run the review checks (including the ABAP performance checklist) on the source saved in the repository.
4. **Outputs:** write `review_data.json`, `<name>_review_dashboard.html` and `README.md` into the version folder, update `code/<name>/versions.json`, commit and push.

The local clone is expected at `%USERPROFILE%\SAP-ABAP-AI-Assistant`.

`code/` is the main folder for all reviewed code. `code/README.md` lists every reviewed object with its latest version, score and dashboard.

Example: `code/ztest_code/v002/ztest_code_review_dashboard.html`.

## Review dashboard (same template for every program)

After a review, the version folder `code/<name>/vNNN/` contains:

- `review_data.json` - the review result (findings with "code at risk" and "fixed code", version and changes).
- `<name>_review_dashboard.html` - built from `.github/templates/review_dashboard_template.html` by

      powershell -NoProfile -ExecutionPolicy Bypass -File .github\templates\build_dashboard.ps1 -Json code\<name>\vNNN\review_data.json -Out code\<name>\vNNN\<name>_review_dashboard.html

The template is the same for every program: VW logo (embedded), black and green theme, KPI tiles
(including the version), severity and category charts, a "Changes from previous version" section,
filterable findings with the code at risk next to the fixed code, and these buttons:

- **Download Word** - downloads the full review as a Word document (.doc).
- **Download JSON**, **Print / PDF**, **Open JSON**.
- **Go live** - select a `review_data.json` file; the dashboard refreshes automatically
  (every 3 seconds) whenever the file changes. Needs Microsoft Edge or Google Chrome.

### Updating the dashboard

The review does not run automatically when the ABAP code changes:

1. Change the ABAP code.
2. Run /review again. It saves a new version in `code/<name>/` and builds its dashboard there.
3. Open the dashboard of the new version (or use **Go live** on its `review_data.json`).

## Python tools (optional)

`dashboard/tools/build_review_outputs.py` builds a dashboard (same template, copied from
`dashboard/template/`) and a `.docx` report from a `review_data.json` that uses line `ranges`:

    pip install python-docx
    python dashboard/tools/build_review_outputs.py dashboard/examples/<program>/review_data.json