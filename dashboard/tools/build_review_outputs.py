"""Build review_dashboard.html and review_report.docx from a review_data.json file.

Usage (from the repo root):
    python dashboard/tools/build_review_outputs.py dashboard/examples/<program>/review_data.json

The ABAP source named in report.source must be in the same folder as review_data.json.
Code snippets are read from that file using the line ranges in each finding, so the
line numbers always match the source. Outputs are written to the same folder.
"""
import json
import sys
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / 'template' / 'review_dashboard_template.html'
EMBED_MARKER = '<script id="review-data" type="application/json"></script>'


def load_source(folder, name):
    path = folder / name
    if not path.exists():
        raise SystemExit(f'Source file not found: {path}')
    return path.read_text(encoding='utf-8', errors='replace').splitlines()


def check_ranges(data, line_count):
    for f in data.get('findings', []):
        for start, end in f.get('ranges', []):
            if not (1 <= start <= end <= line_count):
                raise SystemExit(
                    f"{f.get('id')}: lines {start}-{end} are outside the source file ({line_count} lines)."
                )


def build_dashboard(data, out_dir):
    html = TEMPLATE.read_text(encoding='utf-8')
    if EMBED_MARKER not in html:
        raise SystemExit('Embed marker not found in template.')
    # Stop the JSON from closing the script tag.
    payload = json.dumps(data, ensure_ascii=False).replace('</', '<\\/')
    html = html.replace(
        EMBED_MARKER,
        '<script id="review-data" type="application/json">' + payload + '</script>',
    )
    out = out_dir / 'review_dashboard.html'
    out.write_text(html, encoding='utf-8')
    return out


def add_field(doc, label, value):
    if value:
        p = doc.add_paragraph()
        p.add_run(label + ': ').bold = True
        p.add_run(str(value))


def add_code(doc, code):
    for line in code.split('\n'):
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(line or ' ')
        r.font.name = 'Consolas'
        r.font.size = Pt(9)
    doc.add_paragraph()


def build_word_report(data, out_dir):
    report = data.get('report', {})
    doc = Document()
    sec = doc.sections[0]
    sec.top_margin = sec.bottom_margin = Inches(0.7)

    title = doc.add_heading((report.get('name') or 'Code') + ' Code Review Report', 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    parts = [
        'Source: ' + report.get('source', ''),
        'Review date: ' + report.get('date', ''),
        report.get('objectType', ''),
    ]
    doc.add_paragraph(' | '.join(p for p in parts if p.split(': ')[-1]))

    overall = data.get('overall', {})
    doc.add_heading('1. Overall Assessment', 1)
    if overall.get('assessment'):
        doc.add_paragraph(overall['assessment'])
    add_field(doc, 'Highest-priority confirmed issue', overall.get('highestPriority'))
    add_field(doc, 'Quality level', overall.get('qualityLevel'))
    add_field(doc, 'Quality score', str(data.get('score', '')) + ' / 10')

    doc.add_heading('2. Findings', 1)
    for f in data.get('findings', []):
        doc.add_heading(f"{f.get('id', '')}: {f.get('title', '')}", 2)
        meta = doc.add_paragraph()
        meta.add_run('Severity: ').bold = True
        meta.add_run(f.get('severity', '') + '   ')
        meta.add_run('Category: ').bold = True
        meta.add_run(f.get('category', '') + '   ')
        meta.add_run('Status: ').bold = True
        meta.add_run(f.get('status', ''))
        add_field(doc, 'Location', f.get('location'))
        add_field(doc, 'Problem', f.get('problem'))
        add_field(doc, 'Why it matters', f.get('why'))
        add_field(doc, 'Recommended solution', f.get('solution'))
        if f.get('fix'):
            doc.add_paragraph().add_run('Suggested fix:').bold = True
            add_code(doc, f['fix'])

    doc.add_heading('3. Corrected Code Snippets', 1)
    for c in data.get('correctedCode', []):
        doc.add_paragraph().add_run(c.get('title', '')).bold = True
        add_code(doc, c.get('code', ''))

    doc.add_heading('4. Optimization Recommendations', 1)
    for item in data.get('optimization', []):
        doc.add_paragraph(item, style='List Number')

    doc.add_heading('5. Suggested Test Cases', 1)
    for item in data.get('tests', []):
        doc.add_paragraph(item, style='List Number')

    doc.add_heading('6. Final Verdict', 1)
    summary = data.get('verdict', {}).get('summary', '')
    if summary:
        doc.add_paragraph(summary)
    add_field(doc, 'Quality score', str(data.get('score', '')) + ' / 10')

    out = out_dir / 'review_report.docx'
    doc.save(str(out))
    return out


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    json_path = Path(sys.argv[1]).resolve()
    out_dir = json_path.parent
    data = json.loads(json_path.read_text(encoding='utf-8'))

    source = load_source(out_dir, data['report']['source'])
    check_ranges(data, len(source))
    dashboard_data = dict(data, sourceLines=source)

    print('Dashboard:', build_dashboard(dashboard_data, out_dir))
    print('Word report:', build_word_report(data, out_dir))


if __name__ == '__main__':
    main()
