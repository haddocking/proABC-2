"""HTML report of a proABC-2 prediction.

The report has, for the heavy and the light chain, a plot of the three
predicted probabilities along the sequence, the residues predicted to be in
the paratope as a HADDOCK active-residue list, and the full table. When a
structure was given, it also shows a Mol* 3D viewer of the predicted residues,
loading its state from state.mvsj next to the report (so that part, like the
viewer script, needs the directory to be served, not opened from disk).
Without a structure the report embeds everything and opens on its own.
"""

import os
import re
from html import escape
from string import Template

# Mol* mvs-stories bundle used for the 3D viewer (loaded from a CDN).
MOLSTAR_VERSION = "5.13.1"

# 3D-viewer colours per chain: (whole-chain ribbon, active residues).
VIEWER_HEAVY = ("#9ecae1", "#2171b5")  # light blue ribbon, darker blue residues
VIEWER_LIGHT = ("#fcae91", "#cb181d")  # light red ribbon, darker red residues

# Colours of the three predicted interaction types.
COLORS = {"pt": "#4393c3", "hb": "#5aae61", "hy": "#e08214"}
LABELS = {
    "pt": "pt (any contact)",
    "hb": "hb (hydrogen bond)",
    "hy": "hy (hydrophobic)",
}

TEMPLATE = Template("""\
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>proABC-2 Report</title>
${head_extra}<style>
  body { margin: 0; font-family: sans-serif; color: #222; }
  header, section { padding: 0 1rem; }
  h2 { margin: 1rem 0 0.25rem; }
  h3 { margin: 1.5rem 0 0.5rem; }
  svg { max-width: 100%; height: auto; border: 1px solid #ddd; }
  .legend span { margin-right: 1rem; font-size: 0.9rem; white-space: nowrap; }
  .swatch { display: inline-block; width: 0.8rem; height: 0.8rem;
            vertical-align: middle; margin-right: 0.3rem; border-radius: 2px; }
  table { border-collapse: collapse; margin: 0.5rem 0 1rem; font-size: 0.9rem; }
  th, td { border: 1px solid #a0a0a0; padding: 3px 8px; text-align: right; }
  td.seq { text-align: center; font-family: monospace; }
  tr.active { background: #d8f0d2; }
  tr.active td { font-weight: bold; }
  pre { white-space: pre-wrap; background: #f6f5f3; padding: 0.5rem;
        border: 1px solid #ddd; }
  svg .hit:hover { fill: rgba(0, 0, 0, 0.05); }
  #viewer { position: relative; width: 100%; height: 480px;
            overflow: hidden; border: 1px solid #ddd; }
  #viewer mvs-stories-viewer { position: absolute; inset: 0; display: block; }
  #file-hint { background: #fff3cd; padding: 0.5rem; }
  .cols { display: flex; gap: 1.5rem; flex-wrap: wrap; }
  .cols > div { flex: 1 1 320px; min-width: 0; }
  #tip { position: fixed; z-index: 10; pointer-events: none; display: none;
         background: #333; color: #fff; padding: 4px 7px; border-radius: 4px;
         font-size: 12px; white-space: pre; line-height: 1.3; }
  table.sortable th { cursor: pointer; }
  table.sortable th::after { content: " \\2195"; color: #bbb; }
  table.sortable th[data-dir=asc]::after { content: " \\25B2"; color: #333; }
  table.sortable th[data-dir=desc]::after { content: " \\25BC"; color: #333; }
</style>
</head>
<body>
<header>
<h2>proABC-2 Report</h2>
<p>Predicted probability that each antibody residue contacts the antigen
(<b>pt</b>), through a hydrogen bond (<b>hb</b>) or a hydrophobic interaction
(<b>hy</b>). Residues with <b>pt&nbsp;&ge;&nbsp;${threshold}</b> are highlighted
and listed as HADDOCK active residues.</p>
</header>
${viewer}${chains}<section>
<p style="color:#666;font-size:0.85rem">proABC-2 predicts antibody paratope
residues; it does not predict the antigen epitope. Relate the predictions to
what you already know about the complex before using them for docking.</p>
</section>
<div id="tip"></div>
<script>
// Show a tooltip (residue number, amino acid, probabilities) while hovering
// over a residue's band in a plot.
(function () {
  var tip = document.getElementById('tip');
  document.querySelectorAll('svg .hit').forEach(function (el) {
    el.addEventListener('mousemove', function (e) {
      tip.textContent = el.getAttribute('data-tip');
      tip.style.display = 'block';
      tip.style.left = (e.clientX + 12) + 'px';
      tip.style.top = (e.clientY + 12) + 'px';
    });
    el.addEventListener('mouseleave', function () {
      tip.style.display = 'none';
    });
  });
})();
// Load the 3D viewer state, when the report has a viewer and is served.
(function () {
  if (!document.querySelector('mvs-stories-viewer')) return;
  if (location.protocol === 'file:') {
    document.getElementById('file-hint').hidden = false;
  } else {
    mvsStories.loadFromURL('state.mvsj', { format: 'mvsj' });
  }
})();
// Sort a table by a column on a click on its header, again to reverse.
document.querySelectorAll('table.sortable th').forEach(function (th) {
  th.title = 'Click to sort';
  th.addEventListener('click', function () {
    var table = th.closest('table');
    var body = table.tBodies[0];
    var idx = Array.prototype.indexOf.call(th.parentNode.children, th);
    var asc = th.dataset.dir !== 'asc';
    Array.prototype.forEach.call(table.tHead.rows[0].cells, function (c) {
      delete c.dataset.dir;
    });
    th.dataset.dir = asc ? 'asc' : 'desc';
    var rows = Array.prototype.slice.call(body.rows);
    rows.sort(function (a, b) {
      var x = a.cells[idx].textContent, y = b.cells[idx].textContent;
      var nx = parseFloat(x), ny = parseFloat(y);
      if (!isNaN(nx) && !isNaN(ny)) { x = nx; y = ny; }
      return (x < y ? -1 : x > y ? 1 : 0) * (asc ? 1 : -1);
    });
    rows.forEach(function (r) { body.appendChild(r); });
  });
});
</script>
</body>
</html>
""")


