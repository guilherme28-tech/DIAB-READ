"""Proteções contra CSV incompleto e apresentação de resultados trocados."""
import hashlib
import json
from pathlib import Path
from scripts import baixar_dados, verificar_estado


def test_csv_rejeita_linhas_incompletas(tmp_path, monkeypatch):
    monkeypatch.setattr(baixar_dados, 'EXPECTED_ROWS', 3)
    monkeypatch.setattr(baixar_dados, 'EXPECTED_COLS', 4)
    path=tmp_path/'diabetic_data.csv'
    path.write_text('encounter_id,patient_nbr,feature,readmitted\n1,2,3,NO\n2,3,4,<30\n',encoding='utf-8')
    assert not baixar_dados._valid_csv(path)
    path.write_text('encounter_id,patient_nbr,feature,readmitted\n1,2,3,NO\n2,3,4,<30\n3,4,5,>30\n',encoding='utf-8')
    assert baixar_dados._valid_csv(path)
    path.write_text('encounter_id,patient_nbr,feature,readmitted\n1,2,3,NO\n2,3,4,<30\n3,4,5,>30,EXTRA\n',encoding='utf-8')
    assert not baixar_dados._valid_csv(path)


def test_estado_rejeita_arquivo_modelo_trocado(tmp_path, monkeypatch):
    root=tmp_path
    raw=root/'diabetic_data.csv';raw.write_text('mock input test',encoding='utf-8')
    audit=root/'auditoria_dados.json'
    results=root/'resultados.json'
    def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
    models=[]
    for i in range(3):
        f=root/'models'/f'model_{i}.joblib';f.parent.mkdir(exist_ok=True);f.write_bytes(f'valid-{i}'.encode())
        fig=root/'reports'/'figures'/f'm_{i}.png';fig.parent.mkdir(parents=True,exist_ok=True);fig.write_bytes(b'PNG')
        models.append({'arquivo_modelo':f'models/model_{i}.joblib','arquivo_matriz':f'reports/figures/m_{i}.png','modelo_sha256':sha(f)})
    audit.write_text(json.dumps({'versao_codigo':verificar_estado.PROJECT_VERSION,'dados_sha256':sha(raw)}))
    results.write_text(json.dumps({'versao_codigo':verificar_estado.PROJECT_VERSION,'dados_sha256':sha(raw), 'treinamento':{'modo':'completo','origem_csv_oficial_verificada':True},'modelos':models}))
    monkeypatch.setattr(verificar_estado,'ROOT',root)
    monkeypatch.setattr(verificar_estado,'RAW_CSV',raw)
    monkeypatch.setattr(verificar_estado,'AUDIT_JSON',audit)
    monkeypatch.setattr(verificar_estado,'RESULT_JSON',results)
    assert verificar_estado.valid_state()
    (root/'models'/'model_1.joblib').write_bytes(b'tampered')
    assert not verificar_estado.valid_state()
