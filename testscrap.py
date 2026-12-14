import json
import logging
import os
import re
import time
from dataclasses import dataclass
from playwright.sync_api import sync_playwright

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")


@dataclass
class Place:
    nama_tempat: str = ""
    alamat: str = ""
    buka_sampai: str = ""
    harga: str = ""
    lat: float = 0.0
    lng: float = 0.0


def hour_open_check(hour_text: str, nama: str) -> bool:
    text = (hour_text or "").lower()
    text = text.replace("\u202f", " ").replace("\xa0", " ").replace("·", " ").replace("▯", " ")
    nama_lower = (nama or "").lower()

    keywords = ["24jam", "24 jam", "malam", "begadang", "subuh", "tenda", "warkop", "warmindo", "kopi", "sahur"]
    if any(k in nama_lower for k in keywords):
        return True

    indicator_hour = ["24 jam", "24jam", "24 hours", "24-hour", "buka 24", "buka 24 jam", "open 24", "sepanjang hari"]
    if any(k in text for k in indicator_hour):
        return True

    hour_pattern = [
        r"closes\s+11[:.]?\d*\s*pm", r"closes\s+12[:.]?\d*\s*am", r"closes\s+[1-5][:.]?\d*\s*am",
        r"tutup\s*(?:pukul)?\s*(23|24|00|01|02|03|04|05)", 
        r"(?:23|24|00|01|02|03|04|05)[:.][0-5]\d",
        r"00\.00|24\.00"
    ]
    for pattern in hour_pattern:
        if re.search(pattern, text):
            return True
    return False


class Script:
    def scrape_grid(
        self,
        queries: list[str],
        coord_list: list[dict],
        zoom: float = 13.5,
        targets: int = 100,
    ) -> list[Place]:
        results: list[Place] = []
        sum_urls: list[str] = []

        user_data_dir = os.path.abspath("./chrome_profile")

        with sync_playwright() as p:
            context = p.chromium.launch_persistent_context(
                user_data_dir=user_data_dir,
                channel="chrome",
                headless=False,
                locale="id-ID",
                timezone_id="Asia/Makassar",
                args=[
                    "--disable-blink-features=AutomationControlled"
                ]
            )

            page = context.pages[0] if len(context.pages) > 0 else context.new_page()

            logging.info("Membuka Google Maps...")
            page.goto("https://www.google.com/maps", timeout=60000)

            input("\nIf logged in, please type [ENTER] to beggin scrapping scraping...\n")

            feed_selector = 'div[role="feed"]'

            # URL
            for query in queries:
                for coord in coord_list:
                    area_name = coord["nama"]
                    lat = coord["lat"]
                    lng = coord["lng"]
                    search_url = f"https://www.google.com/maps/search/{query.replace(' ', '+')}/@{lat},{lng},{zoom}z"

                    logging.info(f"--- Query: '{query}' | Area: {area_name} ---")
                    try:
                        page.goto(search_url, timeout=30000)
                        page.wait_for_timeout(3000)
                    except Exception:
                        continue

                    try:
                        page.wait_for_selector(feed_selector, timeout=8000)
                        page.hover(feed_selector)
                    except Exception:
                        continue

                    coord_urls = []
                    scroll_count = 0

                    while len(coord_urls) < targets and scroll_count < 12:
                        page.evaluate(f"""() => {{
                            const feed = document.querySelector('{feed_selector}');
                            if (feed) feed.scrollTop += 6000;
                        }}""")
                        time.sleep(2.0)

                        elements = page.locator(f'{feed_selector} a[href*="/maps/place/"]').all()
                        raw = [el.get_attribute("href") for el in elements if el.get_attribute("href")]
                        coord_urls = list(dict.fromkeys(raw))
                        scroll_count += 1

                        end_id = page.locator('span:has-text("Anda telah mencapai akhir daftar.")')
                        end_en = page.locator("span:has-text(\"You've reached the end of the list.\")")
                        if end_id.count() > 0 or end_en.count() > 0:
                            break

                    logging.info(f"Ditemukan {len(coord_urls)} link dari {area_name}")
                    sum_urls.extend(coord_urls)

            unique_urls = list(dict.fromkeys(sum_urls))
            logging.info(f"\nTOTAL URL UNIK TERKUMPUL: {len(unique_urls)} tempat. Mulai scraping detail...\n")

            # Scrap
            for idx, url in enumerate(unique_urls, 1):
                try:
                    page.goto(url, timeout=30000)
                    page.wait_for_timeout(2000)
                    
                    # Nama Tempat
                    name_el = page.locator("h1.DUwDvf")
                    nama = name_el.inner_text().strip() if name_el.count() > 0 else "Tanpa Nama"

                    if nama == "Tanpa Nama":
                        continue

                    # Alamat
                    addr_el = page.locator('button[data-item-id="address"]')
                    alamat = addr_el.inner_text().strip() if addr_el.count() > 0 else ""

                    # Jam Buka
                    hour_text = ""
                    try:
                        jam_btn = page.locator('button[data-item-id*="oh"], [data-item-id="oh"], div.MngA2e').first
                        
                        if jam_btn.count() > 0:
                            jam_btn.scroll_into_view_if_needed(timeout=2000)
                            teks_biasa = jam_btn.inner_text().replace("\n", " ").strip()
                            try:
                                jam_btn.click(force=True, timeout=2000)
                                page.wait_for_timeout(1000)
                            except Exception:
                                pass
                            
                            jadwal_el = page.locator('table.e2B3Kf, div[jsaction*="pane.openhours"]').first
                            jadwal_full = jadwal_el.inner_text().replace("\n", " ") if jadwal_el.count() > 0 else ""
                            
                            hour_text = f"{teks_biasa} {jadwal_full}".strip()
                        else:
                            status_el = page.locator('span.ZDu9vd, span.m6QErb, div.GU2X3b').first
                            if status_el.count() > 0:
                                hour_text = status_el.inner_text().replace("\n", " ").strip()
                    except Exception:
                        pass

                    if not hour_text:
                        hour_text = "Info jam tidak tersedia"

                    # FILTER

                    if hour_text != "Info jam tidak tersedia" and not hour_open_check(hour_text, nama):
                        continue

                    if not hour_text:
                        hour_text = "Info jam tidak tersedia"

                    if hour_text != "Info jam tidak tersedia" and not hour_open_check(hour_text, nama):
                        logging.info(f"[{idx}/{len(unique_urls)}]{nama} tutup Sebelum Jam 23:00.")
                        continue

                    # Harga
                    price_el = page.locator('span:has-text("Rp"), span.m6QErb span:has-text("$$")')
                    price_text = price_el.first.inner_text().strip() if price_el.count() > 0 else "Tidak ada data harga"

                    lat_val, lng_val = None, None
                    current_url = page.url

                    coords = re.search(r"!3d(-?\d+\.\d+)!4d(-?\d+\.\d+)", current_url)
                    if coords:
                        lat_val = float(coords.group(1))
                        lng_val = float(coords.group(2))
                    else:
                        meta_el = page.locator('meta[itemprop="image"]')
                        if meta_el.count() > 0:
                            meta_content = meta_el.first.get_attribute("content") or ""
                            meta_coords = re.search(r"center=(-?\d+\.\d+)%2C(-?\d+\.\d+)", meta_content)
                            if meta_coords:
                                lat_val = float(meta_coords.group(1))
                                lng_val = float(meta_coords.group(2))

                    if lat_val and lng_val:
                        results.append(
                            Place(
                                nama_tempat=nama,
                                alamat=alamat,
                                buka_sampai=hour_text,
                                harga=price_text,
                                lat=lat_val,
                                lng=lng_val,
                            )
                        )
                        logging.info(f"[{idx}/{len(unique_urls)}] [Berresult
                        ] {nama} ({lat_val}, {lng_val}) | Harga: {price_text}")
                    else:
                        logging.warning(f"[{idx}/{len(unique_urls)}] Gagal membaca koordinat: {nama}")

                except Exception as e:
                    logging.warning(f"Error {url}: {e}")
                    continue

            context.close()
            return results