def _plot(df, threshold):
    """An inline-SVG plot of pt/hb/hy along the sequence of one chain."""
    n = len(df)
    left, right, top, bottom = 40, 10, 10, 40
    step = max(6, min(16, 1000 // max(n, 1)))
    width = left + right + step * max(n - 1, 1)
    height = 220
    plot_h = height - top - bottom

    def x(i):
        return left + step * i

    def y(v):
        return top + plot_h * (1 - v)

    parts = [
        f'<svg viewBox="0 0 {width} {height}" '
        f'xmlns="http://www.w3.org/2000/svg" role="img">'
    ]
    # y grid every 0.1, with a label every 0.2
    for k in range(11):
        v = k / 10
        yy = y(v)
        parts.append(
            f'<line x1="{left}" y1="{yy:.1f}" x2="{width - right}" y2="{yy:.1f}" '
            f'stroke="#eee"/>'
        )
        if k % 2 == 0:
            parts.append(
                f'<text x="{left - 5}" y="{yy + 3:.1f}" text-anchor="end" '
                f'font-size="10" fill="#666">{v:g}</text>'
            )
    # threshold line
    yt = y(threshold)
    parts.append(
        f'<line x1="{left}" y1="{yt:.1f}" x2="{width - right}" y2="{yt:.1f}" '
        f'stroke="#999" stroke-dasharray="4 3"/>'
    )
    # x axis: a tick on every residue, with a Chothia label every ~5
    baseline = height - bottom
    chothia = list(df["Chothia"])
    label_every = max(1, round(n / 24))
    for i in range(n):
        xx = x(i)
        major = i % label_every == 0
        parts.append(
            f'<line x1="{xx:.1f}" y1="{baseline}" x2="{xx:.1f}" '
            f'y2="{baseline + (5 if major else 3)}" '
            f'stroke="{"#888" if major else "#ccc"}"/>'
        )
        if major:
            parts.append(
                f'<text x="{xx:.1f}" y="{baseline + 15}" text-anchor="middle" '
                f'font-size="9" fill="#666">{escape(str(chothia[i]))}</text>'
            )
    parts.append(
        f'<text x="{left}" y="{height - 4}" font-size="10" fill="#666">'
        f'Chothia position</text>'
    )
    # one polyline per interaction type, with a marker at each point
    for col in ("pt", "hb", "hy"):
        values = list(df[col])
        points = " ".join(f"{x(i):.1f},{y(v):.2f}" for i, v in enumerate(values))
        parts.append(
            f'<polyline fill="none" stroke="{COLORS[col]}" stroke-width="1.5" '
            f'points="{points}"/>'
        )
        for i, v in enumerate(values):
            parts.append(
                f'<circle cx="{x(i):.1f}" cy="{y(v):.2f}" r="1.8" '
                f'fill="{COLORS[col]}"/>'
            )
    # A full-height band per residue carries the hover tooltip (residue
    # number, amino acid and the three probabilities), so it is easy to hit.
    seqs = list(df["Sequence"])
    pdb = list(df["PDB_resid"]) if "PDB_resid" in df.columns else None
    for i in range(n):
        r = df.iloc[i]
        resid = str(chothia[i])
        if pdb and pdb[i] != "":
            resid += f" (PDB {pdb[i]})"
        # Two lines, joined by a newline, shown by the tooltip script below.
        tip = (
            f"{escape(resid)} {escape(str(seqs[i]))}&#10;"
            f"pt {r['pt']:.2f}  hb {r['hb']:.2f}  hy {r['hy']:.2f}"
        )
        parts.append(
            f'<rect class="hit" x="{x(i) - step / 2:.1f}" y="{top}" '
            f'width="{step}" height="{plot_h}" fill="transparent" '
            f'data-tip="{tip}"/>'
        )
    parts.append("</svg>")
    return "".join(parts)


def _legend():
    spans = "".join(
        f'<span><span class="swatch" style="background:{COLORS[c]}"></span>'
        f"{escape(LABELS[c])}</span>"
        for c in ("pt", "hb", "hy")
    )
    return f'<p class="legend">{spans}</p>'


def _active_list(df, threshold):
    """The residues with pt >= threshold, as a HADDOCK active list. The PDB
    numbering is used when the structure gave it, else the Chothia number."""
    pdb = "PDB_resid" in df.columns
    active = []
    for _, r in df.iterrows():
        if r["pt"] < threshold:
            continue
        resid = str(r["PDB_resid"]) if pdb and r["PDB_resid"] != "" else None
        active.append(resid if resid is not None else str(r["Chothia"]))
    if not active:
        return "<p>No residue reaches the threshold.</p>"
    note = (
        "These residues are numbered as in the uploaded structure (PDB) file."
        if pdb
        else "These residues use the Chothia numbering scheme."
    )
    return f"<pre>{escape(', '.join(active))}</pre><p><i>{note}</i></p>"


def _table(df, threshold):
    pdb = "PDB_resid" in df.columns
    pdb_head = "<th>PDB</th>" if pdb else ""
    head = (
        f"<thead><tr><th>Chothia</th>{pdb_head}<th>Sequence</th>"
        "<th>pt</th><th>hb</th><th>hy</th></tr></thead>"
    )
    rows = []
    for _, r in df.iterrows():
        cls = ' class="active"' if r["pt"] >= threshold else ""
        pdb_cell = f"<td>{escape(str(r['PDB_resid']))}</td>" if pdb else ""
        rows.append(
            f"<tr{cls}><td>{escape(str(r['Chothia']))}</td>{pdb_cell}"
            f"<td class='seq'>{escape(str(r['Sequence']))}</td>"
            f"<td>{r['pt']:.2f}</td><td>{r['hb']:.2f}</td><td>{r['hy']:.2f}</td></tr>"
        )
    return (
        f'<table class="sortable">{head}<tbody>{"".join(rows)}</tbody></table>'
    )


def _two_columns(heavy_html, light_html):
    """Lay the heavy and light blocks out side by side."""
    return (
        f'<div class="cols">'
        f"<div><h4>Heavy chain</h4>{heavy_html}</div>"
        f"<div><h4>Light chain</h4>{light_html}</div>"
        f"</div>"
    )


def _active_residues(df, threshold):
    """The (auth_seq_id, insertion code) of the active residues that have a
    PDB number, for the 3D viewer selection."""
    residues = []
    for _, r in df.iterrows():
        if r["pt"] < threshold or r["PDB_resid"] == "":
            continue
        m = re.match(r"(-?\d+)([A-Za-z]?)$", str(r["PDB_resid"]))
        if m:
            residues.append((int(m.group(1)), m.group(2)))
    return residues


def _write_mvsj(jobid, structure, chains, heavy_df, light_df, threshold):
    """Write state.mvsj: the structure as grey cartoon with the active
    residues of each chain highlighted."""
    import warnings

    with warnings.catch_warnings():
        # molviewspec passes a deprecated keyword to pydantic's Field.
        warnings.filterwarnings("ignore", "Using extra keyword arguments on `Field`")
        from molviewspec import (
            MVSJ,
            ComponentExpression,
            GlobalMetadata,
            States,
            create_builder,
        )

    fmt = "mmcif" if structure.lower().endswith((".cif", ".mmcif")) else "pdb"
    builder = create_builder()
    model = builder.download(url=structure).parse(format=fmt).model_structure()
    # One cartoon of the whole polymer, then recolour sub-selections on it (as
    # separate overlapping cartoons would z-fight and stay grey). Anything else
    # in the file, e.g. an antigen, keeps the grey base colour.
    cartoon = model.component(selector="polymer").representation(type="cartoon")
    cartoon.color(color="#cfccc7")
    for chain, df, base, active_color in (
        (chains["H"], heavy_df, VIEWER_HEAVY[0], VIEWER_HEAVY[1]),
        (chains["L"], light_df, VIEWER_LIGHT[0], VIEWER_LIGHT[1]),
    ):
        # The whole chain in its light base colour ...
        cartoon.color(color=base, selector=ComponentExpression(auth_asym_id=chain))
        # ... its active residues in the darker shade, also drawn as sticks.
        selector = [
            ComponentExpression(
                auth_asym_id=chain,
                auth_seq_id=seqid,
                **({"pdbx_PDB_ins_code": ic} if ic else {}),
            )
            for seqid, ic in _active_residues(df, threshold)
        ]
        if not selector:
            continue
        cartoon.color(color=active_color, selector=selector)
        sticks = model.component(selector=selector)
        sticks.representation(type="ball_and_stick").color(color=active_color)
    snapshot = builder.get_snapshot(
        key="paratope",
        title="Predicted paratope",
        description=(
            f"Active residues (pt ≥ {threshold:g}) of the heavy chain in blue "
            "and the light chain in red, as sticks."
        ),
    )
    state = MVSJ(
        data=States(
            snapshots=[snapshot],
            metadata=GlobalMetadata(description="proABC-2 prediction"),
        )
    )
    with open(os.path.join(jobid, "state.mvsj"), "w") as f:
        f.write(state.dumps())


def write_report(jobid, heavy_df, light_df, threshold, structure=None, chains=None):
    """Write report.html for the heavy and light predictions in `jobid`."""
    # The two plots are stacked (one sequence position scale), while the active
    # lists and the tables are laid out in two columns.
    plots = (
        f"<section><h3>Predicted probabilities</h3>{_legend()}"
        f"<h4>Heavy chain</h4>{_plot(heavy_df, threshold)}"
        f"<h4>Light chain</h4>{_plot(light_df, threshold)}</section>"
    )
    active = (
        f"<section><h3>HADDOCK active residues (pt &ge; {threshold})</h3>"
        f"{_two_columns(_active_list(heavy_df, threshold), _active_list(light_df, threshold))}"
        f"</section>"
    )
    tables = (
        f"<section><h3>Prediction tables</h3>"
        f"{_two_columns(_table(heavy_df, threshold), _table(light_df, threshold))}"
        f"</section>"
    )
    body = plots + active + tables

    head_extra, viewer = "", ""
    if structure is not None and chains is not None:
        _write_mvsj(jobid, structure, chains, heavy_df, light_df, threshold)
        head_extra = (
            f'<script src="https://cdn.jsdelivr.net/npm/molstar@{MOLSTAR_VERSION}'
            f'/build/mvs-stories/mvs-stories.js"></script>\n'
            f'<link rel="stylesheet" type="text/css" '
            f'href="https://cdn.jsdelivr.net/npm/molstar@{MOLSTAR_VERSION}'
            f'/build/mvs-stories/mvs-stories.css">\n'
        )
        viewer = (
            "<section><h3>3D viewer</h3>"
            "<p>The predicted active residues (pt &ge; "
            f"{threshold:g}) shown as sticks: "
            f'<span class="swatch" style="background:{VIEWER_HEAVY[1]}"></span>'
            "heavy chain and "
            f'<span class="swatch" style="background:{VIEWER_LIGHT[1]}"></span>'
            "light chain, on the heavy "
            f'(<span class="swatch" style="background:{VIEWER_HEAVY[0]}"></span>) '
            "and light "
            f'(<span class="swatch" style="background:{VIEWER_LIGHT[0]}"></span>) '
            "cartoon.</p>"
            '<p id="file-hint" hidden>The browser does not let a page opened '
            "from disk load the viewer data. Serve this directory with "
            "<code>python -m http.server</code> and open the report through "
            "<code>http://localhost:8000/report.html</code>.</p>"
            '<div id="viewer"><mvs-stories-viewer></mvs-stories-viewer></div>'
            "</section>"
        )

    html = TEMPLATE.substitute(
        threshold=f"{threshold:g}", chains=body, head_extra=head_extra, viewer=viewer
    )
    with open(os.path.join(jobid, "report.html"), "w") as f:
        f.write(html)
