"""Leitura, auditoria, engenharia de atributos e selecao de features."""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np
import pandas as pd
from .config import (RAW_CSV, TARGET, CLASSES, INELIGIBLE_DISCHARGE_IDS,
                     NUMERIC_COLUMNS, CATEGORICAL_COLUMNS, EXCLUSIONS)


def group_icd9(code: object) -> str:
    """Agrupa ICD-9 em grandes sistemas; mapeamento analitico, nao diagnostico."""
    if pd.isna(code) or str(code).strip() in {"", "?", "None"}:
        return "Desconhecido"
    s = str(code).strip().upper()
    if s.startswith("V"): return "Fatores de saude (V)"
    if s.startswith("E"): return "Causas externas (E)"
    try:
        v = float(s)
    except ValueError:
        return "Outro/Desconhecido"
    bands = [
        (1,139,"Infecciosas"), (140,239,"Neoplasias"), (240,279,"Endocrinas/metabolicas"),
        (280,289,"Sangue"), (290,319,"Mentais"), (320,389,"Sistema nervoso/sentidos"),
        (390,459,"Circulatorias"), (460,519,"Respiratorias"), (520,579,"Digestivas"),
        (580,629,"Geniturinarias"), (630,679,"Gravidez/parto"), (680,709,"Pele"),
        (710,739,"Musculoesqueleticas"), (740,759,"Congenitas"), (760,779,"Perinatais"),
        (780,799,"Sintomas/sinais"), (800,999,"Lesoes/intoxicacoes"),
    ]
    for lo,hi,label in bands:
        if lo <= v <= hi: return label
    return "Outro/Desconhecido"


def load_raw(path: Path | str = RAW_CSV) -> pd.DataFrame:
    """Mantem 'None' (exame nao realizado) como categoria legitima, mas '?' como NA."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Base bruta nao encontrada: {path}. Execute python -m scripts.baixar_dados")
    df = pd.read_csv(path, low_memory=False, keep_default_na=False, na_values=["?", ""])
    required = {"encounter_id", "patient_nbr", "discharge_disposition_id", TARGET, *NUMERIC_COLUMNS}
    missing = sorted(required.difference(df.columns))
    if missing:
        raise ValueError(f"CSV nao corresponde a base UCI #296. Colunas ausentes: {missing}")
    classes = set(df[TARGET].dropna().unique())
    if not classes.issubset(set(CLASSES)) or len(classes) < 2:
        raise ValueError(f"Classes inesperadas em {TARGET}: {classes}")
    return df


def clean_data(raw: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    df = raw.copy()
    missing_before = df.isna().sum().sort_values(ascending=False).to_dict()
    duplicate_encounters = int(df.duplicated(subset="encounter_id").sum())
    df = df.drop_duplicates(subset="encounter_id", keep="first").copy()
    disposition = pd.to_numeric(df["discharge_disposition_id"], errors="coerce")
    excluded = int(disposition.isin(INELIGIBLE_DISCHARGE_IDS).sum())
    df = df.loc[~disposition.isin(INELIGIBLE_DISCHARGE_IDS)].copy()
    # Conserva o evento hospitalar repetido, mas nunca repete paciente em teste/treino.
    for c in NUMERIC_COLUMNS:
        df[c] = pd.to_numeric(df[c], errors="coerce")
        df.loc[df[c] < 0, c] = np.nan  # invalidos; nao eliminar outliers clinicos legitimos
    for c in ("admission_type_id", "discharge_disposition_id", "admission_source_id"):
        df[c] = df[c].astype("string").fillna("Desconhecido").astype(str)
    for c in ("diag_1", "diag_2", "diag_3"):
        df[f"{c}_group"] = df[c].map(group_icd9)
    for c in CATEGORICAL_COLUMNS:
        if c not in df.columns: raise ValueError(f"Falta atributo esperado: {c}")
        df[c] = df[c].replace("", np.nan).astype("object")
    df = df.loc[df[TARGET].isin(CLASSES)].reset_index(drop=True)
    audit = {
        "origem": "UCI Machine Learning Repository #296",
        "registros_brutos": int(len(raw)), "atributos_brutos": int(raw.shape[1]),
        "pacientes_unicos_brutos": int(raw["patient_nbr"].nunique()),
        "duplicatas_encounter_id_descartadas": duplicate_encounters,
        "altas_obito_hospice_descartadas": excluded,
        "registros_elegiveis": int(len(df)), "pacientes_unicos_elegiveis": int(df["patient_nbr"].nunique()),
        "classes_brutas": {x:int((raw[TARGET]==x).sum()) for x in CLASSES},
        "classes_elegiveis": {x:int((df[TARGET]==x).sum()) for x in CLASSES},
        "ausencias_brutas": {c:int(n) for c,n in missing_before.items()},
        "percentual_ausencias_brutas": {c:round(100*n/len(raw),2) for c,n in missing_before.items()},
        "outliers_iqr_por_atributo": {}, "observacoes": [
            "Valores '?' convertidos para ausentes; 'None' nos exames representa exame nao realizado.",
            "Internacoes repetidas de um paciente sao mantidas; divisao agrupada por paciente.",
            "Outliers numericos legitimos nao sao removidos; transformacao log1p reduz assimetria.",
            "Excluidas altas para obito/hospice por falta de oportunidade comparavel de readmissao.",
        ],
    }
    for c in NUMERIC_COLUMNS:
        s=df[c].dropna()
        if not s.empty:
            q1,q3=s.quantile([.25,.75]); iqr=q3-q1
            audit["outliers_iqr_por_atributo"][c]=int(((s<q1-1.5*iqr)|(s>q3+1.5*iqr)).sum())
    return df, audit


def feature_selection(training_df: pd.DataFrame) -> tuple[list[str], list[str], list[dict]]:
    """Criterios fixos de dominio + thresholds medidos apenas no TREINO."""
    selected_num=[]; selected_cat=[]; details=[]
    candidates=NUMERIC_COLUMNS+CATEGORICAL_COLUMNS
    for c in candidates:
        n=int(training_df[c].nunique(dropna=True)); miss=float(training_df[c].isna().mean())
        reason = "Selecionado: pertinencia clinica, variabilidade e dados disponiveis."
        if miss >= 0.90: reason=f"Excluido: {miss:.1%} de dados ausentes no treino."
        elif n < 2: reason="Excluido: constante ou variabilidade insuficiente no treino."
        elif c in NUMERIC_COLUMNS: selected_num.append(c)
        else: selected_cat.append(c)
        details.append({"atributo":c,"status":"Incluido" if c in selected_num+selected_cat else "Excluido",
                        "justificativa":reason,"ausencia_pct_treino":round(miss*100,2),"n_valores_treino":n})
    for c,reason in EXCLUSIONS.items():
        if c in training_df:
            details.append({"atributo":c,"status":"Transformado" if c.startswith("diag_") else "Excluido",
                            "justificativa":reason,"ausencia_pct_treino":round(100*training_df[c].isna().mean(),2),
                            "n_valores_treino":int(training_df[c].nunique(dropna=True))})
    return selected_num, selected_cat, details


def save_json(data: dict, file: Path):
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