def import_to_geojson(data_list: list[Place], filename="coordinate.geojson"):
    features = []
    for item in data_list:
        features.append({
            "type": "Feature",
            "properties": {
                "nama": item.nama_tempat,
                "alamat": item.alamat,
                "buka_sampai": item.buka_sampai,
                "harga": item.harga,
                "latitude": item.lat,
                "longitude": item.lng,
            },
            "geometry": {
                "type": "Point",
                "coordinates": [item.lng, item.lat],
            },
        })

    geojson_data = {"type": "FeatureCollection", "features": features}

    with open(filename, "w", encoding="utf-8") as f:
        json.dump(geojson_data, f, indent=2, ensure_ascii=False)

    print(f"\nSelesai! Berresult
     menyimpan {len(features)} titik lokasi ke {filename}")


if __name__ == "__main__":
    scraper = Script()

    titik_pencarian = [
        {"nama": "Banjarmasin Tengah/Utara", "lat": -3.3194, "lng": 114.5937},
        {"nama": "Banjarmasin Selatan", "lat": -3.3550, "lng": 114.6050},
        {"nama": "Banjarbaru", "lat": -3.4410, "lng": 114.8300},
        {"nama": "Martapura", "lat": -3.4120, "lng": 114.8520},
    ]

    query_list = [
        "tempat makan buka 24 jam",
        "kuliner malam",
        "warung buka 24 jam",
        "cafe buka malam",
        "makan malam",
        "mie gacoan"
    ]

    result
     = scraper.scrape_grid(
        queries=query_list,
        coord_list=titik_pencarian,
        zoom=13.5,
        targets=50,
    )

    import_to_geojson(result
    , filename="coordinate.geojson")