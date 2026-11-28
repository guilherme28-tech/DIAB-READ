"""Reproduz EDA, selecao, validacao, Grid Search e teste final agrupado."""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
import json
import hashlib
import warnings
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from joblib import dump
from sklearn.base import clone
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score, balanced_accuracy_score, precision_score, recall_score, f1_score,
    confusion_matrix, classification_report, roc_auc_score, roc_curve,
)
from sklearn.model_selection import GroupShuffleSplit, StratifiedGroupKFold, GridSearchCV
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, FunctionTransformer, StandardScaler
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from src.config import (RAW_CSV, CLASSES, TARGET, FIGURE_DIR, MODEL_DIR,
                        REPORT_DIR, RESULT_JSON, AUDIT_JSON, UCI_URL, PROJECT_VERSION)
from src.data import load_raw, clean_data, feature_selection, save_json
from scripts.baixar_dados import _valid_csv


def preprocessing(numeric: list[str], categorical: list[str]) -> ColumnTransformer:
    num = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("log1p", FunctionTransformer(np.log1p, validate=False)),
        ("padronizacao", StandardScaler()),
    ])
    cat = Pipeline([
        ("imputer", SimpleImputer(strategy="constant", fill_value="Sem registro")),
        ("onehot", OneHotEncoder(handle_unknown="infrequent_if_exist", min_frequency=0.005)),
    ])
    return ColumnTransformer([("num",num,numeric),("cat",cat,categorical)],
                             remainder="drop", sparse_threshold=0.3)


def candidates(numeric: list[str], categorical: list[str], lightweight: bool=False,
               profile: str="original"):
    """Compara grids sem alterar o conjunto de teste. Perfil otimizado testa pesos não balanceados.

    O objetivo da busca deve ser escolhido na CV; nunca selecionar parâmetros pelo teste.
    """
    prep=preprocessing(numeric,categorical)
    if profile == "original":
        grids={
            "Regressao Logistica": {"modelo__C":[0.5,1.5],
                                    "modelo__class_weight":[None,"balanced"]},
            "Arvore de Decisao": {"modelo__max_depth":[8,14],
                                   "modelo__min_samples_leaf":[25,60],
                                   "modelo__class_weight":["balanced"]},
            "Floresta Aleatoria": {"modelo__max_depth":[13,None],
                                     "modelo__min_samples_leaf":[5,15],
                                     "modelo__class_weight":["balanced_subsample"]},
        }
    elif profile == "otimizado":
        # Em bases desbalanceadas, remover o peso pode aumentar acuracia,
        # mas geralmente reduz sensibilidade da classe rara. Ambas sao medidas.
        grids={
            "Regressao Logistica": {"modelo__C":[0.3,1.0,3.0],
                                    "modelo__class_weight":[None,"balanced"]},
            "Arvore de Decisao": {"modelo__max_depth":[8,16,None],
                                   "modelo__min_samples_leaf":[12,50],
                                   "modelo__class_weight":[None,"balanced"]},
            "Floresta Aleatoria": {"modelo__max_depth":[14,None],
                                     "modelo__min_samples_leaf":[3,12],
                                     "modelo__class_weight":[None,"balanced_subsample"]},
        }
    elif profile == "acuracia_focada":
        # Busca exploratoria de acuracia, mantendo tres classes e a divisao por paciente.
        # Os pesos de classe ficam desativados nesta rodada; acompanhe F1 e recall <30.
        grids = {
            "Regressao Logistica": {
                "modelo__C": [0.1, 1.0, 5.0, 15.0],
                "modelo__class_weight": [None],
            },
            "Arvore de Decisao": {
                "modelo__criterion": ["gini", "entropy"],
                "modelo__max_depth": [12, 20],
                "modelo__min_samples_leaf": [10, 35],
                "modelo__class_weight": [None],
            },
            "Floresta Aleatoria": {
                "modelo__max_depth": [16, None],
                "modelo__min_samples_leaf": [2, 8],
                "modelo__min_samples_split": [2, 10],
                "modelo__max_features": ["sqrt", 0.5],
                "modelo__class_weight": [None],
            },
        }
    else:
        raise ValueError('Perfil inválido: use original, otimizado ou acuracia_focada')
    models={
        "Regressao Logistica": LogisticRegression(max_iter=1400, random_state=42),
        "Arvore de Decisao": DecisionTreeClassifier(random_state=42),
        "Floresta Aleatoria": RandomForestClassifier(
            n_estimators=(90 if lightweight else (110 if profile in {"otimizado", "acuracia_focada"} else 140)),
            n_jobs=1,random_state=42),
    }
    if lightweight:
        grids={name:{k:[v[0]] for k,v in grid.items()} for name,grid in grids.items()}
    return {name:(Pipeline([("preparacao",clone(prep)), ("modelo",model)]),grids[name])
            for name,model in models.items()}


