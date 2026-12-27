"""Generate a compact, linear-scale chart from InstaBox observations."""

import json
from pathlib import Path
from statistics import median

rows = [
    json.loads(line) for line in Path("instabox/raw.jsonl").read_text().splitlines()
]
parts = [
    """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 438" role="img" aria-labelledby="title desc">
<title id="title">Blood Browser memory before and during screenshot capture</title>
<desc id="desc">One loaded tab on InstaBox. Bars show median sampled PSS before capture and the increase to the median peak in MiB.</desc>
<rect width="900" height="438" rx="18" fill="#10162b"/>
<g font-family="system-ui,sans-serif" fill="#fafaff">
<text x="40" y="48" font-size="17" fill="#a9bada" letter-spacing="2">INSTABOX   /   BLOOD BROWSER   /   ONE TAB</text>
<text x="40" y="93" font-size="32" font-weight="700">Memory during a screenshot</text>
<rect x="40" y="121" width="18" height="18" fill="#39cfba"/><text x="68" y="136" font-size="18">Before capture</text>
<rect x="270" y="121" width="18" height="18" fill="#ffb14f"/><text x="298" y="136" font-size="18">Increase to sampled peak</text>"""
]
for i, h in enumerate([720, 1080, 2160]):
    group = [
        r for r in rows if r["engine"] == "Blood" and r["tabs"] == 1 and r["h"] == h
    ]
    assert len(group) == 3
    before = median(r["before"] for r in group)
    peak = median(r["peak"] for r in group)
    y = 171 + i * 67
    parts.append(f'''<text x="40" y="{y + 28}" font-size="21">{h}p</text>
<rect x="135" y="{y}" width="{before * 8:.2f}" height="41" fill="#39cfba"/>
<rect x="{135 + before * 8:.2f}" y="{y}" width="{(peak - before) * 8:.2f}" height="41" fill="#ffb14f"/>
<text x="150" y="{y + 28}" fill="#10162b" font-size="19" font-weight="600">{before:.1f}</text>
<text x="{151 + peak * 8:.2f}" y="{y + 28}" font-size="21" font-weight="700">{peak:.1f} MiB</text>''')
parts.append("""<text x="40" y="402" font-size="17" fill="#b7c7df">Median browser PSS across three trials per size. Includes more than pixel storage.</text>
</g></svg>""")
Path("memory.svg").write_text("\n".join(parts) + "\n")
