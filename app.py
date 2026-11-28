"""Exposicao extensionista: quatro etapas exigidas pelo docente."""
from __future__ import annotations
import json
from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from src.config import (RAW_CSV, RESULT_JSON, AUDIT_JSON, ROOT, CLASSES,
                        NUMERIC_COLUMNS, TARGET, UCI_URL, TEAM)
from src.data import load_raw, clean_data
from scripts.verificar_estado import valid_state

st.set_page_config(page_title="DIAB-READ | Big Data & IA",page_icon="🏥",layout="wide",
                   initial_sidebar_state="expanded")
st.markdown("""<style>
.stApp {background-color:#F8FAFD; color:#17233C;}
h1,h2,h3 {font-family:Inter,Arial,sans-serif; letter-spacing:-.035em;}
[data-testid="stSidebar"] {background:#EEF4FA;}
.hero{background:linear-gradient(122deg,#12264B 0%,#164E75 72%,#096C73 100%);
 color:white;padding:34px 32px;border-radius:19px;margin-bottom:20px;}
.hero small{letter-spacing:2px;text-transform:uppercase;color:#9CE7E6;font-weight:bold;}
.hero h1{color:white!important;font-size:clamp(2rem,3vw,3rem);margin:10px 0 8px;}
.hero p{color:#DAEBF5;line-height:1.6;max-width:780px;}
.stTabs [data-baseweb="tab"]{font-size:15px;font-weight:700;}
[data-testid="stMetric"]{background:white;border:1px solid #E4ECF3;border-radius:13px;padding:12px;}
.note{background:#ECF5FB;border-left:4px solid #2586BD;padding:13px 16px;border-radius:6px;}
</style>""",unsafe_allow_html=True)

@st.cache_data(show_spinner="Analisando os dados brutos...")
def load_dataset(file_modified_ns:int):
    raw=load_raw(RAW_CSV)
    return clean_data(raw)

@st.cache_data

def load_json(path:str, modified_ns: int | None):
    p=Path(path)
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None

with st.sidebar:
    st.markdown("### ◈ DIAB-READ")
    st.caption("Projeto de Tópicos em Big Data com Python")
    st.write("**Universidade:** Unifavip Wyden")
    st.write("**Professor:** Melquezedeque Lima")
    st.write("**Apresentação:** 30 de novembro de 2026")
    st.divider()
    st.info("Projeto didático baseado em dados históricos e públicos. Não oferece orientação ou diagnóstico médico.")
    st.markdown(f"[Base oficial UCI]({UCI_URL})")
    arquivo_diagrama = ROOT / "docs" / "fluxograma.drawio"
    if arquivo_diagrama.exists():
        st.download_button(
            "⬇️ Baixar diagrama editável (.drawio)",
            data=arquivo_diagrama.read_bytes(),
            file_name="fluxograma.drawio",
            mime="application/xml",
            key="download_diagrama_lateral",
            help="Depois abra o arquivo em app.diagrams.net: Arquivo > Abrir de > Dispositivo.",
        )
        st.caption("Para editar: abra o Draw.io e importe o arquivo baixado em Arquivo → Abrir de → Dispositivo.")
    st.markdown('### Apresentação ao público')
    st.caption('Navegue pelas quatro abas em ordem. A quarta contém métricas reais somente depois do treinamento validado.')
    st.caption('Relatório Word/PDF, slides e roteiro: pasta docs/')
    with st.expander("Equipe - 5 integrantes"):
        for name in TEAM: st.write("• " + name)

st.markdown("""<div class='hero'><small>Big Data • Ciência de Dados • Machine Learning</small>
<h1>Readmissão hospitalar de pacientes com diabetes</h1>
<p>Uma investigação sobre padrões de internação e readmissão a partir de dados públicos de 130 hospitais dos Estados Unidos (1999–2008).</p></div>""",unsafe_allow_html=True)

loaded=False
try:
    if RAW_CSV.exists():
        df,audit=load_dataset(RAW_CSV.stat().st_mtime_ns); loaded=True
    else: df,audit=None,None
