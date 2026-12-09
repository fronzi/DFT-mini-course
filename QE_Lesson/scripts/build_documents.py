"""Build local PDF slide copy from reviewed slide renders, and editable Beamer source."""
from pathlib import Path
import json,shutil,argparse
from PIL import Image,ImageOps,ImageDraw
from reportlab.pdfgen.canvas import Canvas
ROOT=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser(); parser.add_argument('--renders',type=Path,required=True,help='Directory of ordered slide-N.png renders'); RENDERS=parser.parse_args().renders
content=json.loads((ROOT/'slides/content.json').read_text())
c=Canvas(str(ROOT/'slides/QE_Lesson.pdf'),pagesize=(960,540))
thumbs=[]
for n in range(1,len(content)+2):
    p=RENDERS/f'slide-{n}.png'; c.drawImage(str(p),0,0,width=960,height=540); c.showPage()
    im=Image.open(p).convert('RGB'); im.thumbnail((640,360)); thumbs.append(im)
c.save()
for start in range(0,len(thumbs),4):
    sheet=Image.new('RGB',(1280,720),'white')
    for j,im in enumerate(thumbs[start:start+4]): sheet.paste(im,((j%2)*640,(j//2)*360))
    sheet.save(ROOT/'reference'/f'slides_review_{start//4+1}.png')
def esc(s):
    for a,b in [('\\',r'\textbackslash{}'),('&',r'\&'),('%',r'\%'),('_',r'\_'),('#',r'\#'),('³',r'$^3$'),('₂',r'$_2$'),('ψ',r'$\psi$'),('Σ',r'$\Sigma$'),('Γ',r'$\Gamma$'),('δ',r'$\delta$'),('ℏ',r'$\hbar$'),('²',r'$^2$'),('√',r'$\sqrt{}$'),('≤',r'$\leq$'),('−','-'),('→',r'$\rightarrow$'),('½',r'$1/2$'),('⁻⁹',r'$^{-9}$'),('×',r'$\times$'),('·',r'$\cdot$')]:s=s.replace(a,b)
    return s
tex=r'''\documentclass[aspectratio=169]{beamer}
\usetheme{Boadilla}
\usepackage[utf8]{inputenc}
\title{Quantum ESPRESSO: simple lattices and hydrogen adsorption}
\subtitle{Companion to the ORCA laboratory}
\date{}
\begin{document}
\frame{\titlepage}
'''
for title,sub,body in content:
    tex+='\\begin{frame}{'+esc(title)+'}\n\\small '+esc(sub)+'\\par\\medskip\n\\begin{itemize}\n'
    tex+=''.join('\\item '+esc(line)+'\n' for line in body.splitlines())
    tex+='\\end{itemize}\n\\end{frame}\n'
tex+='\\end{document}\n'; (ROOT/'slides/QE_Lesson.tex').write_text(tex)
print('Slides PDF and editable Beamer source written.')
