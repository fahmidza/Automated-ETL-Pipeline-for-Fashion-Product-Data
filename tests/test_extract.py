import pytest
import requests
import pandas as pd
from utils.extract import scrape_products

class DummyResponse:
    def __init__(self, text, status=200):
        self.text = text
        self.status_code = status

    def raise_for_status(self):
        if not (200 <= self.status_code < 300):
            raise requests.HTTPError(f"Status {self.status_code}")

@pytest.fixture
def html_page_1():
    # Dua produk: satu dengan span.price, satu fallback p.price, plus pagination aktif
    return """
    <html><body>
      <div class="collection-card">
        <h3 class="product-title">Prod A</h3>
        <div class="price-container"><span class="price">$10</span></div>
        <p style="font-size:14px;">Rating: 4.0 / 5</p>
        <p style="font-size:14px;">2 Colors</p>
        <p style="font-size:14px;">Size: M</p>
        <p style="font-size:14px;">Gender: Men</p>
      </div>
      <div class="collection-card">
        <h3 class="product-title">Prod B</h3>
        <p class="price">Price Unavailable</p>
        <p style="font-size:14px;">Rating: Not Rated</p>
        <p style="font-size:14px;">3 Colors</p>
        <p style="font-size:14px;">Size: L</p>
        <p style="font-size:14px;">Gender: Women</p>
      </div>
      <ul class="pagination">
        <li class="next"><a class="page-link" href="/page2"></a></li>
      </ul>
    </body></html>
    """

@pytest.fixture
def html_page_2():
    # Satu produk di halaman kedua, tanpa pagination lanjutan
    return """
    <html><body>
      <div class="collection-card">
        <h3 class="product-title">Prod C</h3>
        <div class="price-container"><span class="price">$20</span></div>
        <p style="font-size:14px;">Rating: 5.0 / 5</p>
        <p style="font-size:14px;">1 Colors</p>
        <p style="font-size:14px;">Size: S</p>
        <p style="font-size:14px;">Gender: Unisex</p>
      </div>
      <ul class="pagination">
        <li class="next disabled"><a class="page-link"></a></li>
      </ul>
    </body></html>
    """

def test_scrape_products_multi_page(monkeypatch, html_page_1, html_page_2):
    """Test berhasil scraping dua halaman dengan 3 produk total."""
    call = {'n': 0}
    def fake_get(url, timeout):
        # Halaman pertama
        if call['n'] == 0:
            call['n'] += 1
            return DummyResponse(html_page_1)
        # Halaman kedua
        return DummyResponse(html_page_2)

    monkeypatch.setattr(requests, 'get', fake_get)

    df = scrape_products()
    # Harus DataFrame dengan 3 baris
    assert isinstance(df, pd.DataFrame)
    assert df.shape[0] == 3

    # Cek konten baris pertama (Prod A)
    row0 = df.iloc[0]
    assert row0['Title'] == 'Prod A'
    assert row0['Price'] == '$10'
    assert row0['Rating'] == 'Rating: 4.0 / 5'
    assert row0['Colors'] == '2 Colors'
    assert row0['Size'] == 'Size: M'
    assert row0['Gender'] == 'Gender: Men'

    # Baris kedua (Prod B) fallback p.price
    row1 = df.iloc[1]
    assert row1['Title'] == 'Prod B'
    assert row1['Price'] == 'Price Unavailable'
    assert row1['Rating'] == 'Rating: Not Rated'
    assert row1['Colors'] == '3 Colors'
    assert row1['Size'] == 'Size: L'
    assert row1['Gender'] == 'Gender: Women'

    # Baris ketiga (Prod C)
    row2 = df.iloc[2]
    assert row2['Title'] == 'Prod C'
    assert row2['Price'] == '$20'
    assert row2['Rating'] == 'Rating: 5.0 / 5'
    assert row2['Colors'] == '1 Colors'
    assert row2['Size'] == 'Size: S'
    assert row2['Gender'] == 'Gender: Unisex'

def test_scrape_products_http_error(monkeypatch):
    """Test HTTP error pada requests.get memicu RuntimeError."""
    monkeypatch.setattr(
        requests, 'get',
        lambda url, timeout: (_ for _ in ()).throw(requests.RequestException("fail"))
    )
    with pytest.raises(RuntimeError) as exc:
        scrape_products()
    assert "Gagal mengambil halaman" in str(exc.value)

def test_scrape_products_structure_changed(monkeypatch):
    """Test struktur tanpa .collection-card memicu ValueError."""
    html = "<html><body><p>No products here</p></body></html>"
    monkeypatch.setattr(requests, 'get', lambda url, timeout: DummyResponse(html))
    with pytest.raises(ValueError) as exc:
        scrape_products()
    assert "tidak ditemukan produk" in str(exc.value).lower()
