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

The "LIVE" badge shows the current time; the dashboard content is a snapshot of the review. Use Refresh after a new review regenerates the file.
