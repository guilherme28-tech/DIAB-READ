"""Aceita resultados SOMENTE se os CSVs e modelos desta execucao conferirem."""
from __future__ import annotations
import hashlib
import json
import sys
from pathlib import Path
from src.config import ROOT, RAW_CSV, RESULT_JSON, AUDIT_JSON, PROJECT_VERSION


def digest(path: Path) -> str:
    h=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):
            h.update(chunk)
    return h.hexdigest()


def valid_state(require_full: bool = True) -> bool:
    try:
        if not all(f.is_file() for f in [RAW_CSV, RESULT_JSON, AUDIT_JSON]):
            return False
        results=json.loads(RESULT_JSON.read_text(encoding='utf-8'))
        audit=json.loads(AUDIT_JSON.read_text(encoding='utf-8'))
        tr=results['treinamento']
        if require_full and tr.get('modo') != 'completo': return False
        if not tr.get('origem_csv_oficial_verificada',False): return False
        if results.get('versao_codigo') != PROJECT_VERSION or audit.get('versao_codigo') != PROJECT_VERSION: return False
        sha=digest(RAW_CSV)
        if results.get('dados_sha256') != sha or audit.get('dados_sha256') != sha: return False
        if len(results['modelos']) != 3: return False
        for model in results['modelos']:
            model_path=ROOT/model['arquivo_modelo']
            matrix_path=ROOT/model['arquivo_matriz']
            if not (model_path.is_file() and matrix_path.is_file()): return False
            if digest(model_path) != model.get('modelo_sha256'): return False
        return True
    except (OSError, ValueError, KeyError, TypeError):
        return False


def main():
    return 0 if valid_state() else 1


if __name__ == '__main__':
    sys.exit(main())
