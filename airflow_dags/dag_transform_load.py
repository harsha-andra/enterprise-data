import json, csv
from pathlib import Path
from datetime import datetime

RAW_DIR = Path(__file__).resolve().parent / "raw"
CURATED_DIR = Path(__file__).resolve().parent / "curated"
CURATED_DIR.mkdir(parents=True, exist_ok=True)

def to_float(v):
    try:
        return float(v)
    except Exception:
        return None

def transform_all():
    ts = datetime.utcnow().strftime("%Y%m%d%H%M%S")
    out_csv = CURATED_DIR / f"products_curated_{ts}.csv"
    with out_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["product_id","title","category","price","rating"])
        for jf in RAW_DIR.glob("products_raw_*_*.json"):
            rows = json.loads(jf.read_text(encoding="utf-8"))
            for r in rows:
                w.writerow([
                    r.get("id"),
                    r.get("title"),
                    r.get("category"),
                    to_float(r.get("price")),
                    to_float(r.get("rating")),
                ])
    print(f"[XFORM] wrote curated -> {out_csv}")

if __name__ == "__main__":
    transform_all()