except Exception as err:
    st.error(f"Falha ao ler a base: {err}");df,audit=None,None
verified = valid_state(require_full=False)
results = load_json(str(RESULT_JSON), RESULT_JSON.stat().st_mtime_ns if RESULT_JSON.exists() else None) if verified else None
audit_file = load_json(str(AUDIT_JSON), AUDIT_JSON.stat().st_mtime_ns if AUDIT_JSON.exists() else None) if verified else None
if RESULT_JSON.exists() and not verified:
    st.warning('Existem resultados antigos ou incompletos. Eles foram ocultados para evitar inconsistências. Execute `python -m scripts.treinar_modelos`.')

t1,t2,t3,t4=st.tabs(["01  Contexto", "02  Metodologia", "03  Análise dos dados", "04  Resultados dos modelos"])

with t1:
    st.header("O problema que investigamos")
    with st.expander("Integrantes do grupo"):
        for name in TEAM: st.write("• " + name)
    st.write("O retorno ao hospital após a alta é uma questão relevante para o planejamento da assistência. O projeto examina como características do encontro hospitalar se associam a três resultados de readmissão. A classificação é histórica e exploratória; não determina tratamento ou decisões clínicas.")
    ca,cb,cc,cd=st.columns(4)
    ca.metric("Registros brutos",f"{(audit['registros_brutos'] if audit else 101766):,}".replace(",","."))
    cb.metric("Colunas originais",f"{audit['atributos_brutos'] if audit else 50}")
    cc.metric("Atributos (UCI)","47")
    cd.metric("Classes", "3")
    st.subheader("O que será classificado?")
    st.markdown("- **`<30` — readmissão precoce:** retorno registrado em menos de 30 dias.\n- **`>30` — readmissão tardia:** retorno registrado depois de 30 dias.\n- **`NO` — nenhuma readmissão registrada:** ausência de retorno na base observada.")
    st.subheader("Fonte e justificativa")
    st.write("Base: **Diabetes 130-US Hospitals for Years 1999–2008**, UCI Machine Learning Repository, dataset 296. Cada linha representa um encontro de internação, não necessariamente um paciente único. Contém dados ausentes e variáveis categóricas a tratar, conforme as diretrizes do professor.")
    st.caption("CC BY 4.0 · Clore, Cios, DeShazo & Strack (2014) · DOI 10.24432/C5230J")
    if loaded:
        st.success(f"Dados disponíveis: {audit['registros_elegiveis']:,} encontros após os filtros metodológicos.".replace(",","."))
    else:
        st.warning("CSV oficial ainda não está em data/raw/. Execute `python -m scripts.baixar_dados` e depois `python -m scripts.treinar_modelos` no terminal. Você também pode colocar o ZIP da UCI em `data/raw/`.")

