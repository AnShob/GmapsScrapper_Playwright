import sys, asyncio
if sys.platform.startswith("win"):
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
from playwright.sync_api import sync_playwright
import pandas as pd
import time

def scrape_reviews(place_url, scroll_times=10):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)  # ubah ke True kalau ingin tanpa GUI
        page = browser.new_page()
        page.goto(place_url)
        time.sleep(5)  # tunggu halaman terbuka penuh

        # klik tombol "Semua ulasan"
        Nama_Tempat = page.locator('h1.DUwDvf.lfPIob').text_content()
        try:
            see_all_button = page.locator('div.Gpq6kf.NlVald:has-text("Ulasan")')
            if see_all_button.is_visible():
                see_all_button.click()
                time.sleep(5)  # tunggu halaman ulasan terbuka
        except:
            print("Tombol 'Semua ulasan' tidak ditemukan, lanjut ke scroll halaman utama.")

        # scroll di halaman ulasan pop-up
        for i in range(scroll_times):
            page.mouse.wheel(0, 2000)
            time.sleep(2)

        # ambil teks review dan rating
        ratings = page.locator('span.kvMYJc').all()
        stars = [r.get_attribute('aria-label') for r in ratings]
        reviews = page.locator('span[class*="wiI7pd"]').all_text_contents()

        # samakan panjangnya biar tidak error
        max_len = max(len(stars), len(reviews))
        stars += [''] * (max_len - len(stars))
        reviews += [''] * (max_len - len(reviews))

        stars = ConvertToPicture(stars)

        # buat DataFrame
        df = pd.DataFrame({
            'Bintang': stars,
            'Review': reviews 
        })

        browser.close()
        return df, Nama_Tempat
    
def ConvertToPicture(stars):
    for i in range(len(stars)):
        if stars[i] == '5 bintang':
            stars[i] = "⭐⭐⭐⭐⭐"
        elif stars[i] == '4 bintang':
            stars[i] = "⭐⭐⭐⭐"
        elif stars[i] == '3 bintang':
            stars[i] = "⭐⭐⭐"
        elif stars[i] == '2 bintang':
            stars[i] = "⭐⭐"
        elif stars[i] == '1 bintang':
            stars[i] = "⭐"

    return stars