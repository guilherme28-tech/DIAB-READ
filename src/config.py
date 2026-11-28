"""Configuracao metodologica do projeto (dados UCI #296)."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
RAW_CSV = RAW_DIR / "diabetic_data.csv"
MAPPING_CSV = RAW_DIR / "IDS_mapping.csv"
REPORT_DIR = ROOT / "reports"
FIGURE_DIR = REPORT_DIR / "figures"
MODEL_DIR = ROOT / "models"
RESULT_JSON = REPORT_DIR / "resultados.json"
AUDIT_JSON = REPORT_DIR / "auditoria_dados.json"
PROJECT_VERSION = "2026.11.23-hyperopt-r1"
EXPECTED_ROWS = 101766
EXPECTED_COLS = 50
TARGET = "readmitted"
CLASSES = ["<30", ">30", "NO"]
DATA_URL = "https://archive.ics.uci.edu/static/public/296/diabetes%2B130-us%2Bhospitals%2Bfor%2Byears%2B1999-2008.zip"
UCI_URL = "https://archive.ics.uci.edu/dataset/296/diabetes+130-us+hospitals+for+years+1999-2008"
SOURCE_CITATION = "Clore, J.; Cios, K.; DeShazo, J.; Strack, B. (2014). Diabetes 130-US Hospitals for Years 1999-2008. UCI ML Repository. DOI: 10.24432/C5230J (CC BY 4.0)."

NUMERIC_COLUMNS = [
    "time_in_hospital", "num_lab_procedures", "num_procedures", "num_medications",
    "number_outpatient", "number_emergency", "number_inpatient", "number_diagnoses",
]
MEDICATION_COLUMNS = [
    "metformin", "repaglinide", "nateglinide", "chlorpropamide", "glimepiride",
    "acetohexamide", "glipizide", "glyburide", "tolbutamide", "pioglitazone",
    "rosiglitazone", "acarbose", "miglitol", "troglitazone", "tolazamide",
    "examide", "citoglipton", "insulin", "glyburide-metformin",
    "glipizide-metformin", "glimepiride-pioglitazone",
    "metformin-rosiglitazone", "metformin-pioglitazone",
]
CATEGORICAL_COLUMNS = [
    "age", "admission_type_id", "discharge_disposition_id", "admission_source_id",
    "medical_specialty", "max_glu_serum", "A1Cresult", "change", "diabetesMed",
    "diag_1_group", "diag_2_group", "diag_3_group",
    *MEDICATION_COLUMNS,
]
# Obitos e alta para cuidados paliativos: impedem/alteram a oportunidade de readmissao.
# Codigos consultados no dicionario oficial IDS_mapping.csv da UCI.
INELIGIBLE_DISCHARGE_IDS = {11, 13, 14, 19, 20, 21}
EXCLUSIONS = {
    "encounter_id": "Identificador unico: nao deve entrar como preditor.",
    "patient_nbr": "Identificador usado apenas para separacao por paciente; evita vazamento.",
    "race": "Atributo sensivel: usado somente na analise de grupos, nao na predicao.",
    "gender": "Atributo sensivel: usado somente na analise de grupos, nao na predicao.",
    "weight": "Ausencia excessiva (auditada no treinamento).",
    "payer_code": "Potencial proxy socioeconomico; excluido por criterio etico.",
    "diag_1": "Substituido por grupo clinico derivado do ICD-9.",
    "diag_2": "Substituido por grupo clinico derivado do ICD-9.",
    "diag_3": "Substituido por grupo clinico derivado do ICD-9.",
}

# Integrantes informados pela equipe.
TEAM = ['Fábio Guilherme de Lima Monteiro', 'João Filipe Monteiro Rocha', 'Matheus Rhyan Mota Barros', 'Vinícius Gabriel Fonsêca Magalhães', 'Roberto Bezerra Magalhães Junior']