with t2:
    st.header("Metodologia reproduzível")
    flow=ROOT/"docs"/"fluxograma.svg"
    if flow.exists(): st.image(str(flow),use_container_width=True)
    arquivo_drawio = ROOT / "docs" / "fluxograma.drawio"
    if arquivo_drawio.exists():
        st.download_button(
            "⬇️ Baixar fluxograma editável",
            data=arquivo_drawio.read_bytes(),
            file_name="fluxograma.drawio",
            mime="application/xml",
            key="download_diagrama_metodologia",
        )
        st.caption("Edite em app.diagrams.net → Arquivo → Abrir de → Dispositivo → selecione fluxograma.drawio.")
    st.markdown("**Ordem correta:** base → auditoria e limpeza básica → separação por paciente → seleção de variáveis no treino → pré-processamento dentro da validação → modelos → Grid Search e validação cruzada → avaliação final no teste.")
    with st.expander("Como explicar o diagrama em linguagem simples"):
        st.markdown("""1. **Base bruta:** reunimos os registros históricos de internações de pessoas com diabetes.
2. **Auditoria:** verificamos dados ausentes, repetições e registros que não servem à comparação.
3. **Treino e teste:** separamos pacientes em dois grupos para avaliar o modelo com pessoas que ele não viu durante o treinamento.
4. **Seleção:** escolhemos as informações úteis e justificamos por que descartamos outras, usando apenas o treino.
5. **Preparação:** tratamos campos vazios e transformamos os dados para que os algoritmos consigam utilizá-los; os ajustes são aprendidos só no treino de cada divisão.
6. **Modelos:** comparamos Regressão Logística, Árvore de Decisão e Floresta Aleatória.
7. **Grid Search e validação cruzada:** testamos configurações e repetimos avaliações em três divisões, mantendo pacientes separados.
8. **Avaliação final:** medimos o desempenho em um conjunto de teste que ficou reservado até o final, observando F1-macro, AUROC e matriz de confusão.""")
    c1,c2=st.columns(2)
    with c1:
        st.subheader("Decisões metodológicas")
        st.markdown("""- `?` é ausente; `None` em testes significa exame não realizado.
- Pacientes são agrupados via `patient_nbr`; o identificador nunca é uma feature.
- Internações com alta para óbito ou hospice são excluídas, pois não têm oportunidade de readmissão comparável.
- Outliers clinicamente plausíveis não são apagados; contagens recebem `log1p` e padronização.
- Diagnósticos ICD-9 são agrupados por categoria e variáveis categóricas recebem One-Hot Encoding.
- Ausências são imputadas **dentro de cada fold**, evitando vazamento.
- Raça e gênero são analisados apenas agregadamente, não incluídos na previsão.""")
    with c2:
        st.subheader("Escolha e comparação")
        st.markdown("""- **Modelos:** Regressão Logística, Árvore de Decisão e Floresta Aleatória.
- **Separação:** treino e teste de 80/20 dos pacientes (`GroupShuffleSplit`).
- **CV:** `StratifiedGroupKFold` (3 divisões).
- **Otimização:** `GridSearchCV`, escolhendo por F1-macro (padrão) ou acurácia na validação cruzada. O perfil otimizado pesquisa alternativas sem balanceamento.
- **Métricas:** F1 macro, acurácia, acurácia balanceada, precisão, sensibilidade, AUC multiclasse One-vs-Rest e matriz de confusão.
- **Teste final:** conjunto não usado para escolher hiperparâmetros.""")
        st.caption("Para rapidez, o Grid Search pode usar uma amostra do treino (25 mil linhas por padrão); o ajuste final usa todo o treino.")
    if audit_file:
        st.subheader("Variáveis selecionadas e descartadas (calculadas apenas no treino)")
        decisions=pd.DataFrame(audit_file["decisoes_selecao"])
        status=st.selectbox("Filtrar por status",["Todas",*sorted(decisions["status"].unique())])
        if status!="Todas": decisions=decisions[decisions["status"]==status]
        st.dataframe(decisions,hide_index=True,use_container_width=True)
        st.caption("Total de variáveis incluídas: "+str(len(audit_file["variaveis_selecionadas"])))
        st.download_button('Baixar auditoria da seleção (CSV)',
            pd.DataFrame(audit_file['decisoes_selecao']).to_csv(index=False).encode('utf-8-sig'),
            file_name='selecao_atributos.csv', mime='text/csv')
    else:
        st.info("Após o treinamento, este espaço exibe a auditoria real e o motivo registrado para cada exclusão.")

