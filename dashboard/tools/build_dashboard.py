"""Build the review dashboard for ZREPORT_TEST.

Writes review_dashboard.html into dashboard/examples/zreport_test/.
The findings, including source code snippets, are defined in FINDINGS below.
"""
from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / 'examples' / 'zreport_test' / 'review_dashboard.html'
DOCX = 'ZREPORT_TEST_review_report.docx'
SCORE = '5 / 10'
LEVEL = 'Needs Improvement'

# (id, severity, status, category, title, location, problem, start_line, code, fix)
FINDINGS = [
    ('F2', 'High', 'Confirmed', 'Performance / Reliability',
     'Bank select runs with an empty driver table',
     'FORM process_data', 
     'RETURN in get_data does not stop process_data. When no vendors are found, '
     'FOR ALL ENTRIES with an empty gt_lfa1 reads the entire LFBK table.',
     79,
     """SELECT * FROM lfbk
  FOR ALL ENTRIES IN @gt_lfa1
  WHERE lifnr = @gt_lfa1-lifnr
  INTO TABLE @gt_lfbk.
SORT gt_lfbk BY lifnr.""",
     """IF gt_lfa1 IS NOT INITIAL.
  SELECT * FROM lfbk
    FOR ALL ENTRIES IN @gt_lfa1
    WHERE lifnr = @gt_lfa1-lifnr
    INTO TABLE @gt_lfbk.
  SORT gt_lfbk BY lifnr.
ENDIF."""),
    ('F3', 'High', 'Confirmed', 'Reliability',
     'Bank check compares only one record',
     'FORM process_data, bank data check',
     'Only the first bank row per partner is compared, and sy-subrc is not checked. '
     'If neither partner has bank data, both work areas are blank and the pair passes.',
     135,
     """READ TABLE gt_lfbk INTO DATA(ls_lfbk)
  WITH KEY lifnr = gs_lfa1-lifnr BINARY SEARCH.
READ TABLE gt_knbk INTO DATA(ls_knbk)
  WITH KEY kunnr = gs_kna1-kunnr BINARY SEARCH.

IF ls_lfbk-bankn <> ls_knbk-bankn OR
   ls_lfbk-bankl <> ls_knbk-bankl OR
   ls_lfbk-banks <> ls_knbk-banks.
  CONTINUE.  " Skip bank data mismatches
ENDIF.""",
     None),
    ('F4', 'High', 'Confirmed', 'Reliability / Error Handling',
     'Missing addresses treated as matching',
     'FORM process_data, address check',
     'sy-subrc is not checked after the address reads. Two missing addresses leave both '
     'work areas blank, so the comparison passes.',
     118,
     """IF gs_lfa1-adrnr IS NOT INITIAL.
  READ TABLE gt_adrc INTO ls_adr_v
    WITH KEY addrnumber = gs_lfa1-adrnr BINARY SEARCH.
ENDIF.
IF gs_kna1-adrnr IS NOT INITIAL.
  READ TABLE gt_adrc INTO ls_adr_c
    WITH KEY addrnumber = gs_kna1-adrnr BINARY SEARCH.
ENDIF.""",
     """READ TABLE gt_adrc INTO ls_adr_v
  WITH KEY addrnumber = gs_lfa1-adrnr BINARY SEARCH.
IF sy-subrc <> 0.
  CONTINUE.  " Rule for missing addresses to be agreed
ENDIF."""),
    ('F6', 'Medium', 'Confirmed', 'Performance',
     'SELECT * on all tables',
     'FORM get_data and FORM process_data',
     'Every column of LFA1, KNA1, ADRC, LFBK and KNBK is read, although only a few fields are used.',
     30,
     """SELECT * FROM lfa1
  WHERE lifnr IN @so_lifnr
  INTO TABLE @gt_lfa1.""",
     None),
    ('F7', 'Medium', 'Potential risk', 'Security',
     'Unrestricted selection and no authorization check',
     'Selection screen; data reads in get_data and process_data',
     'An empty so_lifnr reads all vendors, and bank and address data are read without '
     'AUTHORITY-CHECK. The required authorization objects depend on the system.',
     13,
     """SELECT-OPTIONS: so_lifnr FOR lfa1-lifnr.""",
     None),
    ('F5', 'Low', 'Confirmed', 'Code Quality',
     'Unused variable lv_valid',
     'FORM process_data',
     'The variable is assigned but never read.',
     96,
     """DATA(lv_valid) = abap_true.""",
     None),
    ('F8', 'Low', 'Confirmed', 'Best Practices',
     'Hard-coded texts',
     'FORM get_data; FORM process_data',
     'User-facing texts are literals, not text symbols or a message class. '
     "'All Data Matched ' has a trailing space.",
     35,
     """MESSAGE 'No vendors found' TYPE 'I' DISPLAY LIKE 'E'.
...
gs_result-message = 'All Data Matched '.""",
     None),
    ('F9', 'Low', 'Confirmed', 'Code Quality',
     'Naming and legacy declarations',
     'Program header; FORM process_data',
     'The legacy TABLES statement is used, and the same row type uses both ls_ and gs_ prefixes.',
     2,
     """TABLES: lfa1, kna1.
...
LOOP AT gt_lfa1 INTO DATA(ls_lfa1) WHERE kunnr IS NOT INITIAL.
...
LOOP AT gt_lfa1 INTO DATA(gs_lfa1).""",
     None),
    ('F10', 'Low', 'Potential risk', 'Performance',
     'Duplicate range values',
     'FORM process_data',
     'Vendors that share a customer or address add duplicate values before the '
     'FOR ALL ENTRIES selects.',
     48,
     """LOOP AT gt_lfa1 INTO DATA(ls_lfa1) WHERE kunnr IS NOT INITIAL.
  INSERT VALUE #( sign = 'I' option = 'EQ' low = ls_lfa1-kunnr ) INTO TABLE gt_kunnr.
ENDLOOP.""",
     None),
]


