#!/usr/bin/env python3
"""Paired print/web case trace; two evidence lanes require shared authored geometry."""
from pathlib import Path
from html import escape
import argparse
ROOT=Path(__file__).resolve().parents[1]
TITLE='Content preservation: declared relationships and observed engineering history'
DESC='Declared requirements link to content manifests, transformation records, comparison implementations, tests, and recording checks. A separate reconstructed history shows a staging rejection of legitimate equation conversions, passing local integration tests, and diagnostics added for a still-unresolved staging failure. Dashed feedback returns to the checking implementation. Production content-fidelity checks were advisory at the December 23 checkpoint. A separate production image-description incident led to a prompt revision and behavioral check; local tests passed but did not reproduce the original failure or establish a deployed correction.'
svg=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 500 560" role="img" aria-labelledby="title desc"><title id="title">{TITLE}</title><desc id="desc">{DESC}</desc>','<!-- semantic-families: neutral; paired native geometry preserves evidence lanes and feedback routing. -->','<defs><marker id="arrow" viewBox="0 0 6 6" markerWidth="6" markerHeight="6" refX="6" refY="3" orient="auto"><path d="M0,0 L6,3 L0,6 Z" fill="black"/></marker></defs>']
tex=[r'\begin{tikzpicture}[x=1bp,y=-1bp,scale=.88,transform shape,>={Latex[length=3bp,width=3bp]}]',r'\path[use as bounding box] (0,0) rectangle (500,560);']
labels=[]
def label(x,y,s,bold=False,italic=False,size=12):
 labels.append({'text':s,'bold':bold,'italic':italic})
 svg.append(f'<text x="{x}" y="{y+size*.33}" text-anchor="middle" font-family="Source Sans 3, sans-serif" font-size="{size}" font-weight="{700 if bold else 400}" font-style="{"italic" if italic else "normal"}">{escape(s)}</text>')
 tex.append(r'\node[inner sep=0pt,font=\magefigurefont\fontsize{'+str(size)+'}{14}\\selectfont'+(r'\bfseries' if bold else '')+(r'\itshape' if italic else '')+f'] at ({x},{y}) '+'{'+s+'};')
def box(x,y,w,h,title,lines):
 svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="white" stroke="black" stroke-width=".7"/>')
 tex.append(r'\draw[rounded corners=4bp,fill=white,line width=.7bp] '+f'({x},{y}) rectangle ({x+w},{y+h});')
 label(x+w/2,y+15,title,True, size=13)
 for i,line in enumerate(lines):label(x+w/2,y+34+i*14,line)
def line(points,dashed=False,arrow=True):
 coords=' '.join(('M' if i==0 else 'L')+f'{x},{y}' for i,(x,y) in enumerate(points))
 svg.append(f'<path d="{coords}" fill="none" stroke="black" stroke-width=".7"'+(' stroke-dasharray="4 3"' if dashed else '')+(' marker-end="url(#arrow)"' if arrow else '')+'/>')
 tex.append(r'\draw['+('->,' if arrow else '')+('dashed,' if dashed else '')+'line width=.7bp] '+' -- '.join(f'({x},{y})' for x,y in points)+';')
label(124,11,'Declared relationships',True,size=13)
label(378,11,'Engineering history',True,size=13)
box(30,29,198,62,'Requirements',['Preserve author content;', 'declare transformations'])
box(30,121,198,76,'Models and realization',['Content manifests,', 'transformation records,', 'and comparison machinery'])
box(30,227,198,76,'Verification artifacts',['Preservation regression tests;', 'checks on transformation', 'recording'])
box(279,29,198,62,'Staging observation',['Legitimate equation', 'conversions rejected'])
box(279,121,198,76,'Local test evidence',['Three integration tests pass;', 'includes an uncovered', 'deletion as a negative control'])
box(279,227,198,76,'Further investigation',['Diagnostics distinguish', 'missing records from', 'failed preservation checks'])
line([(129,91),(129,121)])
line([(30,60),(12,60),(12,265),(30,265)])
# The right-hand lane is reconstructed case history, not a runtime registry join.
line([(228,151),(254,151),(254,60),(279,60)],True)
line([(378,91),(378,121)],True)
line([(378,197),(378,227)],True)
line([(477,265),(493,265),(493,325),(260,325),(260,181),(228,181)],True)
label(182,106,'realized by',italic=True,size=11.5)
label(129,320,'Recorded requirement links',italic=True,size=11.5)
label(378,342,'Staging acceptance still unresolved',italic=True,size=11.5)
line([(30,359),(60,359)],False,False);label(135,359,'Declared relationship',size=11.5)
line([(265,359),(295,359)],True,False);label(389,359,'Reconstructed case history',size=11.5)
label(250,378,'Production content-fidelity check: advisory (December 23, 2026).',size=11.5)
# Distinct production incident; no fabricated connection to the staging chronology.
line([(20,394),(480,394)],False,False)
label(250,409,'Separate production-feedback case',True,size=13)
box(12,436,144,76,'Production report',['Image description', 'omits prose beside', 'equations'])
box(178,436,144,76,'Engineering decision',['Compose applicable', 'prompt rules; add a', 'behavioral check'])
box(344,436,144,76,'Evaluation',['Check passes; old prompt', 'also passes with the', 'current foundation model'])
line([(156,474),(178,474)],True)
line([(322,474),(344,474)],True)
label(118,427,'motivates investigation',italic=True,size=11.5)
label(382,427,'evaluated through',italic=True,size=11.5)
label(250,532,'Original production failure not reproduced in these tests.',size=11.5)
label(250,549,'Deployed correction not established by the recorded results.',size=11.5)
svg.append('</svg>');tex.append(r'\end{tikzpicture}')
if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--check',action='store_true');args=parser.parse_args()
 for path,content in [(ROOT/'book/assets/content-preservation-trace.svg','\n'.join(svg)+'\n'),(ROOT/'book/tikz/figures/content-preservation-trace.tex','\n'.join(tex)+'\n')]:
  if args.check:
   if not path.exists() or path.read_text()!=content:raise SystemExit('Stale: '+str(path))
  else:path.write_text(content)
