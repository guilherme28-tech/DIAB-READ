"""Importa CSV oficial de ZIP local ou baixa ZIP oficial da UCI #296."""
from __future__ import annotations
import io
import csv
import urllib.request
from pathlib import Path
from zipfile import ZipFile, BadZipFile
from src.config import RAW_DIR, RAW_CSV, MAPPING_CSV, DATA_URL, UCI_URL, EXPECTED_ROWS, EXPECTED_COLS

def _valid_csv(path: Path) -> bool:
    """Verifica formato e contagem dos registros brutos originais, sem aceitar amostra."""
    if not path.is_file() or (EXPECTED_ROWS > 10_000 and path.stat().st_size < 100_000):
        return False
    try:
        with path.open('r', encoding='utf-8-sig', newline='') as handle:
            reader = csv.reader(handle)
            header = next(reader, [])
            if len(header) != EXPECTED_COLS or len(set(header)) != EXPECTED_COLS:
                return False
            if not {'encounter_id','patient_nbr','readmitted'}.issubset(header):
                return False
            count = 0
            for row in reader:
                if len(row) != EXPECTED_COLS: return False
                count += 1
                if count > EXPECTED_ROWS: return False
        return count == EXPECTED_ROWS
    except (OSError, UnicodeError, csv.Error):
        return False


def _extract_bytes(content: bytes) -> set[str]:
    """Extrai somente os arquivos esperados, inclusive de ZIP interno."""
    out=set()
    def recurse(blob: bytes, depth: int):
        if depth > 3:
            return
        with ZipFile(io.BytesIO(blob)) as archive:
            for item in archive.infolist():
                if item.is_dir():
                    continue
                filename=Path(item.filename.replace("\\", "/")).name.lower()
                if filename in {"diabetic_data.csv", "ids_mapping.csv"}:
                    filename="IDS_mapping.csv" if filename=="ids_mapping.csv" else "diabetic_data.csv"
                    target=RAW_DIR/filename
                    payload=archive.read(item)
                    if filename=="diabetic_data.csv" and ((EXPECTED_ROWS>10_000 and len(payload)<100_000) or not all(col in payload[:2000].decode("utf-8-sig",errors="replace").splitlines()[0].strip().split(",") for col in ["encounter_id","patient_nbr","readmitted"])):
                        raise ValueError("Arquivo diabetic_data.csv inesperadamente pequeno.")
                    temporary=RAW_DIR/(filename+".temp")
                    temporary.write_bytes(payload)
                    if filename == "diabetic_data.csv" and not _valid_csv(temporary):
                        temporary.unlink(missing_ok=True)
                        raise ValueError("CSV do ZIP incompleto: esperado 101.766 linhas e 50 colunas. Use o ZIP original da UCI #296.")
                    temporary.replace(target)
                    print(f"[OK] CSV extraido e conferido: {filename} ({len(payload)} bytes)")
                    out.add(filename)
                elif filename.endswith('.zip') and depth<3:
                    recurse(archive.read(item),depth+1)
    recurse(content,0)
    return out


def download():
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    if _valid_csv(RAW_CSV):
        print('[OK] Base oficial localizada:',RAW_CSV)
        if not MAPPING_CSV.exists():
            print('[INFO] IDS_mapping.csv ausente. Ele e opcional para o treinamento.')
        return RAW_CSV

    if RAW_CSV.exists():
        print("[AVISO] CSV local nao corresponde ao original completo (101.766 registros/50 colunas). Tentando ZIP oficial.")

    # Permite usar um ZIP oficial baixado manualmente em data/raw/.
    local_zips=sorted(RAW_DIR.glob('*.zip')) + sorted(RAW_DIR.glob('*.ZIP'))
    for zip_path in local_zips:
        print('[INFO] Procurando CSV em ZIP local:',zip_path.name)
        try:
            _extract_bytes(zip_path.read_bytes())
        except (BadZipFile, ValueError, OSError) as exc:
            print('[AVISO] ZIP invalido/inesperado:',exc)
        if _valid_csv(RAW_CSV):
            print('[OK] Base instalada a partir do ZIP local.')
            return RAW_CSV

    print('[INFO] Baixando dados oficiais da UCI...')
    urls=[DATA_URL, DATA_URL.replace('%2B','+')]
    last_error=None
    for url in urls:
        try:
            req=urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0 (educational-research)"})
            with urllib.request.urlopen(req,timeout=60) as response:
                _extract_bytes(response.read())
            if _valid_csv(RAW_CSV):
                print('[OK] Arquivo pronto para o treinamento.')
                return RAW_CSV
            last_error='O ZIP obtido nao contem diabetic_data.csv.'
        except (OSError, BadZipFile, ValueError) as exc:
            last_error=str(exc)
            print('[AVISO] Nao foi possivel usar este endereco:',last_error)
    raise RuntimeError(
        'Nao foi possivel obter o CSV automaticamente. Abra a pagina oficial: '
        + UCI_URL + '\nBaixe o ZIP e coloque esse ZIP em data/raw/ (sem extrair), '
        'ou coloque diabetic_data.csv nessa mesma pasta. Execute python -m scripts.baixar_dados novamente. '
        'Detalhes: '+str(last_error)
    )

if __name__=='__main__':
    download()
