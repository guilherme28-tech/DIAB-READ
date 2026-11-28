"""Relatorio cientifico em Word: nunca preenche resultados nao calculados."""
from __future__ import annotations
import json
from pathlib import Path
from datetime import date
from docx import Document
from docx.shared import Inches, Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from src.config import ROOT, UCI_URL, RESULT_JSON, AUDIT_JSON, TEAM
from scripts.verificar_estado import valid_state

P=ROOT/'docs'/'Relatorio_Tecnico.docx'
NAVY=RGBColor(20,40,72);TEAL=RGBColor(0,109,128);GRAY=RGBColor(75,91,112)


def fmt_int(x):return f"{x:,}".replace(",",".")
def pct(v):return f"{v*100:.2f}%".replace(".",",")
def pagebreak(doc): doc.add_page_break()

def shade(cell, fill):
    tcPr=cell._tc.get_or_add_tcPr()
    shd=OxmlElement('w:shd'); shd.set(qn('w:fill'),fill);tcPr.append(shd)

def table(doc, headers, rows, widths=None):
    t=doc.add_table(rows=1, cols=len(headers));t.alignment=WD_TABLE_ALIGNMENT.CENTER
    t.style='Table Grid'
    for i,h in enumerate(headers):
        c=t.rows[0].cells[i];c.text=str(h);shade(c,'173454')
        for p in c.paragraphs:
            for run in p.runs:run.font.bold=True;run.font.color.rgb=RGBColor(255,255,255);run.font.size=Pt(9)
    for idx,row in enumerate(rows):
        cels=t.add_row().cells
        for i,val in enumerate(row):
            cels[i].text=str(val)
            if idx%2==0:shade(cels[i],'F1F6FA')
            cels[i].vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
            for para in cels[i].paragraphs:
                para.paragraph_format.space_after=Pt(3)
                for run in para.runs:run.font.size=Pt(9)
    if widths:
        for row in t.rows:
            for c,w in zip(row.cells,widths): c.width=Cm(w)
    doc.add_paragraph()
    return t


