import pytest
import pandas as pd
import numpy as np
from utils.transform import clean_data

@pytest.fixture
def raw_data():
    # Campuran baris valid, invalid, duplikat, dan row all-None
    return [
        # 1. Valid entry
        {
            'Title': 'T1',
            'Price': '$1',
            'Rating': '2.5 / 5',
            'Colors': '3 Colors',
            'Size': 'Size: M',
            'Gender': 'Gender: Unisex',
        },
        # 2. Unknown title → harus di-drop
        {
            'Title': 'Unknown Product',
            'Price': '$2',
            'Rating': '3.0 / 5',
            'Colors': '2 Colors',
            'Size': 'Size: L',
            'Gender': 'Gender: Men',
        },
        # 3. Price unavailable → harus di-drop
        {
            'Title': 'T3',
            'Price': 'Price Unavailable',
            'Rating': '4.0 / 5',
            'Colors': '1 Colors',
            'Size': 'Size: S',
            'Gender': 'Gender: Women',
        },
        # 4. Invalid rating format → harus di-drop
        {
            'Title': 'T4',
            'Price': '$3',
            'Rating': 'Invalid Rating / 5',
            'Colors': '4 Colors',
            'Size': 'Size: XL',
            'Gender': 'Gender: Men',
        },
        # 5. Not Rated → harus di-drop
        {
            'Title': 'T5',
            'Price': '$4',
            'Rating': 'Not Rated',
            'Colors': '5 Colors',
            'Size': 'Size: XS',
            'Gender': 'Gender: Women',
        },
        # 6. Duplikat dari baris pertama → harus di-drop
        {
            'Title': 'T1',
            'Price': '$1',
            'Rating': '2.5 / 5',
            'Colors': '3 Colors',
            'Size': 'Size: M',
            'Gender': 'Gender: Unisex',
        },
        # 7. Semua kolom None → dropna(how='all') harus drop
        {
            'Title': None,
            'Price': None,
            'Rating': None,
            'Colors': None,
            'Size': None,
            'Gender': None,
        },
    ]

def test_clean_data_filter_and_transform(raw_data):
    """
    Menguji:
    - Filtering invalid entries (Unknown, Price Unavailable, invalid rating, Not Rated)
    - Drop duplikat
    - Drop row all-None
    - Konversi semua kolom dan tipe data
    """
    df = clean_data(raw_data)
    # Hanya baris pertama yang tersisa
    assert isinstance(df, pd.DataFrame)
    assert df.shape[0] == 1

    row = df.iloc[0]
    # Title
    assert row['Title'] == 'T1'
    # Price: $1 → 1 * 16000 = 16000.0
    assert pytest.approx(row['Price'], rel=1e-6) == 16000.0
    assert isinstance(row['Price'], float)
    # Rating: 2.5
    assert row['Rating'] == pytest.approx(2.5)
    assert isinstance(row['Rating'], float)
    # Colors: 3
    assert row['Colors'] == 3
    assert isinstance(row['Colors'], (int, np.integer))
    # Size/Gender prefixes stripped
    assert row['Size'] == 'M'
    assert isinstance(row['Size'], str)
    assert row['Gender'] == 'Unisex'
    assert isinstance(row['Gender'], str)

def test_price_conversion_error():
    """
    Jika price tidak bisa di-convert ke float, harus melempar ValueError.
    """
    bad = [{
        'Title': 'X',
        'Price': '$abc',
        'Rating': '1.0 / 5',
        'Colors': '1 Colors',
        'Size': 'Size: M',
        'Gender': 'Gender: Men',
    }]
    with pytest.raises(ValueError) as exc:
        clean_data(bad)
    assert "Gagal konversi price" in str(exc.value)

def test_extract_rating_error():
    """
    Jika rating tidak cocok regex, harus melempar ValueError.
    """
    bad = [{
        'Title': 'Y',
        'Price': '$1',
        'Rating': 'NoDigitsHere',
        'Colors': '1 Colors',
        'Size': 'Size: M',
        'Gender': 'Gender: Men',
    }]
    with pytest.raises(ValueError) as exc:
        clean_data(bad)
    assert "Gagal extract rating" in str(exc.value)
