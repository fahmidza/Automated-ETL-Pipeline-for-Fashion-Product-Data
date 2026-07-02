from google.oauth2 import service_account
from googleapiclient.discovery import build
import pandas as pd
from sqlalchemy import create_engine
import pandas as pd

def save_to_csv(df: pd.DataFrame, filename: str = 'products.csv') -> None:
    """
    Simpan DataFrame ke file CSV.
    """
    try:
        df.to_csv(filename, index=False)
        print(f'✅ Data berhasil disimpan ke {filename}')
    except Exception as e:
        raise RuntimeError(f'❌ Gagal menyimpan ke CSV: {e}')

def save_to_gsheet(
    df: pd.DataFrame,
    sheet_id: str,
    sheet_range: str = 'Sheet1!A1',
    credential_path: str = 'google-sheets-api.json'
) -> None:
    """
    Simpan DataFrame ke Google Sheets.
    - sheet_id: ID spreadsheet (dari URL)
    - sheet_range: rentang sel, contoh 'Sheet1!A1'
    - credential_path: path ke service account JSON
    """
    try:
        creds = service_account.Credentials.from_service_account_file(
            credential_path,
            scopes=['https://www.googleapis.com/auth/spreadsheets']
        )
        service = build('sheets', 'v4', credentials=creds)
        sheet = service.spreadsheets()

        # Siapkan data: header + row values
        values = [df.columns.tolist()] + df.values.tolist()
        body = {'values': values}

        result = sheet.values().update(
            spreadsheetId=sheet_id,
            range=sheet_range,
            valueInputOption='RAW',
            body=body
        ).execute()

        updated = result.get('updatedCells', 0)
        print(f'✅ Data berhasil disimpan ke Google Sheets ({updated} sel diperbarui)')
    except Exception as e:
        raise RuntimeError(f'❌ Gagal menyimpan ke Google Sheets: {e}')

def save_to_postgres(df: pd.DataFrame, conn_string: str, table_name: str = 'products'):
    """
    Simpan DataFrame ke PostgreSQL.
    
    Parameters:
    - df : DataFrame yang ingin disimpan
    - conn_string : URL koneksi PostgreSQL
    - table_name : Nama tabel untuk menyimpan data
    """
    try:
        engine = create_engine(conn_string)
        with engine.connect() as con:
            df.to_sql(table_name, con=con, if_exists='replace', index=False)
            print(f"✅ Data berhasil disimpan ke PostgreSQL table '{table_name}'")
    except Exception as e:
        raise RuntimeError(f"❌ Terjadi kesalahan saat menyimpan data ke PostgreSQL: {e}")