def strat_group_test_split(df: pd.DataFrame):
    splitter=GroupShuffleSplit(n_splits=1, test_size=0.20, random_state=42)
    a,b=next(splitter.split(df, df[TARGET], groups=df["patient_nbr"]))
    return df.iloc[a].copy(), df.iloc[b].copy()


def tuning_subset(train: pd.DataFrame, max_rows:int):
    if len(train) <= max_rows: return train
    fraction=max(0.02, min(1.0, max_rows/len(train)))
    split=GroupShuffleSplit(n_splits=1, train_size=fraction, random_state=18)
    idx,_=next(split.split(train,train[TARGET],groups=train["patient_nbr"]))
    return train.iloc[idx].copy()


def fairness_summary(test, predictions):
    """Auditoria descritiva; n pequenos omitidos; NAO prova equidade ou causalidade."""
    result={}
    for col in ["race", "gender"]:
        if col not in test: continue
        items=[]
        group=test[col].fillna("Desconhecido").astype(str)
        for label in group.value_counts().index:
            mask=(group == label).to_numpy()
            count=int(mask.sum())
            positives=int((test[TARGET].to_numpy()[mask]=="<30").sum())
            if count < 100 or positives < 10: continue
            sub_y=test[TARGET].to_numpy()[mask]; sub_pred=predictions[mask]
            early_recall=recall_score(sub_y=="<30", sub_pred=="<30", zero_division=0)
            items.append({"grupo":str(label),"n":count,"casos_readmissao_precoce":positives,
                          "sensibilidade_precoce":round(float(early_recall),4)})
        result[col]=items
    return result


