"""Testes de extracao local, inclusive ZIP dentro de ZIP (sem internet)."""
import io
from zipfile import ZipFile
from scripts import baixar_dados


def make_zip(name, data):
    buff=io.BytesIO()
    with ZipFile(buff,"w") as z:z.writestr(name,data)
    return buff.getvalue()


def test_importa_zip_aninhado_offline(tmp_path,monkeypatch):
    raw=tmp_path/'raw'
    raw.mkdir()
    monkeypatch.setattr(baixar_dados,'RAW_DIR',raw)
    monkeypatch.setattr(baixar_dados,'RAW_CSV',raw/'diabetic_data.csv')
    monkeypatch.setattr(baixar_dados,'MAPPING_CSV',raw/'IDS_mapping.csv')
    monkeypatch.setattr(baixar_dados, 'EXPECTED_ROWS', 3)
    monkeypatch.setattr(baixar_dados, 'EXPECTED_COLS', 4)
    payload=b'encounter_id,patient_nbr,feature,readmitted\n'+ b'1,10,7,NO\n'*3
    inner=make_zip('arquivos/diabetic_data.csv',payload)
    outer=make_zip('UCI-dados.zip',inner)
    (raw/'base_original.zip').write_bytes(outer)
    output=baixar_dados.download()
    assert output.read_bytes() == payload
    assert baixar_dados.download() == output  # reutiliza sem baixar
