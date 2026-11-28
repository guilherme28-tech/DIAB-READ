"""Diagnóstico da prontidão acadêmica para a apresentação."""
from pathlib import Path
import sys
from src.config import ROOT, RAW_CSV, RESULT_JSON, TEAM
from scripts.baixar_dados import _valid_csv
from scripts.verificar_estado import valid_state


def main():
    print('\n===== DIAB-READ / CHECAGEM DE APRESENTACAO =====')
    rows=[
        ('Cinco integrantes cadastrados',len(TEAM)==5),
        ('Base UCI completa (101.766 × 50)',_valid_csv(RAW_CSV)),
        ('Painel Streamlit (app.py)',(ROOT/'app.py').exists()),
        ('Fluxograma editavel', (ROOT/'docs'/'fluxograma.drawio').is_file()),
        ('Relatorio Word', (ROOT/'docs'/'Relatorio_Tecnico.docx').is_file()),
        ('Relatorio PDF', (ROOT/'docs'/'Relatorio_Tecnico.pdf').is_file()),
        ('Slides PowerPoint', (ROOT/'docs'/'Apresentacao_DIAB_READ.pptx').is_file()),
        ('Resultados finais verificados (modo completo)',valid_state(require_full=True)),
    ]
    for name, ok in rows:print((' [OK] ' if ok else ' [PENDENTE] ')+name)
    ready=all(ok for _,ok in rows)
    print('\nSTATUS:', 'PRONTO PARA ENSAIO COM RESULTADOS REAIS' if ready else 'PRECISA CONCLUIR ETAPAS PENDENTES')
    if not ready:
        print('Dica: execute python -m scripts.baixar_dados (com internet ou ZIP da UCI em data/raw/), depois treine e gere os documentos.')
    print('Confirme com o professor os algoritmos vistos em aula e os periodos dos integrantes.')
    return 0 if ready else 1

if __name__=='__main__':sys.exit(main())
