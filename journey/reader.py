"""Build the two-tab reader. Use --public to reuse the published Phase 1 arrays."""
import argparse, json, re
from pathlib import Path
import markdown
from audit import audit

cli=argparse.ArgumentParser(description=__doc__)
cli.add_argument('--public',action='store_true')
public=cli.parse_args().public
dest=Path('DEVELOPMENT-JOURNEY.html')
if public:
    old=dest.read_text(encoding='utf8')
    match=re.search(r'const ranked=(\[.*?\]),shown=(\[\[.*?\]\]);',old)
    ranked,display=map(json.loads,match.groups())
else:
    rows,shown=audit()
    ranked=[[int(r['start_frame']),r['range_index'],r['motion_index'],r['coverage']] for r in rows]
    display=(100*shown).round().astype(int).tolist()
assert len(ranked)==8431 and len(display)==900
body=markdown.markdown(Path('DEVELOPMENT-JOURNEY.md').read_text(encoding='utf-8'),
    extensions=['tables','fenced_code','toc','sane_lists'])
player="""<section class="lab" id="player">
  <h3>Study one frame</h3>
  <video id="movie" src="output/tracked.mp4" controls preload="auto" playsinline aria-label="Thirty seconds of tracked facial movement"></video>
  <div class="line"><label for="scrub">Clip frame, starting at zero</label><output id="frame"></output></div>
  <input type="range" id="scrub" min="0" max="899" value="318">
  <div class="buttons"><button id="play">Play</button><button id="mute">Mute</button><button id="full">Full screen</button><button data-d="-1">Previous frame</button><button data-d="1">Next frame</button><button data-i="318">Smile</button><button data-i="375">Brows</button><button data-i="405">Squint</button><button data-i="856">Jaw</button></div>
  <div id="signals"></div>
  <small>Scrub or use the arrow keys on the slider. Readouts show clip-relative levels. During playback the browser may skip intermediate frames.</small>
</section>"""
weight="""<section class="lab" id="lab">
  <h3>Change the definition of “most”</h3>
  <p>Each adjustment reranks all 8,431 eligible windows using the saved indices. The video above remains the original 55% selection.</p>
  <div class="line"><label for="weight">Range weight</label><output id="mix"></output></div>
  <input id="weight" type="range" min="0" max="100" value="55">
  <div class="buttons"><button data-a="0">Motion only</button><button data-a="55">Original</button><button data-a="70">70% range</button><button data-a="100">Range only</button></div>
  <p id="winner" aria-live="polite"></p>
  <div id="race"></div>
  <small>Top three nonoverlapping intervals. The amber portion is the weighted range contribution. Mint is motion. Scores use the six-decimal CSV values.</small>
</section>"""
body=body.replace('<!-- PLAYER -->',player).replace('<!-- WEIGHTS -->',weight)
assert 'id="movie"' in body and 'id="weight"' in body
body=body.replace('<table>','<div class="scroll"><table>').replace('</table>','</table></div>')
template=Path('journey/template.html').read_text(encoding='utf-8')
def compact(obj):
    return json.dumps(obj,separators=(',',':'),allow_nan=False).replace('<',r'\u003c')
notes=markdown.markdown(Path('MULTIMODAL.md').read_text(encoding='utf8'),
    extensions=['tables','fenced_code','toc','sane_lists'])
# The page already has a panel title. Keep chapter jumps inside the offline reader.
notes=notes.split('</h1>',1)[-1]
notes=notes.replace('<table>','<div class="scroll"><table>').replace('</table>','</table></div>')
data=json.loads(Path('multimodal/analysis.json').read_text(encoding='utf8'))
multi=Path('journey/multi.html').read_text(encoding='utf8')
multi=multi.replace('@@NOTES@@',notes).replace('@@PHASE2@@',compact(data))
page=template.replace('@@ARTICLE@@',body).replace('@@MULTI@@',multi)
page=page.replace('@@RANKED@@',compact(ranked)).replace('@@SHOWN@@',compact(display))
chapter8=re.search(r'<h2 id="([^"]+)">8\.',body)[1]
page=page.replace('href="DEVELOPMENT-JOURNEY.md#8-where-things-stand--running-it-yourself"',f'href="#{chapter8}"')
page=page.replace('href="MULTIMODAL.md#','href="#').replace('href="MULTIMODAL.md"','href="#multi-method"')
page=page.replace('href="https://az9713.github.io/gpt-6.3-astra-multimodal-emotion-analysis/DEVELOPMENT-JOURNEY.html#','href="#')
page=page.replace('href="DEVELOPMENT-JOURNEY.html#','href="#')
dest.write_text(page,encoding='utf-8')
if public:
    raise SystemExit(0)

# A static chart for GitHub. No source photo, tracking geometry or external fonts.
svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 400" width="1120" height="400" role="img" aria-labelledby="title desc">',
     '<title id="title">Thirty seconds of facial movement</title>',
     '<desc id="desc">Five separately normalized signals. The playhead marks the smile at 10.6 seconds.</desc>',
     '<rect width="1120" height="400" rx="12" fill="#0B1119"/>',
     '<g fill="#DFE8EE" font-family="Segoe UI,Arial,sans-serif">',
     '<text x="32" y="46" font-size="23" font-weight="bold">Facial movement</text>',
     '<text x="1087" y="45" fill="#6FE4C8" font-size="16" text-anchor="end">10.600 s   /   source frame 960</text>']
for j in range(7):
    x=187+150*j
    svg.append(f'<path stroke="#293746" d="M{x} 71v275"/><text x="{x}" y="374" text-anchor="middle" font-size="16" fill="#9EAFC0">{5*j}s</text>')
svg.append('<path stroke="#fff" stroke-opacity=".75" d="M505 71v275"/>')
for k,(name,col) in enumerate(zip(['Corner lift','Brow lift','Jaw opening','Lid closure','Lip rounding'],
                                  ['FFBD62','63E1BF','FF8984','88B7FF','C6A0FF'])):
    y=116+55*k
    path=' '.join(f'{187+i},{y-36*v:.1f}' for i,v in enumerate(shown[:,k]))
    svg.append(f'<text x="32" y="{y-9}" fill="#{col}" font-size="18">{name}</text>')
    svg.append(f'<polyline points="{path}" fill="none" stroke="#{col}" stroke-width="1.6" stroke-linejoin="round"/>')
    svg.append(f'<circle cx="505" cy="{y-36*shown[318,k]:.1f}" r="5" fill="#{col}" stroke="#0B1119" stroke-width="2"/>')
Path('journey/traces.svg').write_text('\n'.join(svg+['</g></svg>']),encoding='utf-8')