def make():
    verified = valid_state(require_full=False)
    if RESULT_JSON.exists() and not verified:
        raise RuntimeError('Resultados inconsistentes ou antigos. Execute python -m scripts.treinar_modelos antes de gerar os documentos.')
    results=json.loads(RESULT_JSON.read_text(encoding='utf-8')) if verified and RESULT_JSON.exists() else None
    audit=json.loads(AUDIT_JSON.read_text(encoding='utf-8')) if verified and AUDIT_JSON.exists() else None
    doc=Document()
    sec=doc.sections[0];sec.top_margin=Cm(2.2);sec.bottom_margin=Cm(2.0)
    sec.left_margin=Cm(2.5);sec.right_margin=Cm(2.5)
    styles=doc.styles
    normal=styles['Normal'];normal.font.name='Aptos';normal.font.size=Pt(10.5)
    normal.font.color.rgb=NAVY
    normal.paragraph_format.space_after=Pt(7)
    normal.paragraph_format.line_spacing=1.17
    for name,size,space in [('Title',24,14),('Heading 1',15,14),('Heading 2',12,10)]:
        st=styles[name];st.font.name='Aptos Display';st.font.size=Pt(size);st.font.bold=True;st.font.color.rgb=NAVY
        st.paragraph_format.space_before=Pt(space)
        st.paragraph_format.space_after=Pt(6)
    if 'Sutil' not in styles:
        style=styles.add_style('Sutil', WD_STYLE_TYPE.PARAGRAPH)
        style.font.size=Pt(9);style.font.color.rgb=GRAY
    header=sec.header.paragraphs[0];header.alignment=WD_ALIGN_PARAGRAPH.RIGHT
    run=header.add_run('WYD6399  |  TÓPICOS EM BIG DATA COM PYTHON')
    run.font.size=Pt(8);run.font.bold=True;run.font.color.rgb=TEAL
    footer=sec.footer.paragraphs[0];footer.alignment=WD_ALIGN_PARAGRAPH.CENTER
    footer.add_run('UNIFAVIP WYDEN  •  PROJETO ACADÊMICO  •  2026').font.size=Pt(8)

    # Capa
    doc.add_paragraph('PESQUISA APLICADA  /  MACHINE LEARNING',style='Subtitle')
    title=doc.add_paragraph(style='Title')
    title.alignment=WD_ALIGN_PARAGRAPH.LEFT
    title.add_run('Classificação da Readmissão\nHospitalar em Pacientes\ncom Diabetes')
    p=doc.add_paragraph('Um estudo multiclasse utilizando a base pública UCI Diabetes 130-US Hospitals (1999–2008)')
    p.style='Subtitle'
    doc.add_paragraph()
    info=doc.add_table(rows=0, cols=2)
    for a,b in [('Disciplina','WYD6399 — Tópicos em Big Data em Python'),
                ('Docente','Prof. Mestre Melquezedeque Lima'),
                ('Instituição','Unifavip Wyden'),
                ('Integrantes', '\n'.join(TEAM)),
                ('Apresentação','30 de novembro de 2026'),
                ('Situação dos resultados','RESULTADOS EXPERIMENTAIS INCLUÍDOS' if results else 'PENDENTES — executar treinamento sobre o CSV original')]:
        row=info.add_row().cells
        row[0].text=a;row[1].text=b
        for run in row[0].paragraphs[0].runs:run.font.bold=True;run.font.color.rgb=TEAL
    doc.add_paragraph('\nCaruaru — Pernambuco\nNovembro de 2026',style='Sutil')
    pagebreak(doc)

    doc.add_heading('Resumo',level=1)
    doc.add_paragraph('Este projeto apresenta uma abordagem de aprendizado de máquina supervisionado para analisar a readmissão hospitalar de pacientes com diabetes a partir de dados públicos da UCI Machine Learning Repository. O conjunto original possui 101.766 encontros hospitalares, 50 colunas e três classes de readmissão. A metodologia contempla auditoria de dados ausentes e valores extremos, seleção justificada de variáveis, engenharia de atributos, imputação, codificação, separação dos pacientes por grupos, validação cruzada e busca de hiperparâmetros. A interface extensionista foi organizada em quatro seções para divulgar o problema, a metodologia, os gráficos exploratórios e a avaliação dos classificadores.')
    if results and results.get('treinamento',{}).get('modo')=='rapido_exploratorio':
        doc.add_paragraph('AVISO: resultados gerados com Grid Search abreviado, apenas para verificação de infraestrutura; não são a comparação final exigida. Para o relatório definitivo, execute python -m scripts.treinar_modelos (sem --quick).')
    if results:
        doc.add_paragraph('Foram executados três modelos, sendo selecionado por '+('acurácia' if results.get('treinamento',{}).get('metrica_selecao')=='acuracia' else 'F1-macro')+' na validação cruzada o modelo '+results['modelo_selecionado_por_cv']+'. A seção de Resultados apresenta as métricas efetivamente obtidas.')
    else:
        doc.add_paragraph('Nesta versão do documento, os resultados numéricos permanecem pendentes: a planilha de apoio não contém as linhas do dataset e o treinamento deve ser executado após baixar o CSV original.')
    doc.add_paragraph('Palavras-chave: diabetes; readmissão hospitalar; classificação multiclasse; ciência de dados; validação cruzada.',style='Sutil')

    doc.add_heading('1. Introdução',level=1)
    doc.add_paragraph('Readmissões hospitalares são relevantes para discutir qualidade da assistência, acompanhamento após alta e utilização de recursos. O conjunto Diabetes 130-US Hospitals for Years 1999–2008 reúne encontros hospitalares de pacientes com diabetes de 130 hospitais e redes de saúde norte-americanas, distribuídos entre 1999 e 2008 (UCI, 2014). O artigo de Strack et al. (2014) discute a relação entre mensuração de HbA1c e readmissão; nosso trabalho usa a base pública em outra tarefa: classificação em três resultados.')
    doc.add_paragraph('Problema: a partir das características registradas para uma internação, distinguir casos com retorno documentado em menos de 30 dias (<30), retorno após 30 dias (>30) ou nenhum retorno registrado (NO). Os resultados não constituem previsão clínica validada: dados históricos possuem lacunas, desbalanceamento e limitações de generalização.')
    doc.add_paragraph('Objetivo geral: implementar e avaliar um fluxo reproduzível de classificação supervisionada, comparando técnicas de aprendizado de máquina e comunicando as descobertas por interface interativa acessível ao público.')
    doc.add_paragraph('Objetivos específicos: (i) auditar dados brutos; (ii) analisar a relação de cada variável com o alvo; (iii) justificar seleção e pré-processamento; (iv) comparar classificadores por Grid Search com validação cruzada agrupada por paciente; (v) apresentar matrizes de confusão, curvas ROC e métricas por classe.')

    doc.add_heading('2. Metodologia',level=1)
    doc.add_heading('2.1. Base, fonte e estrutura',level=2)
    doc.add_paragraph('O conjunto original foi identificado na planilha de apoio “projeto_diabetes_readmissao-TopBigData.xlsx”, com o resumo do projeto e o dicionário das 50 colunas. Sua origem oficial é a UCI Machine Learning Repository, dataset 296, disponibilizado sob licença CC BY 4.0. O arquivo CSV não estava incorporado à planilha. Os dados são brutos, não uma versão já tratada para o projeto.')
    table(doc,['Propriedade','Descrição'],[
        ('Registros originais','101.766 encontros hospitalares'),
        ('Colunas originais','50, incluindo dois identificadores e uma variável-alvo'),
        ('Preditores descritos pela UCI','47 variáveis, categóricas e numéricas'),
        ('Unidade de observação','Encontro de internação; um paciente pode aparecer mais de uma vez'),
        ('Período e abrangência','1999–2008, 130 hospitais e redes de saúde dos EUA'),
        ('Target','readmitted: <30, >30 e NO'),
    ],[4,12])
    doc.add_heading('2.2. Análise, elegibilidade e seleção',level=2)
    doc.add_paragraph('A auditoria calcula distribuição das classes, valores ausentes, duplicidade de encontros e outliers numéricos usando o intervalo interquartil (IQR). Ausência explícita “?” é convertida para valor ausente. A categoria textual “None” em variáveis de exame é mantida quando significa exame não realizado. Outliers não são apagados automaticamente, pois frequências elevadas de serviços de saúde podem ser clinicamente plausíveis.')
    doc.add_paragraph('Foram definidos, antes de avaliar o teste, critérios para descartar altas com óbito ou hospice (códigos 11, 13, 14, 19, 20, 21), já que a oportunidade de readmissão nesses casos não é comparável. Internações repetidas de um paciente são preservadas. Identificadores não são usados como preditores; raça e gênero são mantidos apenas para descrição e auditoria por grupos. “weight” é descartado por indisponibilidade excessiva e “payer_code” por potencial atuação como indicador indireto socioeconômico. Os códigos ICD-9 são agrupados em grandes categorias. Na porção de treinamento, colunas constantes ou com pelo menos 90% de ausências são removidas e o motivo é registrado.')
    doc.add_heading('2.3. Preparação e treinamento',level=2)
    doc.add_paragraph('As variáveis numéricas recebem imputação pela mediana, transformação log1p e padronização. As categóricas recebem imputação de categoria e codificação One-Hot. Essas operações são realizadas por Pipeline dentro de cada dobra de validação, sem aprender parâmetros sobre o conjunto de teste. Os registros são particionados por paciente via GroupShuffleSplit (aproximadamente 80% para treino e 20% para teste). A validação utiliza três dobras de StratifiedGroupKFold. As combinações de parâmetros são examinadas com GridSearchCV; a métrica principal de seleção é F1 macro, adequada a um problema com classes desbalanceadas. O modelo escolhido é ajustado no treino completo e avaliado uma única vez no teste reservado.')
    table(doc,['Modelo','Hiperparâmetros pesquisados','Razão da comparação'],[
        ('Regressão Logística','C, pesos de classe (None/balanced)','Referência linear e regularização'),
        ('Árvore de Decisão','Profundidade, folhas mínimas e pesos de classe','Captura regras e não linearidades'),
        ('Floresta Aleatória','Profundidade, folhas mínimas e pesos de classe','Conjunto de árvores para reduzir variância'),
    ],[4,7,5])
    doc.add_heading('2.4. Fluxograma autoral',level=2)
    png=ROOT/'docs'/'fluxograma.png'
    if png.exists():
        doc.add_picture(str(png),width=Inches(6.35))
        caption=doc.add_paragraph('Figura 1 — Esquema do fluxo metodológico (arquivo editável: fluxograma.drawio).',style='Sutil')
        caption.alignment=WD_ALIGN_PARAGRAPH.CENTER
    else:
        doc.add_paragraph('Consultar docs/fluxograma.svg e docs/fluxograma.drawio.')
    doc.add_heading('2.5. Métricas e avaliação',level=2)
    doc.add_paragraph('A comparação apresenta acurácia, acurácia balanceada, precisão macro, sensibilidade macro, F1 macro, AUROC multiclasse One-vs-Rest e matriz de confusão. É dada atenção às métricas específicas da classe <30. A seleção do melhor modelo é definida pela validação cruzada, evitando selecionar modelos com base no teste reservado.')

    doc.add_heading('3. Resultados e análise',level=1)
    if audit:
        doc.add_heading('3.1. Auditoria de qualidade',level=2)
        table(doc,['Indicador','Valor observado'],[
            ('Encontros originais',fmt_int(audit['registros_brutos'])),
            ('Pacientes distintos originais',fmt_int(audit['pacientes_unicos_brutos'])),
            ('Duplicatas de encontro removidas',fmt_int(audit['duplicatas_encounter_id_descartadas'])),
            ('Altas para óbito/hospice removidas',fmt_int(audit['altas_obito_hospice_descartadas'])),
            ('Encontros elegíveis',fmt_int(audit['registros_elegiveis'])),
            ('Pacientes distintos elegíveis',fmt_int(audit['pacientes_unicos_elegiveis'])),
        ])
        doc.add_paragraph('Distribuição de classes após o tratamento: '+', '.join(f'{c}: {fmt_int(n)}' for c,n in audit['classes_elegiveis'].items())+'.')
        doc.add_paragraph('Quantidade de variáveis utilizadas: '+str(len(audit['variaveis_selecionadas']))+'. Seleção detalhada em reports/auditoria_dados.json.')
        most=sorted(audit['percentual_ausencias_brutas'].items(),key=lambda item:item[1],reverse=True)[:5]
        doc.add_paragraph('Cinco maiores taxas de ausência na base original: '+', '.join(f'{k} ({v:.2f}%)' for k,v in most)+'.')
    else:
        doc.add_paragraph('A planilha de referência confirma o número original de 101.766 encontros e 50 colunas. O levantamento efetivo de quantidades excluídas, distribuição de classes, ausências e outliers será preenchido automaticamente após execução do script de treinamento com o CSV da UCI.')
    if results and results.get('baseline_classe_majoritaria'):
        base=results['baseline_classe_majoritaria']
        doc.add_paragraph('Referência (classe majoritária): prever sempre "'+base['classe_mais_frequente_no_treino']+'" teria acurácia de '+pct(base['acuracia'])+' e F1-macro de '+pct(base['f1_macro'])+' no conjunto de teste. Esse modelo trivial não identifica readmissões precoces.')
    doc.add_heading('3.2. Comparação de classificadores',level=2)
    if results:
        rows=[]
        for m in results['modelos']:
            rows.append((m['modelo'],pct(m['f1_macro_cv']),pct(m['f1_macro']),pct(m['acuracia']),pct(m['auc_roc_ovr_macro'])))
        table(doc,['Modelo','F1 macro CV','F1 macro teste','Acurácia','AUROC macro'],rows)
        doc.add_paragraph('Melhor modelo por '+('acurácia' if results.get('treinamento',{}).get('metrica_selecao')=='acuracia' else 'F1-macro')+' na validação cruzada: '+results['modelo_selecionado_por_cv']+'. Essa escolha não foi baseada no resultado do conjunto de teste.')
        for m in results['modelos']:
            doc.add_heading(m['modelo'],level=2)
            doc.add_paragraph('Melhores hiperparâmetros: '+str(m['melhores_parametros']))
            table(doc,['Classe','Precisão','Sensibilidade','Especificidade','F1','Suporte'],[
                (c,pct(m['relatorio_por_classe'][c]['precision']),pct(m['relatorio_por_classe'][c]['recall']),
                 pct(m.get('especificidade_por_classe',{}).get(c,0)),pct(m['relatorio_por_classe'][c]['f1-score']),int(m['relatorio_por_classe'][c]['support']))
                for c in ['<30','>30','NO']
            ])
            path=ROOT/m['arquivo_matriz']
            if path.exists():doc.add_picture(str(path),width=Inches(4.3))
    else:
        table(doc,['Modelo','F1 macro CV','F1 macro teste','AUROC macro'],[
            ('Regressão Logística','A calcular','A calcular','A calcular'),
            ('Árvore de Decisão','A calcular','A calcular','A calcular'),
            ('Floresta Aleatória','A calcular','A calcular','A calcular'),
        ])
        p=doc.add_paragraph('Os resultados ainda não foram calculados neste ambiente. Não devem ser substituídos por valores de estudos terceiros nem por dados sintéticos. Para concluir o relatório: `python -m scripts.baixar_dados`, `python -m scripts.treinar_modelos` e `python -m scripts.gerar_relatorio`.')
        for run in p.runs:run.font.color.rgb=RGBColor(165,69,37)
    doc.add_heading('4. Discussão e limitações',level=1)
    doc.add_paragraph('A abordagem evidencia a importância de compreender a fonte antes da modelagem. A separação por paciente protege a avaliação contra memorização da mesma pessoa entre treino e teste. A seleção de variáveis é explicitamente justificada e o processamento integrado ao pipeline. As classes podem ser desbalanceadas e a classe de readmissão precoce exige exame específico de sensibilidade e F1. O conjunto original é histórico e registra apenas os eventos presentes nas redes observadas. Não foi realizada validação externa, temporal ou de utilidade clínica. Qualquer associação observada não deve ser interpretada como causal.')
    doc.add_heading('5. Conclusão',level=1)
    if results:
        doc.add_paragraph('Foi implantado um fluxo reprodutível de preparação, modelagem, otimização e comparação de classificadores com resultados reais de teste. A interface exibe as etapas e apoia a socialização dos resultados ao público. A avaliação deve ser interpretada dentro das restrições da população histórica estudada.')
    else:
        doc.add_paragraph('O projeto apresenta uma estrutura reproduzível de coleta, preparação, classificação e divulgação científica. A conclusão quantitativa será formulada somente após a execução dos modelos sobre a base pública original. A interface e o código foram preparados para atualizar os resultados sem substituí-los manualmente.')
    doc.add_heading('6. Referências',level=1)
    for ref in [
        'CLORE, J.; CIOS, K.; DESHAZO, J.; STRACK, B. Diabetes 130-US Hospitals for Years 1999–2008. UCI Machine Learning Repository, 2014. DOI: 10.24432/C5230J. '+UCI_URL,
        'STRACK, B.; DESHAZO, J. P.; GENNINGS, C.; et al. Impact of HbA1c Measurement on Hospital Readmission Rates: Analysis of 70,000 Clinical Database Patient Records. BioMed Research International, 2014, 781670. https://doi.org/10.1155/2014/781670',
        'SCIKIT-LEARN. StratifiedGroupKFold: documentação. https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.StratifiedGroupKFold.html',
        'SCIKIT-LEARN. GridSearchCV: documentação. https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.GridSearchCV.html',
        'LIMA, Melquezedeque. Diretriz para o desenvolvimento do projeto da disciplina WYD6399 — Tópicos em Big Data em Python. Material fornecido pelo professor, 2026.',
        'EQUIPE DO PROJETO. Projeto: Readmissão Hospitalar em Pacientes com Diabetes. Planilha de apoio, 2026.',
    ]:doc.add_paragraph(ref)
    doc.save(P)
    from scripts.gerar_pdf import make as make_pdf
    make_pdf()
    print('Relatorio Word e PDF atualizados:',P,'(resultados reais presentes)' if results else '(metricas pendentes)')

if __name__ == '__main__':make()
