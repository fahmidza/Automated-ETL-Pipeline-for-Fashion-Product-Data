import requests
from bs4 import BeautifulSoup
from datetime import datetime
import time
import pandas as pd

BASE_URL = 'https://fashion-studio.dicoding.dev'

def scrape_products():
    url = BASE_URL
    products = []

    while True:
        try:
            print(f'📥 Mengakses: {url}')
            resp = requests.get(url, timeout=10)
            resp.raise_for_status()
        except requests.RequestException as e:
            raise RuntimeError(f'❌ Gagal mengambil halaman: {e}')

        soup = BeautifulSoup(resp.text, 'html.parser')

        cards = soup.find_all('div', class_='collection-card')
        if not cards:
            raise ValueError('❌ Tidak ditemukan produk di halaman, kemungkinan struktur HTML berubah.')

        for card in cards:
            try:
                title = card.find('h3', class_='product-title').get_text(strip=True)

                # Penyesuaian: ambil price dari <span> atau fallback ke <p>
                price_tag = card.find('span', class_='price') or card.find('p', class_='price')
                price = price_tag.get_text(strip=True) if price_tag else ''

                rating_tag = card.find('p', string=lambda t: t and 'Rating' in t)
                rating = rating_tag.get_text(strip=True) if rating_tag else ''

                colors_tag = card.find('p', string=lambda t: t and 'Colors' in t)
                colors = colors_tag.get_text(strip=True) if colors_tag else ''

                size_tag = card.find('p', string=lambda t: t and 'Size' in t)
                size = size_tag.get_text(strip=True) if size_tag else ''

                gender_tag = card.find('p', string=lambda t: t and 'Gender' in t)
                gender = gender_tag.get_text(strip=True) if gender_tag else ''

                timestamp = datetime.now().isoformat()

                products.append({
                    'Title': title,
                    'Price': price,
                    'Rating': rating,
                    'Colors': colors,
                    'Size': size,
                    'Gender': gender,
                    'Timestamp': timestamp
                })
            except Exception as e:
                print(f'⚠️ Gagal parsing produk: {e}')
                continue

        next_btn = soup.select_one('li.next:not(.disabled) > a.page-link')
        if next_btn:
            href = next_btn.get('href')
            if isinstance(href, str):
                url = BASE_URL + href
                time.sleep(0)
            else:
                print('⚠️ Atribut href tidak valid, menghentikan scraping.')
                break
        else:
            break

    return pd.DataFrame(products)