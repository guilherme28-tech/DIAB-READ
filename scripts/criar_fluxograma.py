"""Cria SVG + fonte editavel diagrams.net, autoria original do projeto."""
from pathlib import Path
from xml.sax.saxutils import escape
from src.config import ROOT

OUT=ROOT/"docs"; OUT.mkdir(exist_ok=True)
steps=[
    ("01", "BASE BRUTA", "UCI 296 · 101.766 encontros · 50 colunas"),
    ("02", "AUDITORIA / LIMPEZA", "Ausências · duplicatas · elegibilidade"),
    ("03", "DIVISÃO TREINO / TESTE", "80%/20% por paciente · sem sobreposição"),
    ("04", "SELEÇÃO DE VARIÁVEIS", "Critérios justificados · somente no treino"),
    ("05", "PRÉ-PROCESSAMENTO", "Imputação · log1p · One-Hot · padronização"),
    ("06", "MODELOS", "Regressão Logística · Árvore · Floresta"),
    ("07", "VALIDAÇÃO E GRID SEARCH", "3 folds agrupados · melhores parâmetros"),
    ("08", "AVALIAÇÃO FINAL", "F1 macro · AUROC · matriz de confusão"),
]
W,H=1120,830
x1,x2=40,570
nodes=[]
for idx,(num,label,desc) in enumerate(steps):
    row=idx//2; col=idx%2
    x=[x1,x2][col]; y=90+row*182
    nodes.append((x,y,510,133,num,label,desc))
color=["#2B6F94","#226A87","#1C6C8B","#116C84","#285B90","#3B588C","#39528A","#0C7778"]
parts=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="Fluxograma da metodologia de classificacao de readmissao">',
       '<rect width="1120" height="830" rx="24" fill="#F4F8FC"/>',
       '<text x="40" y="48" font-family="Arial" font-size="28" font-weight="700" fill="#112849">METODOLOGIA DA CLASSIFICAÇÃO</text>',
       '<text x="40" y="72" font-family="Arial" font-size="15" fill="#53708D">Fluxo reproduzível: da base bruta à avaliação final</text>']
for idx,(x,y,w,h,num,label,desc) in enumerate(nodes):
    parts+= [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="17" fill="white" stroke="#D4E2EF" stroke-width="2"/>',
             f'<rect x="{x}" y="{y}" width="9" height="{h}" rx="4" fill="{color[idx]}"/>',
             f'<circle cx="{x+45}" cy="{y+43}" r="25" fill="{color[idx]}"/>',
             f'<text x="{x+45}" y="{y+49}" font-family="Arial" font-size="17" font-weight="bold" fill="white" text-anchor="middle">{num}</text>',
             f'<text x="{x+88}" y="{y+47}" font-family="Arial" font-size="19" font-weight="700" fill="#1B3657">{label}</text>',
             f'<text x="{x+22}" y="{y+99}" font-family="Arial" font-size="15" fill="#4C6580">{escape(desc)}</text>']
# arrows snake route 0->1->3->2->4->5->7->6? To avoid line crossing use horizontal rows and vertical rightmost connections
# Logical order is left-to-right per row, row-to-row via vertical arrows from right to next row left; horizontal arrow at row crossing visually
for idx in [0,2,4,6]:
    x,y,w,h,*_=nodes[idx]
    parts += [f'<path d="M{x+w} {y+66} H{x+w+20}" stroke="#567C9E" stroke-width="3" fill="none"/>',
              f'<path d="M{x+w+18} {y+60} L{x+w+27} {y+66} L{x+w+18} {y+72}" fill="#567C9E"/>']
for idx in [1,3,5]:
    x,y,w,h,*_=nodes[idx]
    parts += [f'<path d="M{x+250} {y+h} V{y+h+45} H310 V{y+h+61}" stroke="#7190AF" stroke-width="2.5" fill="none" stroke-dasharray="6,5"/>']
parts.append('</svg>')
(OUT/'fluxograma.svg').write_text('\n'.join(parts),encoding='utf-8')
# Editable diagrams.net, with explicit edges in sequential order.
xml=['<mxfile host="app.diagrams.net" version="24.6.4"><diagram name="Metodologia" id="DiabRead"><mxGraphModel dx="1120" dy="830" grid="1" gridSize="10" page="1" pageWidth="1169" pageHeight="827"><root><mxCell id="0"/><mxCell id="1" parent="0"/>']
for i,(x,y,w,h,num,label,desc) in enumerate(nodes):
    style=f'rounded=1;whiteSpace=wrap;html=1;fillColor=#F9FCFF;strokeColor={color[i]};fontColor=#15304D;fontSize=16;spacing=10;'
    val=escape(f'{num} | {label}') + '&#xa;' + escape(desc)
    xml.append(f'<mxCell id="n{i}" value="{val}" style="{style}" vertex="1" parent="1"><mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
for i in range(7):
    xml.append(f'<mxCell id="e{i}" style="endArrow=block;strokeColor=#6587A6;strokeWidth=2;edgeStyle=orthogonalEdgeStyle;rounded=1;" edge="1" parent="1" source="n{i}" target="n{i+1}"><mxGeometry relative="1" as="geometry"/></mxCell>')
xml.append('</root></mxGraphModel></diagram></mxfile>')
(OUT/'fluxograma.drawio').write_text(''.join(xml),encoding='utf-8')
print('Criados fluxograma.svg e fluxograma.drawio')
if __name__ == '__main__': pass
