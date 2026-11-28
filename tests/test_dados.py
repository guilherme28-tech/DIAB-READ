"""Testes deterministas. Nao criam metricas clinicas ficticias."""
import numpy as np
import pandas as pd
from src.config import (CLASSES, CATEGORICAL_COLUMNS, NUMERIC_COLUMNS, TARGET)
from src.data import group_icd9, clean_data, feature_selection
from scripts.treinar_modelos import strat_group_test_split, preprocessing


def test_icd9():
    assert group_icd9("250.00") == "Endocrinas/metabolicas"
    assert group_icd9("V58") == "Fatores de saude (V)"
    assert group_icd9("E800") == "Causas externas (E)"
    assert group_icd9("?") == "Desconhecido"


def artificial(n=600):
    rng=np.random.default_rng(2026)
    rows=[]
    for i in range(n):
        row={"encounter_id":i+1,"patient_nbr":(i//2)+1000,
             "discharge_disposition_id":1,"admission_type_id":1,"admission_source_id":7,
             "diag_1":["250.00","401","486"][i%3],"diag_2":"401","diag_3":"428",
             "readmitted":CLASSES[i%3],"race":"Caucasian","gender":"Female",
             "weight":np.nan,"payer_code":np.nan}
        for c in NUMERIC_COLUMNS: row[c]=int(rng.integers(1,20))
        for c in CATEGORICAL_COLUMNS:
            if c in ("admission_type_id","discharge_disposition_id","admission_source_id") or c.startswith("diag_"): continue
            row[c]=["No","Steady","Up"][i%3]
        rows.append(row)
    return pd.DataFrame(rows)


def test_clean_and_group_split():
    df=artificial()
    df.loc[0,"discharge_disposition_id"]=11
    clean, audit=clean_data(df)
    assert audit["registros_elegiveis"] == len(df)-1
    assert audit["altas_obito_hospice_descartadas"] == 1
    tr,te=strat_group_test_split(clean)
    assert not set(tr.patient_nbr).intersection(te.patient_nbr)
    nums,cats,dec=feature_selection(tr)
    assert "time_in_hospital" in nums
    assert "race" not in nums+cats
    assert "weight" not in nums+cats
    assert "diag_1_group" in cats
    transformed=preprocessing(nums,cats).fit_transform(tr[nums+cats])
    assert transformed.shape[0] == len(tr)
