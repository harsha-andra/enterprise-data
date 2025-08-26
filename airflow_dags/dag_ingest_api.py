import os, json, time, requests
from datetime import datetime
from pathlib import Path

RAW_DIR = Path(__file__).resolve().parent / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

API_BASE = os.environ.get("PRODUCTS_API_BASE", "https://dummyjson.com")
PAGE_SIZE = int(os.environ.get("PAGE_SIZE", "100"))  # dummyjson supports limit/skip
SLEEP_MS  = int(os.environ.get("API_SLEEP_MS", "150"))  # be polite between calls

def fetch_json(url):
    r = requests.get(url, timeout=30)
    r.raise_for_status()
    return r.json()

def ingest_all_categories():
    ts = datetime.utcnow().strftime("%Y%m%d%H%M%S")

    # 1) list all categories
    cats = fetch_json(f"{API_BASE}/products/categories")
    # cats is usually a list of strings e.g. ["beauty","fragrances",...]

    for cat in cats:
        # 2) paginate products for each category
        skip = 0
        all_rows = []
        while True:
            url = f"{API_BASE}/products/category/{cat}?limit={PAGE_SIZE}&skip={skip}"
            data = fetch_json(url)
            items = data.get("products", [])
            if not items:
                break
            all_rows.extend(items)
            if len(items) < PAGE_SIZE:
                break
            skip += PAGE_SIZE
            time.sleep(SLEEP_MS/1000.0)

        if not all_rows:
            continue

        # 3) write raw file per category
        out = RAW_DIR / f"products_raw_{cat}_{ts}.json"
        with out.open("w", encoding="utf-8") as f:
            json.dump(all_rows, f, ensure_ascii=False)
        print(f"[INGEST] wrote {len(all_rows)} items -> {out}")

if __name__ == "__main__":
    ingest_all_categories()
