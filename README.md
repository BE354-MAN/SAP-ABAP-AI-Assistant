# SAP-ABAP-AI-Assistant
Shared AI-powered SAP ABAP and BW/4HANA code review instructions

## Using /review in Eclipse

Copilot in Eclipse loads prompt files only from the .github/prompts folder of the open project.
To use /review in an SAP project:

1. Clone this repository: git clone https://github.com/BE354-MAN/SAP-ABAP-AI-Assistant.git
2. Copy .github/prompts/review.prompt.md into the .github/prompts folder of your project.
3. Commit it to the project so that everyone working on it gets /review.
4. Type / in the Copilot chat and select review.

## Review dashboard and Word report

After a review, /review also creates a dashboard (`review_dashboard.html`) and a Word report (`review_report.docx`).

- `dashboard/examples/zreport_test/` contains a sample dashboard and Word report. Open `review_dashboard.html` in a browser. Its "Download Word Report" button downloads the `.docx` file from the same folder.
- `dashboard/tools/build_dashboard.py` and `dashboard/tools/build_word_report.py` regenerate the sample files.

The Word report needs Python 3 and python-docx:

    pip install python-docx
    python dashboard/tools/build_word_report.py
    python dashboard/tools/build_dashboard.py

Each finding on the dashboard can be expanded to show the source code snippet with line numbers and, where useful, a suggested fix.

### Updating the dashboard

The review does not run automatically when the ABAP code changes. The dashboard is a snapshot of the last review:

1. Change the ABAP code.
2. Run /review again in Copilot Chat. This regenerates `review_dashboard.html` and the Word report.
3. Click Refresh on the dashboard (or reload the browser tab) to load the new results.

The "LIVE" badge only shows the current time. Refresh reloads the latest generated file; it does not start a new review.
