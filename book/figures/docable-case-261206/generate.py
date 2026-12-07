#!/usr/bin/env python3
"""Regenerate the Chapter 6 longitudinal charts from frozen aggregate data.
Run from any directory. Uses Matplotlib; native figures require mage-figures.sty.
The provenance receipt names the primary study sources and extraction checks.
"""
from pathlib import Path
import csv,json,os,re,html,tempfile
R=Path(__file__).resolve().parents[3]
B=R
D=R/'book/data/docable-case-261206';A=R/'book/assets';T=R/'book/tikz/figures';L=R/'book/latex/assets'
O=Path(os.environ.get('MAGE_FIGURE_PROOF_DIR',str(Path(tempfile.gettempdir())/'mage-docable-case-261109')))
for x in [A,T,L,O/'proofs']:x.mkdir(parents=True,exist_ok=True)
os.environ.setdefault('MPLCONFIGDIR',str(Path(tempfile.gettempdir())/'mage-matplotlib'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.ticker import FuncFormatter
for font in (R/'book/fonts/SourceSans3').glob('*.ttf'):font_manager.fontManager.addfont(str(font))
plt.rcParams.update({'font.family':'Source Sans 3','font.size':11,'svg.fonttype':'none','svg.hashsalt':'docable-case-261109','pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'axes.axisbelow':True})
# Generator continues below; immutable data are the only plotted numbers.
def read(n):return list(csv.DictReader((D/n).open()))
def setup(ax):
 ax.set_xlim(.4,39.6);ax.set_xticks([1,11,21,31,39],['Week 1','11','21','31','39*']);ax.tick_params(length=0,pad=3)
 ax.yaxis.set_major_formatter(FuncFormatter(lambda v,p:f'{v/1e6:g}M' if abs(v)>=1e6 else f'{v/1000:g}K' if abs(v)>=1000 else f'{v:g}'))
 ax.grid(axis='y',linestyle=':',linewidth=.5,color='.7');ax.set_ylim(bottom=0)
def save(fig,name,desc):
 fig.savefig(A/f'{name}.svg',metadata={'Title':desc,'Description':desc,'Date':None})
 fig.savefig(L/f'{name}.pdf',metadata={'Title':desc,'CreationDate':None,'ModDate':None})
 fig.savefig(O/'proofs'/f'{name}.png',dpi=150);plt.close(fig)
 path=A/f'{name}.svg';s=path.read_text()
 # Explicit attributes preserve semantics for SVG auditors that do not resolveCSS.
 def attrs(m):
  tag=m[0]
  for key in ['font-size','font-family','font-weight','text-anchor']:
   hit=re.search(r'(?:^|;|\")\s*'+key+r':\s*([^;\"]+)',tag)
   if hit and ' '+key+'=' not in tag:tag=tag[:-1]+' '+key+'="'+hit[1].strip().replace('"','&quot;')+'">'
  return tag
 s=re.sub(r'<text\b[^>]*>',attrs,s)
 s=re.sub(r'<svg\b([^>]*)>',lambda m:'<svg'+m[1]+' role="img" aria-labelledby="'+name+'-title '+name+'-desc">\n<title id="'+name+'-title">'+html.escape(desc.split('.')[0])+'.</title>\n<desc id="'+name+'-desc">'+html.escape(desc)+'</desc>',s,count=1)
 path.write_text("\n".join(line.rstrip() for line in s.splitlines())+"\n")
rows=read('weekly.csv');x=[int(r['project_week']) for r in rows];assert len(x)==39 and rows[-1]['complete']=='0'
fig,axs=plt.subplots(2,2,figsize=(6.25,6.0));fig.subplots_adjust(left=.10,right=.98,bottom=.13,top=.94,wspace=.32,hspace=.45)
for ax in axs.flat:setup(ax)
axs[0,0].bar(x,[int(r['work_commits']) for r in rows],width=.78,color=['.3']*38+['white'],edgecolor='.3');axs[0,0].set_yticks([0,1500,3000]);axs[0,0].set_ylim(0,3700)
axs[0,0].set_title('(a) Work commits',loc='left',fontsize=11,pad=10)
series=[('model_modules','Models','-','.05'),('multi_model_consumers','Consumers of ≥2 models','--','.45'),('static_verifier_files','Static',':','.05'),('dynamic_verifier_files','Dynamic','-.','.45')]
for key,label,style,c in series:axs[0,1].plot(x,[int(r[key]) for r in rows],color=c,linestyle=style,lw=1.5,label=label)
axs[0,1].set_ylim(0,400);axs[0,1].set_yticks([0,150,300]);axs[0,1].legend(loc='upper left',frameon=False,ncol=1,fontsize=10,columnspacing=.6,handlelength=1.5,handletextpad=.35);axs[0,1].set_title('(b) Models and checks',loc='left',fontsize=11,pad=10)
for ax,key,title,no,yt in [(axs[1,0],'retained_agent_starts','(c) Dispatches',11,[0,750,1500]),(axs[1,1],'epics_first_closed','(d) Epic completions',10,[0,20,40])]:
 observed=[r for r in rows if r[key] and (key!='epics_first_closed' or int(r['project_week'])<=31)]
 ax.bar([int(r['project_week']) for r in observed],[int(r[key]) for r in observed],width=.78,color=['white' if r['complete']=='0' else '.3' for r in observed],edgecolor='.3');ax.axvspan(.5,no+.5,color='.92',zorder=0);ax.text((no+1)/2,.55,'No records',transform=ax.get_xaxis_transform(),ha='center',va='center',fontsize=10)
 if key=='epics_first_closed':
  ax.axvspan(31.5,39.5,color='.92',zorder=0);ax.text(35.5,.55,'Unreviewed',transform=ax.get_xaxis_transform(),ha='center',va='center',rotation=90,fontsize=10)
 ax.set_title(title,loc='left',fontsize=11,pad=10);ax.set_yticks(yt);ax.set_ylim(0,yt[-1]*1.2)
fig.text(.10,.015,'* Week 39: December 3–6 only. Epic series ends at week 31.',fontsize=10)
save(fig,'docable-seip-longitudinal-261109','Four measures over 38 complete project weeks and partial week 39: work commits, models and checks, recovered dispatches, and documented Epic completions. Early shading denotes missing records; Epic weeks 32–39 are not fully reviewed. Week 39 is December 3–6 only.')
sizes=read('code_size_mapped.csv');groups=json.loads((D/'size_groups.json').read_text());sx=[int(r['project_week']) for r in sizes];rat=read('size_ratios.csv');end_ratio=sum(int(sizes[-1][k]) for k,l in groups['apparatus'])/sum(int(sizes[-1][k]) for k,l in groups['production'])
fig,axs=plt.subplots(2,1,figsize=(6.25,5.1));fig.subplots_adjust(left=.12,right=.98,bottom=.10,top=.92,hspace=.45)
for ax,g,title in zip(axs,['production','apparatus'],['(a) Production implementation','(b) Engineering apparatus']):
 pairs=groups[g];bands=ax.stackplot(sx,*[[int(r[k]) for r in sizes] for k,l in pairs],colors=[str(.93-i*.10) for i in range(len(pairs))],edgecolor='.25',linewidth=.45,labels=[l for k,l in pairs]);
 for band,hatch in zip(bands,['','///','...','\\\\','xx','--','++']):band.set_hatch(hatch)
 setup(ax);ax.set_title(title,loc='left',fontsize=11,pad=10)
 # Match the visible stack from its top band to its bottom band.
 handles,labels=ax.get_legend_handles_labels()
 ax.legend(handles[::-1],labels[::-1],loc='upper left',frameon=False,ncol=1,fontsize=10,handlelength=1.5)
 ax.set_ylim(0,1050000 if g=='production' else 4400000);ax.set_yticks([0,300000,600000] if g=='production' else [0,1000000,2000000])
fig.text(.12,.025,f'Apparatus / production: week 11 2.6×; week 31 3.8×; Dec 6 {end_ratio:.1f}×',fontsize=10)
save(fig,'docable-seip-composition-261109','Production and supporting source at 13 snapshots through December 6. Composition bands remain separate from the apparatus/production ratio: 2.6 at week 11, 3.6 at week 21, 3.8 at week 31. Historical documentation excluded. The final snapshot is in partial week 39.')
# NativeTikZ/PGFPlots are generated from the same data.
def coords(xs,ys):return ' '.join(f'({a},{b})' for a,b in zip(xs,ys))
base='mage plot,width=5.65cm,height=4.8cm,xmin=.4,xmax=39.6,xtick={1,11,21,31,39},xticklabels={Week 1,11,21,31,39*},ymin=0,tick label style={font=\\magefigurefont\\fontsize{10}{12}\\selectfont},title style={font=\\magefigurefont\\fontsize{11}{13}\\selectfont,at={(0,1.08)},anchor=west},legend style={draw=none,font=\\magefigurefont\\fontsize{10}{12}\\selectfont},legend cell align=left'
t='\\begin{tikzpicture}\n\\begin{groupplot}[group style={group size=2 by 2,horizontal sep=1.3cm,vertical sep=2cm},'+base+']\n'
t+='\\nextgroupplot[title={(a) Work commits},ymax=3700,ytick={0,1500,3000},yticklabels={0,1.5K,3K}]\n\\addplot[ybar,bar width=3.4pt,draw=black!30,fill=black!65] coordinates {'+coords(x[:-1],[int(r['work_commits']) for r in rows[:-1]])+'};\n'
t+='\\addplot[ybar,bar width=3.4pt,draw=black!65,fill=white] coordinates {(39,'+rows[-1]['work_commits']+')};\n'
t+='\\nextgroupplot[title={(b) Models and checks},ymax=430,ytick={0,150,300},legend columns=1,legend pos=north west]\n'
for (key,label,sty,c),style in zip(series,['solid','dashed','densely dotted','dashdotted']):t+='\\addplot[black,'+style+',line width=.8pt,no marks] coordinates {'+coords(x,[int(r[key]) for r in rows])+'};\\addlegendentry{'+label+'}\n'
for key,title,n,ymax,yt,ytl in [('retained_agent_starts','(c) Dispatches',11,1800,'0,750,1500','0,750,1.5K'),('epics_first_closed','(d) Epic completions',10,48,'0,20,40','0,20,40')]:
 t+='\\nextgroupplot[title={'+title+'},ymax='+str(ymax)+',ytick={'+yt+'},yticklabels={'+ytl+'}]\n'
 t+='\\path[fill=black!8] (axis cs:.5,0) rectangle (axis cs:'+str(n+.5)+','+str(ymax)+');\n\\addplot[ybar,bar width=3.4pt,draw=black!30,fill=black!65] coordinates {'+coords([int(r['project_week']) for r in rows if r[key] and (key!='epics_first_closed' or int(r['project_week'])<=31) and r['complete']=='1'],[int(r[key]) for r in rows if r[key] and (key!='epics_first_closed' or int(r['project_week'])<=31) and r['complete']=='1'])+'};\n\\node[align=center,font=\\magefigurefont\\fontsize{10}{12}\\selectfont] at (axis cs:'+str((n+1)/2)+','+str(ymax*.57)+') {No records};\n'
 if key=='retained_agent_starts':t+='\\addplot[ybar,bar width=3.4pt,draw=black!65,fill=white] coordinates {(39,'+rows[-1][key]+')};\n'
 if key=='epics_first_closed':t+='\\path[fill=black!8] (axis cs:31.5,0) rectangle (axis cs:39.5,48);\n\\node[align=center,font=\\magefigurefont\\fontsize{10}{12}\\selectfont,rotate=90] at (axis cs:35.5,27) {Unreviewed};\n'
t+='\\end{groupplot}\n\\node[anchor=north west,font=\\magefigurefont\\fontsize{10}{12}\\selectfont] at (0,-7.6) {* Week 39: December 3--6 only. Epic series ends at week 31.};\n\\end{tikzpicture}\n';(T/'docable-seip-longitudinal-261109.tex').write_text(t)
# Stacked native bands retain their data order; vertical legends reverse it to match top-to-bottom bands.
t='\\begin{tikzpicture}\n';pat=['','north east lines','dots','north west lines','crosshatch','horizontal lines','grid']
for group,y,title,ymax,ticks in [('production',0,'(a) Production implementation',1050000,'0,300000,600000'),('apparatus',-8.4,'(b) Engineering apparatus',4400000,'0,1000000,2000000')]:
 pairs=groups[group];cum=[0]*len(sx)
 t+='\\begin{axis}[mage plot,at={(0,'+str(y)+'cm)},anchor=north west,width=12.6cm,height=5.2cm,scale only axis,xmin=.4,xmax=39.6,ymin=0,ymax='+str(ymax)+',xtick={1,11,21,31,39},xticklabels={Week 1,11,21,31,39*},ytick={'+ticks+'},yticklabels={'+('0,300K,600K' if group=='production' else '0,1M,2M')+'},title={'+title+'},title style={font=\\magefigurefont\\fontsize{11}{13}\\selectfont,at={(0,1.07)},anchor=west},reverse legend,legend columns=1,legend pos=north west,legend style={draw=none,column sep=.3cm,font=\\magefigurefont\\fontsize{10}{12}\\selectfont}]\n'
 for j,(key,label) in enumerate(pairs):
  nxt=[v+int(row[key]) for v,row in zip(cum,sizes)];path=coords(sx,nxt)+' '+coords(sx[::-1],cum[::-1]);style='area legend,draw=black!60,fill=black!'+str(7+j*10)+',line width=.3pt'
  if pat[j]:style+=',postaction={pattern='+pat[j]+',pattern color=black!35}'
  t+='\\addplot['+style+'] coordinates {'+path+'} \\closedcycle;\\addlegendentry{'+label.replace('&','\\&')+'}\n';cum=nxt
 t+='\\end{axis}\n'
t+='\\node[anchor=north west,align=left,font=\\magefigurefont\\fontsize{11}{13}\\selectfont] at (0,-14.8) {Apparatus / production: week 11 2.6$\\times$; week 31 3.8$\\times$; Dec 6 '+f'{end_ratio:.1f}'+'$\\times$};\n\\end{tikzpicture}\n';(T/'docable-seip-composition-261109.tex').write_text(t)
