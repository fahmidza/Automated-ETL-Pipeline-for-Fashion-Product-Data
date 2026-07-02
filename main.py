import os
from dotenv import load_dotenv
from utils.extract import scrape_products
from utils.transform import clean_data
from utils.load import save_to_csv, save_to_gsheet, save_to_postgres

def main():
    # Memuat variabel environment dari file .env
    load_dotenv()
    
    # Mendapatkan path direktori dari file main.py
    current_dir = os.path.dirname(os.path.abspath(__file__))

    # 1. Extract
    print('🔎 Menjalankan ETL - Tahap Extract...')
    raw_data = scrape_products()
    print(f'✅ Berhasil mengekstrak {len(raw_data)} produk.')

    # 2. Transform
    print('🧹 Menjalankan ETL - Tahap Transform...')
    df_cleaned = clean_data(raw_data)
    print(f'✅ Data berhasil dibersihkan. Total akhir: {len(df_cleaned)} baris.')

    # 3. Preview (opsional)
    print('\n🔍 Preview data hasil transformasi:')
    print(df_cleaned.head(), '\n')

    # 4. Load ke CSV (wajib)
    print('💾 Menyimpan ke CSV...')
    csv_path = os.path.join(current_dir, 'products.csv')
    save_to_csv(df_cleaned, csv_path)

    # 5. Load ke Google Sheets
    print('💾 Menyimpan ke Google Sheets...')
    credential_path = os.path.join(current_dir, 'google-sheets-api.json')
    
    sheet_id = os.getenv('SPREADSHEET_ID')
    if not sheet_id:
        print("⚠️  SPREADSHEET_ID tidak ditemukan di .env, pastikan sudah diatur.")
        
    save_to_gsheet(
        df_cleaned,
        sheet_id=sheet_id,
        sheet_range='Sheet1!A1',
        credential_path=credential_path
    )

    # 6. Load ke PostgreSQL
    print('💾 Menyimpan ke PostgreSQL...')
    db_url = os.getenv('DATABASE_URL')
    if not db_url:
        print("⚠️  DATABASE_URL tidak ditemukan di .env, pastikan sudah diatur.")
    else:
        save_to_postgres(df_cleaned, db_url, table_name='products')

if __name__ == '__main__':
    main()