def numbered(code, start):
    rows = []
    for i, line in enumerate(code.split('\n')):
        num = '' if line.strip() == '...' else str(start + i)
        rows.append(f'<span class="ln">{num}</span>{escape(line)}')
    return '\n'.join(rows)


def finding_html(f):
    fid, sev, status, cat, title, loc, problem, start, code, fix = f
    fix_html = ''
    if fix:
        fix_html = f'<div class="code-label fix">Suggested fix</div><pre class="code fix-code">{escape(fix)}</pre>'
    return f'''<details class="finding" data-sev="{sev}" data-status="{status}">
<summary><span class="sev sev-{sev.lower()}">{sev}</span><span class="ftitle"><b>{fid}</b> &mdash; {escape(title)}<small>{escape(cat)} &middot; {escape(loc)}</small></span><span class="status">{status}</span><span class="chev">&#9662;</span></summary>
<div class="fbody"><p>{escape(problem)}</p>
<div class="code-label">Source &middot; zreport_test.asprog, from line {start}</div><pre class="code">{numbered(code, start)}</pre>{fix_html}</div>
</details>'''


sev_count = {s: sum(1 for f in FINDINGS if f[1] == s) for s in ('High', 'Medium', 'Low')}
total = len(FINDINGS)
confirmed = sum(1 for f in FINDINGS if f[2] == 'Confirmed')
pct = {s: round(100 * n / total) for s, n in sev_count.items()}
h_end = pct['High']
m_end = h_end + pct['Medium']
bar_max = max(sev_count.values())

html = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ZREPORT_TEST | Review Dashboard</title>
<style>
:root{{--navy:#071a33;--blue:#001e50;--cyan:#00b1eb;--ink:#172033;--muted:#667085}}
*{{box-sizing:border-box}}body{{margin:0;font-family:"Segoe UI",Arial,sans-serif;background:radial-gradient(circle at 90% 0,#d9eaff 0,#eef3f8 28%,#f7f9fc 70%);color:var(--ink)}}
header{{height:86px;background:linear-gradient(120deg,var(--navy),#0b2f63);color:#fff;display:flex;align-items:center;justify-content:space-between;padding:0 34px;box-shadow:0 8px 24px #091d3626}}
.brand{{display:flex;align-items:center;gap:18px}}.vw{{width:50px;height:50px;border:2px solid #fff;border-radius:50%;display:grid;place-items:center;font-weight:900}}.sap{{font-size:24px;font-weight:800}}.sap span{{background:#00a9e0;padding:3px 7px;border-radius:5px;margin-right:5px}}
.live{{display:flex;align-items:center;gap:8px;background:#ffffff17;border:1px solid #ffffff26;padding:8px 12px;border-radius:999px;font-size:13px}}.pulse{{width:9px;height:9px;border-radius:50%;background:#4ade80;animation:pulse 2s infinite}}@keyframes pulse{{70%{{box-shadow:0 0 0 8px #4ade8000}}}}
main{{max-width:1440px;margin:auto;padding:28px}}.title-row{{display:flex;justify-content:space-between;align-items:flex-end;margin-bottom:20px}}.title-row h1{{margin:0;font-size:29px}}.title-row p{{margin:5px 0 0;color:var(--muted)}}
.actions{{display:flex;gap:10px}}.btn{{border:0;border-radius:8px;padding:11px 15px;font-weight:700;text-decoration:none;display:inline-flex;align-items:center;gap:8px;cursor:pointer;font-size:14px}}.btn-primary{{background:var(--cyan);color:#04243a}}.btn-word{{background:var(--blue);color:#fff}}.btn:hover{{transform:translateY(-2px);box-shadow:0 8px 18px #001e5030}}
.kpis{{display:grid;grid-template-columns:repeat(5,1fr);gap:14px}}.kpi,.panel{{background:#fff;border:1px solid #e4eaf2;border-radius:12px;box-shadow:0 5px 18px #1d3e6410}}.kpi{{padding:18px;animation:rise .55s ease both}}.kpi:nth-child(2){{animation-delay:.08s}}.kpi:nth-child(3){{animation-delay:.16s}}.kpi:nth-child(4){{animation-delay:.24s}}.kpi:nth-child(5){{animation-delay:.32s}}@keyframes rise{{from{{opacity:0;transform:translateY(12px)}}to{{opacity:1;transform:none}}}}
.kpi-label{{color:var(--muted);font-size:12px;text-transform:uppercase;letter-spacing:.7px}}.kpi-value{{font-size:30px;font-weight:800;margin-top:7px}}.kpi-note{{font-size:12px;color:var(--muted);margin-top:3px}}
.grid{{display:grid;grid-template-columns:1.15fr .85fr;gap:16px;margin-top:16px}}.panel{{padding:18px}}.panel h2{{margin:0 0 16px;font-size:16px}}
.chart{{height:220px;display:flex;align-items:flex-end;justify-content:space-around;border-bottom:1px solid #dfe6ef}}.bar-wrap{{height:100%;display:flex;flex-direction:column;justify-content:flex-end;align-items:center;gap:7px}}.bar{{width:54px;border-radius:8px 8px 2px 2px;animation:grow .8s ease both;transform-origin:bottom}}@keyframes grow{{from{{transform:scaleY(0)}}}}
.bar.high{{background:linear-gradient(#ef4444,#dc2626)}}.bar.medium{{background:linear-gradient(#fbbf24,#f59e0b)}}.bar.low{{background:linear-gradient(#4ade80,#21a366)}}.bar-label{{font-size:12px;color:var(--muted)}}
.donut-row{{display:flex;align-items:center;gap:24px}}.donut{{width:150px;height:150px;border-radius:50%;background:conic-gradient(#ef4444 0 {h_end}%,#f59e0b {h_end}% {m_end}%,#21a366 {m_end}% 100%);display:grid;place-items:center}}.donut:after{{content:"{total}";width:92px;height:92px;border-radius:50%;background:#fff;display:grid;place-items:center;font-size:28px;font-weight:800}}
.legend{{display:grid;gap:10px;font-size:13px}}.dot{{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:8px}}.dot.high{{background:#ef4444}}.dot.medium{{background:#f59e0b}}.dot.low{{background:#21a366}}
.toolbar{{display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;gap:10px;flex-wrap:wrap}}.filters{{display:flex;gap:8px}}select,.toolbar button{{border:1px solid #d6dee9;border-radius:7px;padding:8px;background:#fff;font-size:13px;cursor:pointer}}
.finding{{border:1px solid #edf0f4;border-radius:10px;margin:8px 0;overflow:hidden;transition:box-shadow .2s}}.finding[open]{{box-shadow:0 6px 18px #1d3e6414}}.finding.hide{{display:none}}
summary{{display:grid;grid-template-columns:76px 1fr auto 20px;gap:12px;align-items:center;padding:12px 14px;cursor:pointer;list-style:none}}summary::-webkit-details-marker{{display:none}}summary:hover{{background:#f7f9fc}}
.ftitle{{font-size:14px}}.ftitle small{{display:block;color:var(--muted);font-size:12px;margin-top:3px}}.chev{{color:var(--muted);transition:transform .2s}}.finding[open] .chev{{transform:rotate(180deg)}}
.sev{{border-radius:999px;padding:5px 9px;text-align:center;font-size:11px;font-weight:800;text-transform:uppercase}}.sev-high{{background:#fee2e2;color:#b91c1c}}.sev-medium{{background:#fff7df;color:#a15c00}}.sev-low{{background:#dcfce7;color:#166534}}.status{{font-size:11px;border:1px solid #dbe2ec;border-radius:999px;padding:5px 8px;color:#536177}}
.fbody{{padding:4px 16px 16px;border-top:1px solid #edf0f4;animation:rise .3s ease both}}.fbody p{{font-size:13px;color:#344054;line-height:1.5}}
.code-label{{font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:.6px;color:var(--muted);margin:10px 0 6px}}.code-label.fix{{color:#15803d}}
pre.code{{margin:0;background:#0d1b2e;color:#dbe7f5;border-radius:8px;padding:12px 14px;font:12.5px/1.6 Consolas,"Courier New",monospace;overflow-x:auto;border-left:4px solid #ef4444}}pre.fix-code{{border-left-color:#21a366;background:#0f2a1d}}
.ln{{display:inline-block;width:34px;color:#5b7290;user-select:none}}
.report-card{{margin-top:16px;display:flex;align-items:center;justify-content:space-between;background:linear-gradient(100deg,#081f40,#123c76);color:#fff;border-radius:12px;padding:18px 20px}}.report-card h2{{margin:0 0 4px}}.report-card p{{margin:0;color:#bfd0e8;font-size:13px}}.report-card .btn-word{{background:#fff;color:var(--blue)}}
footer{{text-align:center;color:#8290a3;font-size:11px;padding:20px}}
@media(max-width:900px){{.kpis{{grid-template-columns:repeat(2,1fr)}}.grid{{grid-template-columns:1fr}}.title-row{{flex-direction:column;align-items:flex-start;gap:14px}}.live{{display:none}}summary{{grid-template-columns:64px 1fr 20px}}summary .status{{display:none}}}}
</style></head>
<body>
<header><div class="brand"><div class="vw">VW</div><div><div style="font-size:12px;opacity:.75">SAP ABAP AI Assistant</div><div class="sap"><span>SAP</span> Code Review</div></div></div><div class="live"><i class="pulse"></i><b>LIVE</b><span id="clock"></span></div></header>
<main>
<div class="title-row"><div><h1>ZREPORT_TEST Review</h1><p>Vendor-customer master data validation &middot; Reviewed 9 December 2026 &middot; Page loaded <span id="loaded"></span></p></div><div class="actions"><button class="btn btn-primary" onclick="location.reload()">&#8635; Refresh</button><a class="btn btn-word" href="{DOCX}" download>&#8595; Download Word Report</a></div></div>
<section class="kpis">
<article class="kpi"><div class="kpi-label">Quality score</div><div class="kpi-value">{SCORE}</div><div class="kpi-note">{LEVEL}</div></article>
<article class="kpi"><div class="kpi-label">Total findings</div><div class="kpi-value">{total}</div><div class="kpi-note">Evidence-based review</div></article>
<article class="kpi"><div class="kpi-label">Confirmed</div><div class="kpi-value">{confirmed}</div><div class="kpi-note">Visible in source</div></article>
<article class="kpi"><div class="kpi-label">Potential risk</div><div class="kpi-value">{total - confirmed}</div><div class="kpi-note">Context required</div></article>
<article class="kpi"><div class="kpi-label">High priority</div><div class="kpi-value">{sev_count["High"]}</div><div class="kpi-note">Fix first</div></article>
</section>
<div class="grid">
<section class="panel"><h2>Findings by severity</h2><div class="chart">
<div class="bar-wrap"><div class="bar high" style="height:{80 * sev_count["High"] // bar_max}%"></div><div class="bar-label">High &middot; {sev_count["High"]}</div></div>
<div class="bar-wrap"><div class="bar medium" style="height:{80 * sev_count["Medium"] // bar_max}%"></div><div class="bar-label">Medium &middot; {sev_count["Medium"]}</div></div>
<div class="bar-wrap"><div class="bar low" style="height:{80 * sev_count["Low"] // bar_max}%"></div><div class="bar-label">Low &middot; {sev_count["Low"]}</div></div>
</div></section>
<section class="panel"><h2>Finding mix</h2><div class="donut-row"><div class="donut"></div><div class="legend"><div><i class="dot high"></i>High {pct["High"]}%</div><div><i class="dot medium"></i>Medium {pct["Medium"]}%</div><div><i class="dot low"></i>Low {pct["Low"]}%</div></div></div></section>
</div>
<section class="panel" style="margin-top:16px"><div class="toolbar"><h2 style="margin:0">Review findings <small style="font-weight:400;color:var(--muted)">&middot; click a finding to see the code</small></h2><div class="filters"><select id="sev" onchange="filterFindings()"><option value="">All severity</option><option>High</option><option>Medium</option><option>Low</option></select><select id="status" onchange="filterFindings()"><option value="">All status</option><option>Confirmed</option><option>Potential risk</option></select><button onclick="toggleAll(true)">Expand all</button><button onclick="toggleAll(false)">Collapse all</button></div></div>
{chr(10).join(finding_html(f) for f in FINDINGS)}
</section>
<section class="report-card"><div><h2>Word Review Report</h2><p>Download the full findings, recommendations and test cases.</p></div><a class="btn btn-word" href="{DOCX}" download>&#8595; Download .DOCX</a></section>
</main>
<footer>VW &middot; SAP ABAP AI Assistant &middot; ZREPORT_TEST</footer>
<script>
function updateClock(){{document.getElementById('clock').textContent=new Date().toLocaleTimeString([],{{hour:'2-digit',minute:'2-digit',second:'2-digit'}})}}
updateClock();setInterval(updateClock,1000);
document.getElementById('loaded').textContent=new Date().toLocaleTimeString([],{{hour:'2-digit',minute:'2-digit'}});
function filterFindings(){{const s=document.getElementById('sev').value,st=document.getElementById('status').value;document.querySelectorAll('.finding').forEach(e=>e.classList.toggle('hide',(!!s&&e.dataset.sev!==s)||(!!st&&e.dataset.status!==st)))}}
function toggleAll(open){{document.querySelectorAll('.finding:not(.hide)').forEach(e=>e.open=open)}}
</script>
</body></html>'''

OUT.write_text(html, encoding='utf-8')
print(OUT)
