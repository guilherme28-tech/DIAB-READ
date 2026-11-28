"""Cria slides de apoio editáveis. Nunca inventa números de desempenho."""
from __future__ import annotations
import json
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from src.config import ROOT, TEAM, RESULT_JSON, AUDIT_JSON, UCI_URL
from scripts.verificar_estado import valid_state

OUT = ROOT / 'docs' / 'Apresentacao_DIAB_READ.pptx'
NAVY=RGBColor(20,25,30)
DARK=RGBColor(20,25,30)
WHITE=RGBColor(247,250,253)
MUTED=RGBColor(190,205,217)
TEAL=RGBColor(135,185,223)
ORANGE=RGBColor(170,208,238)
PANEL=RGBColor(39,55,68)


def textbox(slide,x,y,w,h,text,size=20,bold=False,color=WHITE,align=None):
    frame=slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)).text_frame
    frame.clear();frame.word_wrap=True
    frame.margin_left=Inches(0.025);frame.margin_right=Inches(0.025)
    p=frame.paragraphs[0];p.text=str(text)
    p.font.name='Aptos';p.font.size=Pt(size);p.font.bold=bold;p.font.color.rgb=color
    p.space_before=Pt(0);p.space_after=Pt(0)
    if align is not None:p.alignment=align
    return frame


def shape(slide,x,y,w,h,fill=PANEL,radius=True):
    obj=slide.shapes.add_shape(MSO_SHAPE.RECTANGLE,
             Inches(x),Inches(y),Inches(w),Inches(h))
    obj.fill.solid();obj.fill.fore_color.rgb=fill;obj.line.fill.background()
    return obj


def slide_base(prs,number,eyebrow,title,speaker):
    s=prs.slides.add_slide(prs.slide_layouts[6])
    s.background.fill.solid();s.background.fill.fore_color.rgb=DARK
    shape(s,.48,.46,.1,.46,TEAL,False)
    textbox(s,.72,.43,11,.32,eyebrow.upper(),12,True,TEAL)
    textbox(s,.72,.85,11.85,.82,title,30,True)
    shape(s,.69,6.88,11.95,.015,PANEL,False)
    textbox(s,.72,7.02,10,.22,'DIAB-READ   |   UNIFAVIP WYDEN   |   30 NOV 2026',9,False,MUTED)
    textbox(s,12.02,7.00,.55,.25,f'{number:02}',10,True,TEAL,PP_ALIGN.RIGHT)
    if speaker: textbox(s,10.1,.48,2.45,.35,speaker,10,False,MUTED,PP_ALIGN.RIGHT)
    return s


def card(s,x,y,w,h,title,body,tag=None):
    shape(s,x,y,w,h)
    textbox(s,x+.23,y+.22,w-.46,.46,title,18,True,TEAL)
    textbox(s,x+.23,y+.83,w-.46,h-1.03,body,16,False,WHITE)
    if tag:textbox(s,x+.23,y+h-.37,w-.46,.24,tag,11,True,ORANGE)


def para(s,x,y,w,text,size=20,color=WHITE):
    textbox(s,x,y,w,1.45,text,size,False,color)


def metric(s,x,y,w,label,value,caption):
    shape(s,x,y,w,1.75)
    textbox(s,x+.17,y+.18,w-.34,.28,label.upper(),11,True,MUTED)
    textbox(s,x+.17,y+.54,w-.34,.57,value,29,True,TEAL)
    textbox(s,x+.17,y+1.22,w-.34,.34,caption,11,False,MUTED)