with t3:
    st.header("Análise exploratória e relação com o alvo")
    if not loaded:
        st.info("Baixe os dados oficiais para habilitar todos os gráficos de análise, inclusive as relações de cada atributo com `readmitted`.")
    else:
        left,right=st.columns([1.1,1])
        classes=pd.DataFrame({"Classe":CLASSES,"Quantidade":[int((df[TARGET]==c).sum()) for c in CLASSES]})
        with left:
            fig=px.bar(classes,x="Classe",y="Quantidade",color="Classe",text="Quantidade",
                       title="Distribuição das classes após critérios de elegibilidade",
                       category_orders={"Classe":CLASSES},color_discrete_sequence=["#E68843","#1F96AB","#2758A5"])
            fig.update_layout(showlegend=False)
            st.plotly_chart(fig,use_container_width=True)
        with right:
            missing=(df.isna().mean()*100).sort_values(ascending=False).head(12).reset_index()
            missing.columns=["Variável","Ausência (%)"]
            fig=px.bar(missing,y="Variável",x="Ausência (%)",orientation="h",title="12 variáveis com maior percentual de ausência",color_discrete_sequence=["#2987B5"])
            fig.update_layout(yaxis={"categoryorder":"total ascending"})
            st.plotly_chart(fig,use_container_width=True)
        m1,m2,m3=st.columns(3)
        m1.metric("Encontros elegíveis",f"{len(df):,}".replace(",","."))
        m2.metric("Pacientes distintos",f"{df.patient_nbr.nunique():,}".replace(",","."))
        m3.metric("Excluídos (óbito/hospice)",str(audit["altas_obito_hospice_descartadas"]))
        st.divider()
        st.subheader("Explore qualquer variável em relação a `readmitted`")
        attrs=[c for c in df.columns if c not in {"encounter_id","patient_nbr",TARGET}]
        chosen=st.selectbox("Escolha uma variável",attrs,index=attrs.index("number_inpatient") if "number_inpatient" in attrs else 0)
        sub=df[[chosen,TARGET]].copy()
        if chosen in NUMERIC_COLUMNS:
            fig=px.box(sub,x=TARGET,y=chosen,color=TARGET,points=False,
                       category_orders={TARGET:CLASSES},title=f"{chosen} por classe de readmissão",
                       color_discrete_sequence=["#E68843","#1F96AB","#2758A5"])
            fig.update_layout(showlegend=False)
        else:
            sub[chosen]=sub[chosen].fillna("Ausente").astype(str)
            common=sub[chosen].value_counts().head(14).index
            sub.loc[~sub[chosen].isin(common),chosen]="Outras categorias"
            grp=pd.crosstab(sub[chosen],sub[TARGET],normalize="index").reindex(columns=CLASSES,fill_value=0)
            grouped=grp.mul(100).reset_index().melt(id_vars=chosen,var_name="Classe",value_name="Percentual")
            fig=px.bar(grouped,x=chosen,y="Percentual",color="Classe",barmode="stack",
                       category_orders={"Classe":CLASSES},title=f"Proporção de readmissão por {chosen} (%)",
                       color_discrete_sequence=["#E68843","#1F96AB","#2758A5"])
            fig.update_layout(xaxis_tickangle=-25)
        st.plotly_chart(fig,use_container_width=True)
        st.caption("Associações visuais são descritivas, não demonstram causalidade. Variáveis ausentes aparecem como categoria apenas nos gráficos.")
        with st.expander("Auditoria dos outliers (critério IQR, sem exclusão automática)"):
            table=pd.DataFrame([{"Variável":k,"Número identificado":v} for k,v in audit["outliers_iqr_por_atributo"].items()])
            st.dataframe(table,hide_index=True,use_container_width=True)

