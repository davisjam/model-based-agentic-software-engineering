#!/usr/bin/env python3
"""Paired print/web case trace; two evidence lanes require shared authored geometry."""
from pathlib import Path
from html import escape
import argparse
ROOT=Path(__file__).resolve().parents[1]
TITLE='Engineering traceability in practice: realization, evidence, and feedback'
DESC='Recorded requirements connect content preservation to models, realization, and verification artifacts. Reconstructed staging history directs further investigation of comparison machinery. A separate production report of omitted prose leads back to the image-description prompt, the requirements a revision must preserve, and a behavioral check of prose and mathematics. Both prompts passed with the current foundation model.'
svg=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 500 566" role="img" aria-labelledby="title desc"><title id="title">{TITLE}</title><desc id="desc">{DESC}</desc>','<!-- semantic-families: neutral; paired native geometry preserves evidence lanes and feedback routing. -->','<defs><marker id="arrow" viewBox="0 0 6 6" markerWidth="6" markerHeight="6" refX="6" refY="3" orient="auto"><path d="M0,0 L6,3 L0,6 Z" fill="black"/></marker></defs>']
tex=[r'\begin{tikzpicture}[x=1bp,y=-1bp,scale=.88,transform shape,>={Latex[length=3bp,width=3bp]}]',r'\path[use as bounding box] (0,0) rectangle (500,566);']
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
label(124,11,'Relationships: declared links',True,size=13)
label(378,11,'Evidence: staging history',True,size=13)
box(30,29,198,62,'Requirements',['Preserve author content;', 'declare transformations'])
box(30,111,198,70,'Models and realization',['Content manifests,', 'transformation records,', 'and comparison machinery'])
box(30,201,198,70,'Verification artifacts',['Preservation regression tests;', 'checks on transformation', 'recording'])
box(279,29,198,62,'Staging observation',['Legitimate equation', 'conversions rejected'])
box(279,111,198,70,'Local test evidence',['Three integration tests pass;', 'includes an uncovered', 'deletion as a negative control'])
box(279,201,198,70,'Further investigation',['Diagnostics distinguish', 'missing records from', 'failed preservation checks'])
line([(129,91),(129,111)])
line([(30,60),(12,60),(12,236),(30,236)])
# The right-hand lane is reconstructed case history, not a runtime registry join.
line([(228,141),(254,141),(254,60),(279,60)],True)
line([(378,91),(378,111)],True)
line([(378,181),(378,201)],True)
line([(477,236),(493,236),(493,287),(260,287),(260,169),(228,169)],True)
label(182,101,'realized by',italic=True,size=11.5)
label(129,287,'Recorded requirement links',italic=True,size=11.5)
label(378,307,'Staging acceptance still unresolved',italic=True,size=11.5)
line([(30,327),(60,327)],False,False);label(135,327,'Declared relationship',size=11.5)
line([(265,327),(295,327)],True,False);label(389,327,'Reconstructed case history',size=11.5)
label(250,346,'Production content-fidelity check: advisory (December 23, 2026).',size=11.5)
# Distinct production incident; no fabricated connection to the staging chronology.
line([(20,362),(480,362)],False,False)
label(250,377,'Operational feedback: image descriptions',True,size=13)
box(12,398,220,70,'Observation',['Description retains equations', 'but omits surrounding prose'])
box(268,398,220,70,'Decision under investigation',['Prompt selects one category;', 'revise it to compose', 'applicable instructions'])
box(12,488,220,70,'Requirements to preserve',['Convey the prose and retain', 'the mathematical description'])
box(268,488,220,70,'Evidence to obtain',['Mixed-content behavioral check;', 'both prompts pass with the', 'current foundation model'])
line([(232,433),(268,433)],True)
line([(378,468),(378,488)],True)
line([(378,468),(378,473),(122,473),(122,488)],True)
svg.append('</svg>');tex.append(r'\end{tikzpicture}')
if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--check',action='store_true');args=parser.parse_args()
 for path,content in [(ROOT/'book/assets/content-preservation-trace.svg','\n'.join(svg)+'\n'),(ROOT/'book/tikz/figures/content-preservation-trace.tex','\n'.join(tex)+'\n')]:
  if args.check:
   if not path.exists() or path.read_text()!=content:raise SystemExit('Stale: '+str(path))
  else:path.write_text(content)
