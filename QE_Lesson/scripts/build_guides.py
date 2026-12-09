"""Readable PDF companion to editable Markdown, using ReportLab (optional build dependency)."""
from pathlib import Path
from xml.sax.saxutils import escape
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Preformatted,LongTable,TableStyle
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
ROOT=Path(__file__).resolve().parents[1]
FONT=Path('/Users/user/miniconda/envs/DFT/lib/python3.13/site-packages/matplotlib/mpl-data/fonts/ttf')
pdfmetrics.registerFont(TTFont('DV',str(FONT/'DejaVuSans.ttf')))
pdfmetrics.registerFont(TTFont('DVB',str(FONT/'DejaVuSans-Bold.ttf')))
styles=getSampleStyleSheet()
for name in ['Normal','BodyText','Title','Heading1','Heading2','Heading3']:
    styles[name].fontName='DVB' if name.startswith('Heading') or name=='Title' else 'DV'
styles['Normal'].fontSize=9;styles['Normal'].leading=13
styles.add(ParagraphStyle(name='SmallTable',fontName='DV',fontSize=7,leading=10))
for stem in ['STUDENT_GUIDE','INSTRUCTOR_NOTES']:
    blocks=[];lines=(ROOT/f'{stem}.md').read_text().splitlines(); i=0
    while i<len(lines):
        line=lines[i]
        if not line.strip(): blocks.append(Spacer(1,5));i+=1;continue
        if line.startswith('```'):
            code=[]; i+=1
            while i<len(lines) and not lines[i].startswith('```'):code.append(lines[i]);i+=1
            blocks.append(Preformatted('\n'.join(code),ParagraphStyle('code',fontName='Courier',fontSize=7,leading=10)));i+=1;continue
        if line.startswith('|'):
            rows=[]
            while i<len(lines) and lines[i].startswith('|'):
                vals=[v.strip() for v in lines[i].strip('|').split('|')]
                if not all(set(v)<=set('-: ') for v in vals): rows.append([Paragraph(escape(v),styles['SmallTable']) for v in vals])
                i+=1
            tab=LongTable(rows,colWidths=[165]*len(rows[0]),repeatRows=1)
            tab.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'TOP'),('BACKGROUND',(0,0),(-1,0),colors.HexColor('#dce8f2')),('GRID',(0,0),(-1,-1),.3,colors.lightgrey),('BOTTOMPADDING',(0,0),(-1,-1),5)]));blocks.append(tab);continue
        if line.startswith('#'):
            level=len(line)-len(line.lstrip('#'));blocks.append(Paragraph(escape(line.lstrip('# ')),styles['Title' if level==1 else 'Heading2']));i+=1;continue
        para=[line];i+=1
        while i<len(lines) and lines[i].strip() and not lines[i].startswith(('#','|','```')):para.append(lines[i]);i+=1
        text=' '.join(para).replace('`','').replace('**','')
        blocks.append(Paragraph(escape(text),styles['Normal']))
    SimpleDocTemplate(str(ROOT/f'{stem}.pdf'),pagesize=(595.28,841.89),rightMargin=48,leftMargin=48,topMargin=45,bottomMargin=45).build(blocks)
print('Guide PDFs generated from Markdown. LaTeX build unavailable due to cache permissions; see pdf_build.log.')