def train(data_path: Path=RAW_CSV, tuning_max_rows:int=25000, quick:bool=False,
          profile:str="original", criterion:str="f1_macro", n_jobs:int=1):
    if criterion not in {"f1_macro", "acuracia"}:
        raise ValueError("Critério inválido; escolha f1_macro ou acuracia")
    if n_jobs == 0 or n_jobs < -1:
        raise ValueError("n_jobs deve ser -1 ou >= 1")
    if tuning_max_rows < 500:
        raise ValueError("Tamanho da amostra para Grid Search deve ser >= 500")
    if Path(data_path).resolve() == RAW_CSV.resolve() and not _valid_csv(Path(data_path)):
        raise ValueError('A base padrao esta incompleta ou nao corresponde ao CSV oficial UCI #296. Execute python -m scripts.baixar_dados.')
    raw=load_raw(data_path)
    csv_sha256=hashlib.sha256(Path(data_path).read_bytes()).hexdigest()
    clean,audit=clean_data(raw)
    if min(audit["classes_elegiveis"].values()) < 8:
        raise ValueError("Dados insuficientes por classe para validacao cruzada agrupada.")
    train_df,test_df=strat_group_test_split(clean)
    assert set(train_df.patient_nbr).isdisjoint(set(test_df.patient_nbr)), "Vazamento: paciente aparece em ambos os conjuntos."
    num,cat,decisions=feature_selection(train_df)
    cols=num+cat
    if not cols: raise ValueError("Nenhuma variavel selecionada")
    tune=tuning_subset(train_df,tuning_max_rows)
    model_candidates=candidates(num,cat,lightweight=quick,profile=profile)
    audit["versao_codigo"]=PROJECT_VERSION
    audit["dados_sha256"]=csv_sha256
    audit["variaveis_selecionadas"]=cols
    audit["variaveis_numericas"]=num
    audit["variaveis_categoricas"]=cat
    audit["decisoes_selecao"]=decisions
    audit["treino_registros"]=int(len(train_df))
    audit["teste_registros"]=int(len(test_df))
    audit["ajuste_hiperparametros_registros"]=int(len(tune))
    audit["classes_treino"]={c:int((train_df[TARGET]==c).sum()) for c in CLASSES}
    audit["classes_teste"]={c:int((test_df[TARGET]==c).sum()) for c in CLASSES}
    audit["classes_ajuste_hiperparametros"]={c:int((tune[TARGET]==c).sum()) for c in CLASSES}
    audit["pacientes_iguais_em_treino_e_teste"]=len(set(train_df.patient_nbr).intersection(set(test_df.patient_nbr)))
    save_json(audit,AUDIT_JSON)
    FIGURE_DIR.mkdir(parents=True,exist_ok=True)
    MODEL_DIR.mkdir(parents=True,exist_ok=True)
    # Arquiva os numeros anteriores para comparação; arquivos antigos deixam de ser
    # resultados 'ativos' e somente esta nova execucao pode alimentar o painel.
    prior=REPORT_DIR/"resultados.json"
    if prior.exists():
        from shutil import copy2
        archive=REPORT_DIR/"historico"
        archive.mkdir(parents=True,exist_ok=True)
        stamp=datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S_%f')
        copy2(prior,archive/f"resultados_anteriores_{stamp}.json")
        prior.unlink()
    summaries=[]; trained={}
    for label,(pipe,grid) in model_candidates.items():
        print(f"\n### {label} | Grid Search + StratifiedGroupKFold(3)",flush=True)
        cv=StratifiedGroupKFold(n_splits=3,shuffle=True,random_state=42)
        scoring={"f1_macro":"f1_macro", "acuracia":"accuracy"}
        search=GridSearchCV(pipe, grid, scoring=scoring,
                            cv=cv,refit=False,n_jobs=n_jobs,
                            error_score="raise",verbose=0)
        search.fit(tune[cols],tune[TARGET],groups=tune["patient_nbr"])
        # Escolha exclusivamente pelo desempenho na validacao cruzada.
        score_key="mean_test_" + criterion
        best_index=int(np.nanargmax(search.cv_results_[score_key]))
        best_params=search.cv_results_["params"][best_index]
        best_f1=float(search.cv_results_["mean_test_f1_macro"][best_index])
        best_accuracy=float(search.cv_results_["mean_test_acuracia"][best_index])
        model=clone(pipe).set_params(**best_params)
        model.fit(train_df[cols],train_df[TARGET])
        pred=model.predict(test_df[cols])
        proba=model.predict_proba(test_df[cols])
        order=list(model.classes_)
        roc=roc_auc_score(test_df[TARGET],proba,labels=order,multi_class="ovr",average="macro")
        report=classification_report(test_df[TARGET],pred,labels=CLASSES,output_dict=True,zero_division=0)
        matrix=confusion_matrix(test_df[TARGET],pred,labels=CLASSES)
        specificities={}
        for i, cls in enumerate(CLASSES):
            true_positive=int(matrix[i,i])
            false_positive=int(matrix[:,i].sum()-true_positive)
            true_negative=int(matrix.sum()-matrix[i,:].sum()-false_positive)
            specificities[cls]=round(true_negative/(true_negative+false_positive),5) if true_negative+false_positive else None
        shortname={"Regressao Logistica":"regressao_logistica","Arvore de Decisao":"arvore_decisao",
                   "Floresta Aleatoria":"floresta_aleatoria"}[label]
        disp=matrix
        fig,ax=plt.subplots(figsize=(6.2,5.1))
        im=ax.imshow(disp,cmap="Blues")
        ax.set_xticks(range(3),CLASSES);ax.set_yticks(range(3),CLASSES)
        ax.set_xlabel("Classe prevista");ax.set_ylabel("Classe verdadeira")
        ax.set_title(f"Matriz de confusao — {label}")
        for i in range(3):
            for j in range(3):
                ax.text(j,i,f"{matrix[i,j]:,}".replace(",","."),ha="center",va="center",
                        color="white" if matrix[i,j]>matrix.max()/2 else "black")
        fig.colorbar(im,ax=ax,shrink=0.85)
        fig.tight_layout()
        fig.savefig(FIGURE_DIR/f"matriz_{shortname}.png",dpi=165)
        plt.close(fig)
        trace={}
        for i,k in enumerate(order):
            fpr,tpr,_=roc_curve((test_df[TARGET]==k).astype(int),proba[:,i])
            # A cada ponto nao e preciso plotar todos os milhares de threshold na UI.
            step=max(1,len(fpr)//300)
            trace[k]={"fpr":np.round(fpr[::step],5).tolist(),"tpr":np.round(tpr[::step],5).tolist()}
        item={
            "modelo":label,"arquivo_modelo":f"models/{shortname}.joblib",
            "arquivo_matriz":f"reports/figures/matriz_{shortname}.png",
            "melhores_parametros":best_params,
            "f1_macro_cv":round(best_f1,5),
            "acuracia_cv":round(best_accuracy,5),
            "metrica_selecao_cv":criterion,
            "acuracia":round(float(accuracy_score(test_df[TARGET],pred)),5),
            "acuracia_balanceada":round(float(balanced_accuracy_score(test_df[TARGET],pred)),5),
            "precisao_macro":round(float(precision_score(test_df[TARGET],pred,average="macro",zero_division=0)),5),
            "sensibilidade_macro":round(float(recall_score(test_df[TARGET],pred,average="macro",zero_division=0)),5),
            "f1_macro":round(float(f1_score(test_df[TARGET],pred,average="macro",zero_division=0)),5),
            "especificidade_por_classe":specificities,
            "especificidade_macro":round(float(np.mean([v for v in specificities.values() if v is not None])),5),
            "auc_roc_ovr_macro":round(float(roc),5),
            "relatorio_por_classe":report,
            "matriz_confusao":matrix.tolist(),
            "curvas_roc_por_classe":trace,
            "auditoria_grupos":fairness_summary(test_df,pred),
        }
        model_path=MODEL_DIR/f"{shortname}.joblib"
        dump({"pipeline":model,"selected_columns":cols,"classes":order,
              "purpose":"Projeto academico; uso clinico nao validado"}, model_path)
        item["modelo_sha256"]=hashlib.sha256(model_path.read_bytes()).hexdigest()
        trained[label]=item
        summaries.append(item)
        print(f"{label}: CV acuracia={item['acuracia_cv']:.3f} | CV macro F1={item['f1_macro_cv']:.3f} | Teste acuracia={item['acuracia']:.3f} | Teste F1={item['f1_macro']:.3f}",flush=True)
    winner=max(summaries,key=lambda z:z["f1_macro_cv" if criterion=="f1_macro" else "acuracia_cv"])
    majority_class=train_df[TARGET].value_counts().idxmax()
    baseline_pred=np.full(len(test_df),majority_class)
    baseline={"classe_mais_frequente_no_treino":str(majority_class),
              "acuracia":round(float(accuracy_score(test_df[TARGET],baseline_pred)),5),
              "f1_macro":round(float(f1_score(test_df[TARGET],baseline_pred,average="macro",zero_division=0)),5),
              "sensibilidade_precoce":round(float(recall_score(test_df[TARGET]=="<30",baseline_pred=="<30",zero_division=0)),5)}
    results={
        "criado_em_utc":datetime.now(timezone.utc).isoformat(),
        "versao_codigo":PROJECT_VERSION, "dados_sha256":csv_sha256,
        "base":UCI_URL,"objetivo":"Classificacao multiclasse de readmissao hospitalar",
        "treinamento":{"registros":len(train_df),"teste_registros":len(test_df),
                       "amostra_grid_search":len(tune),"grupos":"patient_nbr",
                       "separacao":"GroupShuffleSplit 80/20 agrupado por paciente",
                       "cv":"StratifiedGroupKFold(n_splits=3) dentro do treino",
                       "metrica_selecao":criterion, "perfil_busca":profile, "n_jobs_grid_search":n_jobs,
                       "seed":42,
                       "origem_csv_oficial_verificada":Path(data_path).resolve() == RAW_CSV.resolve() and _valid_csv(Path(data_path)),
                       "modo":"rapido_exploratorio" if quick else "completo"},
        "classes":CLASSES,"modelos":summaries,"modelo_selecionado_por_cv":winner["modelo"],
        "baseline_classe_majoritaria":baseline,
        "nota":f"Melhor modelo definido por {criterion} na validacao cruzada, nao pelo teste. A classe <30 exige cuidado especial na interpretacao.",
        "restricao":"Demonstracao academica; dados historicos 1999-2008; nao e sistema clinico validado.",
    }
    save_json(results,RESULT_JSON)
    print("\nBaseline da classe mais frequente (acuracia no teste):", baseline["acuracia"])
    print("Arquivos salvos em reports/ e models/. Melhor por CV:",winner["modelo"], "| criterio:",criterion)
    return results


def main():
    parser=argparse.ArgumentParser(description="Treinar tres classificadores no dataset UCI #296")
    parser.add_argument("--csv",type=Path,default=RAW_CSV)
    parser.add_argument("--tuning-max-rows",type=int,default=25000,
                        help="Limita somente tamanho da amostra do Grid Search; treino final usa todo o conjunto de treino.")
    parser.add_argument("--quick",action="store_true",help="Grid simplificado para testar pipeline; nao usar como comparacao final.")
    parser.add_argument("--perfil",choices=["original","otimizado","acuracia_focada"],default="original",
                        help="Otimizado inclui pesos de classe None e uma busca de profundidades/folhas mais abrangente.")
    parser.add_argument("--criterio",choices=["f1_macro","acuracia"],default="f1_macro",
                        help="Metrica para escolher parametros e o modelo vencedor apenas por CV.")
    parser.add_argument("--n-jobs",type=int,default=1,
                        help="Paralelismo do Grid Search. Recomenda-se 2 para Windows (RAM >= 8GB).")
    args=parser.parse_args()
    train(args.csv,args.tuning_max_rows,args.quick,args.perfil,args.criterio,args.n_jobs)

if __name__ == "__main__": main()
