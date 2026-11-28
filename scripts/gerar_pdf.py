"""PDF autoexplicativo produzido SEM Word/LibreOffice, via ReportLab.

O Word e o PDF sao regenerados no mesmo comando a partir dos mesmos JSONs.
"""
from __future__ import annotations
import html
import json
from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, Image
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import matplotlib
from src.config import ROOT, TEAM, UCI_URL, RESULT_JSON, AUDIT_JSON, CLASSES
from scripts.verificar_estado import valid_state

OUT = ROOT / 'docs' / 'Relatorio_Tecnico.pdf'
BLUE = colors.HexColor('#173454')
TEAL = colors.HexColor('#087b8a')
PALE = colors.HexColor('#eff6fa')


def register_fonts():
    # Matplotlib fornece fontes DejaVu em Linux e Windows, independentes de Word.
    fonts = Path(matplotlib.get_data_path()) / 'fonts' / 'ttf'
    for logical, file in [('PDFRegular','DejaVuSans.ttf'),('PDFBold','DejaVuSans-Bold.ttf')]:
        path=fonts / file
        if path.exists() and logical not in pdfmetrics.getRegisteredFontNames():
            pdfmetrics.registerFont(TTFont(logical, str(path)))
    return ('PDFRegular','PDFBold') if 'PDFRegular' in pdfmetrics.getRegisteredFontNames() else ('Helvetica','Helvetica-Bold')


def h(value):
    return html.escape(str(value))


def number(n):
    return f'{int(n):,}'.replace(',', '.')


def pct(n):
    return f'{100*float(n):.2f}%'.replace('.', ',')


