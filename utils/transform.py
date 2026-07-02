import pandas as pd
import re

def clean_data(data: list[dict]) -> pd.DataFrame:
    """
    Bersihkan dan transformasi data scrape menjadi DataFrame siap load.
    """
    # 1. Inisialisasi DataFrame
    try:
        df = pd.DataFrame(data)
    except Exception as e:
        raise ValueError(f"❌ Gagal membuat DataFrame: {e}")

    # 2. Drop nilai null di semua kolom
    df.dropna(how='all', inplace=True)
    
    # 3. Filter invalid entries
    invalid_titles  = df['Title'].str.lower() == 'unknown product'
    invalid_prices  = df['Price'].str.lower().isin(['price unavailable'])
    invalid_ratings = df['Rating'].str.lower().isin(['invalid rating / 5', 'not rated'])
    df = df[~(invalid_titles | invalid_prices | invalid_ratings)]

    # 4. Drop duplikat
    df.drop_duplicates(inplace=True)

    # 5. Konversi price ke Rupiah (float64)
    def convert_price(x):
        try:
            amount = float(x.replace('$', ''))
            return float(amount * 16000)  # Menggunakan float bukan int
        except Exception as e:
            raise ValueError(f"❌ Gagal konversi price '{x}': {e}")
    df['Price'] = df['Price'].apply(convert_price)

    # 6. Extract rating ke float
    def extract_rating(x):
        m = re.search(r'([\d.]+)', x)
        if m:
            return float(m.group(1))
        raise ValueError(f"❌ Gagal extract rating '{x}'")
    df['Rating'] = df['Rating'].apply(extract_rating)

    # 7. Extract colors ke int
    df['Colors'] = df['Colors'].str.extract(r'(\d+)').astype(int)

    # 8. Bersihkan size dan gender
    df['Size']   = df['Size'].str.replace('Size:', '', regex=False).str.strip()
    df['Gender'] = df['Gender'].str.replace('Gender:', '', regex=False).str.strip()

    # 9. Reset index
    df.reset_index(drop=True, inplace=True)
    
    # 10. Memastikan tipe data sesuai
    df['Title'] = df['Title'].astype('object')
    df['Price'] = df['Price'].astype('float64')
    df['Rating'] = df['Rating'].astype('float64')
    df['Colors'] = df['Colors'].astype('int64')
    df['Size'] = df['Size'].astype('object')
    df['Gender'] = df['Gender'].astype('object')

    return df