with t4:
    st.header("Comparação de desempenho dos modelos")
    if not results:
        st.info("Ainda não existem resultados de treinamento com os dados reais. Execute `python -m scripts.treinar_modelos` e atualize a documentação. Nenhuma métrica foi inventada.")
    else:
        if results.get("treinamento",{}).get("modo") == "rapido_exploratorio":
            st.warning("Resultados do modo rápido: apenas teste de funcionamento. Para apresentação final, execute o treinamento completo.")
        criterio=results.get('treinamento',{}).get('metrica_selecao','f1_macro')
        criterio_pt='acurácia' if criterio=='acuracia' else 'F1-macro'
        st.success(f"Melhor modelo **selecionado por {criterio_pt} na validação cruzada**, antes de consultar o teste: " + results["modelo_selecionado_por_cv"])
        baseline=results.get('baseline_classe_majoritaria',{})
        if baseline:
            st.info(f"Referência ingênua: sempre prever '{baseline['classe_mais_frequente_no_treino']}' geraria {baseline['acuracia']:.1%} de acurácia e {baseline['f1_macro']:.3f} de F1-macro. Compare também a sensibilidade da classe <30.")
        st.caption('Treinamento concluído em: '+results.get('criado_em_utc','não informado') +
                   ' | Modo: ' + results.get('treinamento',{}).get('modo','não informado'))
        models=results["modelos"]
        columns=["modelo","f1_macro_cv","acuracia_cv","f1_macro","acuracia","acuracia_balanceada","precisao_macro","sensibilidade_macro","especificidade_macro","auc_roc_ovr_macro"]
        tbl=pd.DataFrame(models)[columns].rename(columns={
            "modelo":"Modelo","f1_macro_cv":"F1 macro CV","acuracia_cv":"Acurácia CV","f1_macro":"F1 macro teste",
            "acuracia":"Acurácia","acuracia_balanceada":"Acurácia balanceada",
            "precisao_macro":"Precisão macro","sensibilidade_macro":"Sensibilidade macro",
            "especificidade_macro":"Especificidade macro",
            "auc_roc_ovr_macro":"AUROC OvR macro"})
        st.dataframe(tbl,hide_index=True,use_container_width=True,column_config={k:st.column_config.NumberColumn(format="%.3f") for k in tbl.columns if k!="Modelo"})
        comp=pd.DataFrame(models)[["modelo","f1_macro_cv","f1_macro","acuracia_cv","acuracia"]].melt(id_vars="modelo",var_name="Métrica",value_name="Valor")
        st.plotly_chart(px.bar(comp,x="modelo",y="Valor",color="Métrica",barmode="group",
                               title="Acurácia e F1-macro: validação cruzada e teste"),use_container_width=True)
        chosen=st.selectbox("Inspecionar modelo",[m["modelo"] for m in models])
        record=next(x for x in models if x["modelo"]==chosen)
        a,b=st.columns(2)
        with a:
            path=ROOT/record["arquivo_matriz"]
            if path.exists():st.image(str(path),caption="Matriz de confusão (classes reais nas linhas)",use_container_width=True)
        with b:
            curves=go.Figure()
            for c in CLASSES:
                points=record["curvas_roc_por_classe"][c]
                curves.add_trace(go.Scatter(x=points["fpr"],y=points["tpr"],mode="lines",name=c))
            curves.add_trace(go.Scatter(x=[0,1],y=[0,1],mode="lines",line={"dash":"dash","color":"gray"},name="Aleatório"))
            curves.update_layout(title="Curvas ROC: um contra os demais",xaxis_title="Falsos positivos",yaxis_title="Verdadeiros positivos",height=420)
            st.plotly_chart(curves,use_container_width=True)
        perf=pd.DataFrame(record["relatorio_por_classe"]).T.loc[CLASSES][["precision","recall","f1-score","support"]]
        st.subheader("Desempenho separado por classe")
        perf['especificidade'] = [record.get('especificidade_por_classe',{}).get(c, None) for c in CLASSES]
        st.dataframe(perf,use_container_width=True)
        st.write("**Melhores hiperparâmetros:**",record["melhores_parametros"])
        with st.expander("Auditoria exploratória por grupos demográficos"):
            st.caption("Diferenças de sensibilidade podem refletir dados históricos e confusão. Não representam julgamento sobre grupos nem validação clínica.")
            for col,rows in record["auditoria_grupos"].items():
                st.markdown(f"**{col}**")
                if rows: st.dataframe(pd.DataFrame(rows),hide_index=True,use_container_width=True)
        st.caption("Modelos históricos de pesquisa; não usar para prever a situação de pacientes reais ou para tomada de decisões médicas.")

st.divider()
st.caption("Fonte: UCI ML Repository, #296 (CC BY 4.0) · Projeto acadêmico extensionista · 2026")
