from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
BRONZE_DIR = BASE_DIR / "data" / "bronze"
DEFAULT_FILE = "BaseMunicipioMensal.csv"


def load_bronze(filename: str = DEFAULT_FILE) -> pd.DataFrame:
    """"Carega os dados brutos da camada bronze sem alterações de contúdo"""
    file_path = BRONZE_DIR / filename
    if not file_path.exists():
        raise FileNotFoundError(f"Arquivo não encontrado na camada bronze: {file_path}")
    
    for encoding in ("latin1", "utf-8-sig", "utf-8"):
        try:
            df = pd.read_csv(file_path, sep=";", encoding=encoding)
            break
        except UnicodeDecodeError:
            continue
    else:
        raise UnicodeDecodeError(f"Não foi possível ler {file_path} com os encodings testados.")
    
    df.attrs["source_file"] = file_path.name
    return df


if __name__ == "__main__":
    df_bronze = load_bronze()
    print(f"Linhas: {len(df_bronze)} | Colunas: {len(df_bronze.columns)}")
    print("Colunas:", list(df_bronze.columns))