def make():
    verified = valid_state(require_full=False)
    if RESULT_JSON.exists() and not verified:
        raise RuntimeError('Resultados antigos/incompletos. Treine novamente para atualizar o PDF.')
    results=json.loads(RESULT_JSON.read_text(encoding='utf-8')) if verified and RESULT_JSON.exists() else None
    audit=json.loads(AUDIT_JSON.read_text(encoding='utf-8')) if verified and AUDIT_JSON.exists() else None
    font,bold=register_fonts()
    styles={
      'title':ParagraphStyle('p_title',fontName=bold,fontSize=21,leading=29,textColor=BLUE,spaceAfter=18),
      'h1':ParagraphStyle('p_h1',fontName=bold,fontSize=14,leading=20,textColor=BLUE,spaceBefore=16,spaceAfter=9,keepWithNext=True),
      'h2':ParagraphStyle('p_h2',fontName=bold,fontSize=11,leading=16,textColor=TEAL,spaceBefore=12,spaceAfter=7,keepWithNext=True),
      'body':ParagraphStyle('p_body',fontName=font,fontSize=9,leading=15,textColor=BLUE,spaceAfter=8),
      'small':ParagraphStyle('p_small',fontName=font,fontSize=7.7,leading=11,textColor=BLUE,spaceAfter=5),
      'label':ParagraphStyle('p_label',fontName=bold,fontSize=9,leading=13,textColor=TEAL,spaceAfter=5),
      'cell':ParagraphStyle('p_cell',fontName=font,fontSize=7,leading=10,textColor=BLUE),
      'cellbold':ParagraphStyle('p_cellbold',fontName=bold,fontSize=7,leading=10,textColor=colors.white),
    }
    story=[]
    def paragraph(t,style='body'):story.append(Paragraph(t,styles[style]))
    def heading(t,level=1):paragraph(h(t), 'h1' if level==1 else 'h2')
    def grid(headers, rows, widths=None):
        data=[[Paragraph(h(v),styles['cellbold']) for v in headers]]
        data += [[Paragraph(h(v),styles['cell']) for v in row] for row in rows]
        t=Table(data,colWidths=widths,repeatRows=1,hAlign='LEFT')
        t.setStyle(TableStyle([
            ('BACKGROUND',(0,0),(-1,0),BLUE),
            ('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,PALE]),
            ('VALIGN',(0,0),(-1,-1),'TOP'),
            ('BOTTOMPADDING',(0,0),(-1,-1),7),
            ('TOPPADDING',(0,0),(-1,-1),7),
            ('LEFTPADDING',(0,0),(-1,-1),7),
            ('LINEBELOW',(0,-1),(-1,-1),0.4,colors.HexColor('#d2dfe7')),
        ]))
        story.append(t);story.append(Spacer(1,9))
    def image_from(path,width_cm):
        path=Path(path)
        if path.exists():
            from PIL import Image as PILImage
            with PILImage.open(path) as im:
                ow,oh=im.size
            story.append(Image(str(path),width=width_cm*cm,height=width_cm*cm*oh/ow))

    paragraph('UNIFAVIP WYDEN  |  TÓPICOS EM BIG DATA COM PYTHON','label')
    paragraph('Classificação da Readmissão Hospitalar em Pacientes com Diabetes','title')
    paragraph('Projeto acadêmico extensionista · Disciplina WYD6399 · Prof. Mestre Melquezedeque Lima','body')
    paragraph('<b>Equipe</b>','label')
    for member in TEAM:paragraph(h(member),'small')
    paragraph('<b>Apresentação:</b> 30/11/2026 · Caruaru, Pernambuco','body')
    state='RESULTADOS EXPERIMENTAIS INCLUÍDOS' if results else 'RESULTADOS PENDENTES: é necessário executar o treinamento na base UCI'
    paragraph('<b>Situação:</b> '+h(state),'body')
    story.append(PageBreak())
    heading('Resumo')
    paragraph('Estudo acadêmico sobre readmissão hospitalar de pacientes com diabetes, com 101.766 encontros no conjunto original, 50 colunas e três categorias de readmissão. O fluxo contempla limpeza, análise de atributos, modelagem por pipelines, validação cruzada por paciente, busca de hiperparâmetros e comunicação por interface interativa. Nenhum resultado é indicado como evidência de validade clínica.')
    heading('1. Introdução')
    paragraph('Readmissões hospitalares são importantes para a investigação do cuidado após alta e da utilização de recursos. O conjunto UCI Diabetes 130-US Hospitals 1999–2008 reúne dados históricos de 130 hospitais e redes norte-americanas. Um registro corresponde a um encontro hospitalar, e uma pessoa pode aparecer mais de uma vez.')
    paragraph('O objetivo é classificar a variável <b>readmitted</b> nas categorias &lt;30 (retorno antes de 30 dias), &gt;30 (retorno depois de 30 dias) e NO (nenhum retorno registrado no conjunto). A classificação é exploratória e não constitui diagnóstico, previsão clínica validada nem recomendação de conduta.')
    heading('2. Metodologia')
    heading('2.1 Base e tratamento',2)
    grid(['Característica','Detalhamento'],[
        ('Fonte','UCI Machine Learning Repository, dataset 296, licença CC BY 4.0'),
        ('Dimensões originais','101.766 encontros, 50 colunas; 47 preditores, dois IDs e um target'),
        ('Identificadores','encounter_id identifica a internação; patient_nbr identifica o paciente'),
        ('Rótulos','<30 / >30 / NO'),
        ('Qualidade','? como ausente, None em testes como não realizado; outliers numéricos auditados'),
    ],[3.6*cm,12.0*cm])
    paragraph('Critérios pré-especificados: remoção de encontros duplicados pelo ID, exclusão de alta para óbito/hospice (códigos 11, 13, 14, 19, 20, 21), engenharia de categorias ICD-9 e exclusão justificada de identificadores e atributos sensíveis da predição. Outliers plausíveis são preservados; contagens negativas são tratadas como ausentes.')
    heading('2.2 Modelos, validação e avaliação',2)
    paragraph('Regressão Logística, Árvore de Decisão e Floresta Aleatória. Treino/teste separado por paciente usando GroupShuffleSplit; validação StratifiedGroupKFold com três dobras; GridSearchCV com seleção por F1-macro ou acurácia, definida antes de consultar o teste. Imputação, log1p, padronização e One-Hot são ajustados apenas na porção de treino de cada fold. Avaliação final por F1 macro, acurácia, precisão, sensibilidade, AUROC One-vs-Rest e matriz de confusão.')
    heading('2.3 Fluxograma',2)
    image_from(ROOT/'docs'/'fluxograma.png',15.0)
    paragraph('Fluxograma autoral editável no arquivo docs/fluxograma.drawio.','small')
    heading('3. Resultados e discussão')
    if audit:
        grid(['Indicador','Resultado apurado'],[
            ('Encontros originais',number(audit['registros_brutos'])),
            ('Pacientes originais',number(audit['pacientes_unicos_brutos'])),
            ('Duplicatas de encontro excluídas',number(audit['duplicatas_encounter_id_descartadas'])),
            ('Altas óbito/hospice excluídas',number(audit['altas_obito_hospice_descartadas'])),
            ('Encontros elegíveis',number(audit['registros_elegiveis'])),
            ('Variáveis selecionadas',str(len(audit['variaveis_selecionadas']))),
        ],[8*cm,7.6*cm])
        paragraph('Classes elegíveis: '+', '.join(f'<b>{h(k)}:</b> {number(v)}' for k,v in audit['classes_elegiveis'].items())+'.')
        most=sorted(audit['percentual_ausencias_brutas'].items(),key=lambda v:v[1],reverse=True)[:5]
        paragraph('Maiores ausências no arquivo bruto: '+', '.join(f'{h(k)} ({v:.1f}%)' for k,v in most)+'.')
    else:
        paragraph('A etapa quantitativa depende do CSV original. Os números de exclusões, seleção de variáveis e métricas serão gerados automaticamente na primeira execução completa; a planilha de apoio contém apenas o resumo e dicionário de dados.')
    if results:
        if results.get('baseline_classe_majoritaria'):
            base=results['baseline_classe_majoritaria']
            paragraph('Modelo trivial (classe mais frequente): acurácia '+pct(base['acuracia'])+' e F1-macro '+pct(base['f1_macro'])+'. Não identifica a classe minoritária. Esta é a referência mínima para a avaliação.')
        if results['treinamento']['modo']!='completo':
            paragraph('<b>AVISO:</b> execução de teste rápido; não usar métricas como resultados finais.')
        grid(['Modelo','F1 CV','F1 teste','Acurácia','AUROC macro'],[
            [m['modelo'],pct(m['f1_macro_cv']),pct(m['f1_macro']),pct(m['acuracia']),pct(m['auc_roc_ovr_macro'])]
            for m in results['modelos']
        ],[4.5*cm,2.6*cm,2.6*cm,2.6*cm,3.3*cm])
        paragraph('Melhor por '+('acurácia' if results.get('treinamento',{}).get('metrica_selecao')=='acuracia' else 'F1-macro')+' na validação cruzada: <b>'+h(results['modelo_selecionado_por_cv'])+'</b>. O conjunto de teste reservado não foi usado nessa seleção.')
        for model in results['modelos']:
            heading('3.x. '+model['modelo'],2)
            paragraph('Parâmetros encontrados: '+h(model['melhores_parametros']),'small')
            grid(['Classe','Precisão','Sensibilidade','Especificidade','F1','Suporte'],[
                [c,pct(model['relatorio_por_classe'][c]['precision']),pct(model['relatorio_por_classe'][c]['recall']),pct(model.get('especificidade_por_classe',{}).get(c,0)),pct(model['relatorio_por_classe'][c]['f1-score']),str(int(model['relatorio_por_classe'][c]['support']))]
                for c in CLASSES
            ],[2.3*cm,2.4*cm,2.9*cm,3.1*cm,2.4*cm,2.6*cm])
            image_from(ROOT/model['arquivo_matriz'],11.5)
    else:
        grid(['Modelo','F1 CV','F1 teste','AUROC'],[(a,'A calcular','A calcular','A calcular') for a in ['Regressão Logística','Árvore de Decisão','Floresta Aleatória']],[5.6*cm,3.2*cm,3.3*cm,3.5*cm])
        paragraph('<b>Não apresentar valores simulados como reais.</b> O conjunto de dados clínicos original deve ser baixado e os três modelos precisam ser treinados antes da apresentação.')
    heading('4. Limitações e conclusão')
    paragraph('Os dados são antigos (1999–2008), provenientes de sistemas específicos, com possível sub-registro de readmissões fora da rede e desbalanceamento entre classes. Separação por paciente reduz vazamento por identidade, mas não equivale a validação externa. Correlação entre atributo e readmissão não implica causalidade. O modelo é apenas uma demonstração acadêmica.')
    heading('5. Referências')
    refs=[
      'CLORE, J.; CIOS, K.; DESHAZO, J.; STRACK, B. Diabetes 130-US Hospitals for Years 1999–2008. UCI Machine Learning Repository, 2014. DOI: 10.24432/C5230J. '+UCI_URL,
      'STRACK, B. et al. Impact of HbA1c Measurement on Hospital Readmission Rates. BioMed Research International, 2014, Article ID 781670. https://doi.org/10.1155/2014/781670',
      'SCIKIT-LEARN. StratifiedGroupKFold e GridSearchCV. https://scikit-learn.org/stable/',
      'MELQUEZEDEQUE LIMA. Diretriz para o desenvolvimento do projeto da disciplina WYD6399. Material acadêmico, 2026.',
      'EQUIPE. Projeto Diabetes e Readmissão. Planilha-base fornecida, 2026.',
    ]
    for ref in refs:paragraph(h(ref),'small')

    def decorations(canvas, doc):
        canvas.saveState()
        canvas.setStrokeColor(colors.HexColor('#bfd6e6'))
        canvas.line(2.25*cm,1.7*cm,A4[0]-2.25*cm,1.7*cm)
        canvas.setFont(font,8)
        canvas.setFillColor(BLUE)
        canvas.drawString(2.25*cm,1.35*cm,'UNIFAVIP WYDEN  |  PROJETO ACADÊMICO  |  2026')
        canvas.drawRightString(A4[0]-2.25*cm,1.35*cm,str(doc.page))
        canvas.restoreState()
    doc=SimpleDocTemplate(str(OUT),pagesize=A4,rightMargin=2.25*cm,leftMargin=2.25*cm,topMargin=2.5*cm,bottomMargin=2.25*cm,
                          title='Relatório técnico – Readmissão hospitalar e diabetes',author='Equipe Big Data – Unifavip Wyden')
    doc.build(story,onFirstPage=decorations,onLaterPages=decorations)
    print('[OK] PDF atualizado automaticamente:',OUT)
    return OUT


if __name__=='__main__':make()
