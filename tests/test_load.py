import pytest
import pandas as pd
import os
from sqlalchemy import create_engine

from utils.load import save_to_csv, save_to_gsheet, save_to_postgres

# ———————————————— save_to_csv ————————————————

def test_save_to_csv(tmp_path):
    df = pd.DataFrame({'a': [1, 2], 'b': ['x', 'y']})
    file_path = tmp_path / "out.csv"
    save_to_csv(df, str(file_path))

    df2 = pd.read_csv(str(file_path))
    pd.testing.assert_frame_equal(df, df2)

def test_save_to_csv_error(monkeypatch, tmp_path):
    df = pd.DataFrame({'a': [1, 2]})
    monkeypatch.setattr(pd.DataFrame, "to_csv",
                        lambda self, path, index: (_ for _ in ()).throw(Exception("disk full")))
    with pytest.raises(RuntimeError) as exc:
        save_to_csv(df, str(tmp_path / "fail.csv"))
    assert "Gagal menyimpan ke CSV" in str(exc.value)


# ———————————————— save_to_gsheet ————————————————

class DummyValues:
    def update(self, spreadsheetId, range, valueInputOption, body):
        return self
    def execute(self):
        return {"updatedCells": 7}

class DummySpreadsheets:
    def values(self):
        return DummyValues()

class DummyService:
    def spreadsheets(self):
        return DummySpreadsheets()

def test_save_to_gsheet_success(monkeypatch, capsys):
    df = pd.DataFrame({'a': [1, 2], 'b': ['x', 'y']})

    # Stub credentials loading
    monkeypatch.setattr(
        "utils.load.service_account.Credentials.from_service_account_file",
        lambda path, scopes: object()
    )
    # Stub Sheets API client
    monkeypatch.setattr("utils.load.build", lambda service, version, credentials: DummyService())

    save_to_gsheet(df, sheet_id="dummy", sheet_range="Sheet1!A1", credential_path="doesnt_matter.json")
    captured = capsys.readouterr()
    assert "Data berhasil disimpan ke Google Sheets (7 sel diperbarui)" in captured.out

def test_save_to_gsheet_error_creds(monkeypatch):
    df = pd.DataFrame({'a': [1, 2]})
    # Simulasi kegagalan load credentials
    monkeypatch.setattr(
        "utils.load.service_account.Credentials.from_service_account_file",
        lambda path, scopes: (_ for _ in ()).throw(Exception("bad creds"))
    )
    with pytest.raises(RuntimeError) as exc:
        save_to_gsheet(df, sheet_id="dummy", sheet_range="Sheet1!A1", credential_path="nope.json")
    assert "Gagal menyimpan ke Google Sheets" in str(exc.value)


# ———————————————— save_to_postgres ————————————————

def test_save_to_postgres_sqlite(tmp_path):
    # Gunakan file‐based SQLite agar read setelah write berada di DB yang sama
    db_file = tmp_path / "test.db"
    conn_string = f"sqlite:///{db_file}"
    df = pd.DataFrame({'a': [10, 20, 30], 'b': ['x', 'y', 'z']})

    save_to_postgres(df, conn_string, table_name="test_tab")

    # Verifikasi isi tabel dari DB file yang sama
    engine = create_engine(conn_string)
    df2 = pd.read_sql_table("test_tab", engine)
    pd.testing.assert_frame_equal(df.reset_index(drop=True), df2)

def test_save_to_postgres_error():
    df = pd.DataFrame({'a': [1]})
    # URL koneksi tidak valid memicu RuntimeError
    with pytest.raises(RuntimeError) as exc:
        save_to_postgres(df, "postgresql://bad:bad@nohost:5432/db", table_name="t")
    assert "Terjadi kesalahan saat menyimpan data ke PostgreSQL" in str(exc.value)