def main():
    verified=valid_state(require_full=False)
    if RESULT_JSON.exists() and not verified:
        raise RuntimeError('Resultados antigos ou incompletos encontrados. Treine novamente antes de atualizar slides.')
    results=json.loads(RESULT_JSON.read_text(encoding='utf-8')) if verified and RESULT_JSON.exists() else None
    audit=json.loads(AUDIT_JSON.read_text(encoding='utf-8')) if verified and AUDIT_JSON.exists() else None
    # Slides de apresentacao nunca incorporam metricas do modo rapido exploratorio.
    if results and results.get('treinamento',{}).get('modo') != 'completo':
        results = None
    prs=Presentation();prs.slide_width=Inches(13.333);prs.slide_height=Inches(7.5)
    # 1
    s=prs.slides.add_slide(prs.slide_layouts[6]);s.background.fill.solid();s.background.fill.fore_color.rgb=NAVY
    shape(s,.75,.84,.14,1.14,TEAL,False)
    textbox(s,1.03,.88,10,.42,'CIÊNCIA DE DADOS  /  MACHINE LEARNING  /  SAÚDE',15,True,TEAL)
    textbox(s,1.03,1.55,11.5,1.75,'Readmissão hospitalar\nde pacientes com diabetes',39,True,WHITE)
    textbox(s,1.03,3.65,10.85,.83,'Classificação multiclasse com dados públicos de 130 hospitais e redes dos EUA',21,False,MUTED)
    shape(s,1.0,5.13,11.25,.025,TEAL,False)
    textbox(s,1.03,5.36,11.5,.75,'Tópicos em Big Data com Python  •  Prof. Melquezedeque Lima  •  30/11/2026',15,False,WHITE)
    textbox(s,1.03,6.32,11.5,.41,'Equipe: Fábio Guilherme  ·  João Filipe  ·  Matheus Rhyan  ·  Vinícius Gabriel  ·  Roberto Bezerra',11,False,MUTED)
    # 2
    s=slide_base(prs,2,'Parte 01 • Contexto','Qual é o problema?','Fábio Guilherme')
    card(s,.75,2.0,5.7,3.6,'A situação','Após uma alta hospitalar, alguns pacientes voltam a ser internados. Esses retornos merecem investigação.')
    card(s,6.72,2.0,5.7,3.6,'A pergunta','É possível distinguir padrões associados à readmissão a partir das características da internação?')
    textbox(s,.81,6.05,11.8,.37,'Objetivo acadêmico: comparar classificadores e comunicar resultados de forma crítica.',17,True,ORANGE)
    # 3
    s=slide_base(prs,3,'Parte 01 • Variável-alvo','O que o algoritmo tenta classificar?','Fábio Guilherme')
    card(s,.75,1.97,3.83,3.86,'<30','Readmissão registrada em menos de 30 dias.','Readmissão precoce')
    card(s,4.75,1.97,3.83,3.86,'>30','Readmissão registrada após 30 dias.','Readmissão posterior')
    card(s,8.75,1.97,3.83,3.86,'NO','Nenhuma readmissão registrada na base observada.','Sem retorno observado')
    # 4
    s=slide_base(prs,4,'Parte 01 • Fonte','Uma base pública, bruta e histórica','João Filipe')
    metric(s,.75,2.05,2.84,'Encontros','101.766','Registros hospitalares')
    metric(s,3.74,2.05,2.84,'Colunas','50','Dados + IDs + alvo')
    metric(s,6.73,2.05,2.84,'Features','47','Preditores descritos na UCI')
    metric(s,9.72,2.05,2.84,'Período','1999–2008','Hospitais norte-americanos')
    para(s,.9,4.66,11.5,'Unidade de análise: encontro hospitalar. A mesma pessoa pode ter mais de uma internação.',21)
    textbox(s,.9,5.85,11.65,.5,'Fonte: UCI Machine Learning Repository #296  •  DOI 10.24432/C5230J  •  CC BY 4.0',13,False,MUTED)
    # 5
    s=slide_base(prs,5,'Parte 03 • Análise','Qualidade e elegibilidade dos dados','João Filipe')
    if audit:
        metric(s,.78,2.15,3.75,'Após filtros',f"{audit['registros_elegiveis']:,}".replace(',','.'),'Internações elegíveis')
        metric(s,4.8,2.15,3.75,'Duplicatas',str(audit['duplicatas_encounter_id_descartadas']),'IDs de encontro')
        metric(s,8.82,2.15,3.75,'Altas excluídas',f"{audit['altas_obito_hospice_descartadas']:,}".replace(',','.'),'Óbito e hospice')
        para(s,.9,4.66,11.7,'Auditoria calculada nos registros reais. Gráficos detalhados disponíveis no Streamlit.',18,ORANGE)
    else:
        card(s,.77,2.08,5.72,3.65,'O que verificamos','Ausências (?), variáveis categóricas, registros repetidos, valores extremos e altas não elegíveis.')
        card(s,6.74,2.08,5.72,3.65,'Resultados de auditoria','Quantidades e gráficos serão preenchidos automaticamente após carregar os dados oficiais.', 'PENDENTE DE EXECUÇÃO')
    # 6
    s=slide_base(prs,6,'Parte 03 • Exploração','Uma variável de cada vez contra o alvo','João Filipe')
    card(s,.78,2.03,5.7,3.7,'Numéricas','Boxplots por classe, valores extremos e diferenças na distribuição de tempo, exames e internações.')
    card(s,6.73,2.03,5.7,3.7,'Categóricas','Barras proporcionais por categoria; grupos menos frequentes reunidos para facilitar leitura.')
    textbox(s,.87,6.02,11.8,.45,'Demonstração ao vivo: aba 03 → escolher number_inpatient → comparar as classes.',16,True,ORANGE)
    # 7
    s=slide_base(prs,7,'Parte 02 • Seleção','Quais atributos entram na modelagem?','Matheus Rhyan')
    card(s,.78,2.05,5.7,3.66,'Entram','Histórico de internações, tempo de permanência, exames, prescrições e diagnósticos agrupados.')
    card(s,6.72,2.05,5.7,3.66,'Ficam fora','IDs, raça e gênero como preditores; peso muito ausente; payer_code como possível proxy social.')
    if audit:textbox(s,.9,6.03,11,.32,'Selecionados no conjunto de treino: '+str(len(audit['variaveis_selecionadas']))+' atributos.',16,True,ORANGE)
    else:textbox(s,.9,6.03,11,.32,'Seleção por domínio + exclusão de colunas constantes ou 90% ausentes no treino.',15,True,ORANGE)
    # 8
    s=slide_base(prs,8,'Parte 02 • Metodologia','Da base bruta até a avaliação','Matheus Rhyan')
    phases=[('1. Dados brutos','UCI #296'),('2. Auditoria','Ausências + outliers'),('3. Divisão','Por paciente'),('4. Seleção','Critérios explícitos'),('5. Preparação','Pipelines'),('6. Modelos','3 algoritmos'),('7. Otimização','CV + Grid Search'),('8. Avaliação','Teste reservado')]
    for i,(h,b) in enumerate(phases):
        x=.75+(i%4)*3.15;y=1.92+(i//4)*2.04
        shape(s,x,y,2.92,1.73)
        textbox(s,x+.16,y+.21,2.55,.41,h,15,True,TEAL)
        textbox(s,x+.16,y+.87,2.54,.49,b,13,False,WHITE)
    textbox(s,.85,6.38,11.6,.36,'Fluxograma completo e editável: docs/fluxograma.drawio',14,True,ORANGE)
    # 9
    s=slide_base(prs,9,'Parte 02 • Preparação','Como dados heterogêneos viram entradas?','Matheus Rhyan')
    cards=[('Numéricas','Mediana → log1p → padronização'),('Categóricas','Categoria ausente → One-Hot'),('Códigos ICD-9','Agrupamento por sistema clínico'),('Controle de vazamento','Transformações ajustadas só no treino')]
    for i,(h,b) in enumerate(cards):card(s,.77+(i%2)*6.0,1.98+(i//2)*2.07,5.72,1.86,h,b)
    # 10
    s=slide_base(prs,10,'Parte 02 • Validação','Como protegemos a comparação?','Vinícius Gabriel')
    card(s,.78,2.03,5.73,3.65,'Treino e teste','GroupShuffleSplit por patient_nbr; aproximadamente 80%/20%. Mesmo paciente nunca aparece nos dois conjuntos.')
    card(s,6.73,2.03,5.73,3.65,'Seleção do modelo','StratifiedGroupKFold com 3 dobras, GridSearchCV e F1-macro ou acurácia conforme objetivo.')
    textbox(s,.92,6.02,11.8,.42,'O conjunto de teste só é usado na avaliação final, não na escolha de hiperparâmetros.',16,True,ORANGE)
    # 11
    s=slide_base(prs,11,'Parte 02 • Modelos','Três famílias, uma comparação justa','Vinícius Gabriel')
    card(s,.75,2.02,3.82,3.78,'Regressão Logística','Referência linear, interpretável e regularizada.')
    card(s,4.76,2.02,3.82,3.78,'Árvore de Decisão','Regras condicionais e relações não lineares.')
    card(s,8.76,2.02,3.82,3.78,'Floresta Aleatória','Combinação de árvores para reduzir variância.')
    # 12
    s=slide_base(prs,12,'Parte 04 • Resultados','Comparação quantitativa','Roberto Bezerra')
    if results:
        selecao=results.get('treinamento',{}).get('metrica_selecao','f1_macro')
        ordenacao='acuracia_cv' if selecao=='acuracia' else 'f1_macro_cv'
        m=sorted(results['modelos'],key=lambda x:x[ordenacao],reverse=True)
        for i,row in enumerate(m):
            x=.85;y=1.95+i*1.35
            shape(s,x,y,11.58,1.12)
            textbox(s,x+.26,y+.2,4.05,.5,row['modelo'],18,True,WHITE)
            textbox(s,x+4.65,y+.2,3.1,.5,f"{('Acc' if selecao=='acuracia' else 'F1')} CV: {100*row[ordenacao]:.2f}%",18,True,TEAL)
            textbox(s,x+8.02,y+.2,3.1,.5,f"Acurácia: {100*row['acuracia']:.2f}%",18,True,ORANGE)
        textbox(s,.92,6.33,11.8,.36,'Melhor por '+('acurácia' if selecao=='acuracia' else 'F1-macro')+' na validação: '+results['modelo_selecionado_por_cv'],15,True,TEAL)
    else:
        card(s,.79,2.02,11.63,3.85,'Métricas em processamento','Após baixar e treinar com o CSV oficial, este slide exibirá os resultados de F1 macro da validação e do teste de cada modelo.','NÃO UTILIZAR NÚMEROS SINTÉTICOS')
    # 13
    s=slide_base(prs,13,'Parte 04 • Interpretação','Por que olhar a classe <30?','Roberto Bezerra')
    card(s,.77,2.02,5.73,3.76,'Sensibilidade','Entre os casos de retorno precoce, quantos o modelo consegue identificar? Acurácia geral não responde sozinha.')
    if results:
        best=next(z for z in results['modelos'] if z['modelo']==results['modelo_selecionado_por_cv'])
        val=100*best['relatorio_por_classe']['<30']['recall']
        card(s,6.75,2.02,5.73,3.76,'Valor calculado',f'Sensibilidade para <30 no conjunto de teste: {val:.2f}%. Compare com as demais classes.')
    else:
        card(s,6.75,2.02,5.73,3.76,'O que mostrar','Aba 04: matriz de confusão e métricas de precisão, sensibilidade e F1 para cada classe.')
    # 14
    s=slide_base(prs,14,'Discussão','O que os resultados NÃO demonstram','Roberto Bezerra')
    card(s,.79,2.03,5.71,3.76,'Limites dos dados','Registros históricos dos EUA, readmissões observadas nas redes da base e ausência de validação externa ou temporal.')
    card(s,6.73,2.03,5.71,3.76,'Limites das conclusões','Associação não é causalidade. Este modelo não está validado para diagnóstico nem decisões hospitalares.')
    # 15
    s=slide_base(prs,15,'Demonstração ao vivo','Quatro abas, uma narrativa','Equipe completa')
    for i,(h,b) in enumerate([('01. Contexto','problema + classes'),('02. Metodologia','fluxograma + variáveis'),('03. Análise','gráficos interativos'),('04. Resultados','CV + matriz + ROC')]):
        card(s,.76+(i%2)*6.0,1.93+(i//2)*2.15,5.75,1.95,h,b)
    # 16
    s=slide_base(prs,16,'Encerramento','O que entregamos?','Equipe completa')
    card(s,.77,2.03,5.7,3.74,'Artefatos','Pipeline reprodutível, análise, painel Streamlit, fluxograma, relatório técnico, testes e slides.')
    card(s,6.73,2.03,5.7,3.74,'Aprendizado','Da definição do problema à avaliação crítica de classificadores, com dados reais e decisões documentadas.')
    # 17
    s=slide_base(prs,17,'Fontes e perguntas','Referências principais','Equipe completa')
    para(s,.85,1.96,11.7,'UCI Machine Learning Repository, dataset #296 (2014). DOI: 10.24432/C5230J',18)
    para(s,.85,2.78,11.7,'Strack et al. (2014). Impact of HbA1c Measurement on Hospital Readmission Rates.',18)
    para(s,.85,3.65,11.7,'Scikit-learn: StratifiedGroupKFold, GridSearchCV, métricas de classificação.',18)
    textbox(s,.85,5.38,11.5,.7,'Obrigado!  Perguntas?',30,True,TEAL)
    OUT.parent.mkdir(parents=True,exist_ok=True);prs.save(OUT)
    print('Slides criados:',OUT,'| contém métricas reais' if results else '| resultados pendentes')

if __name__=='__main__': main()
