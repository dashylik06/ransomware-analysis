import os, time, sqlite3, requests, pandas as pd
from dotenv import load_dotenv
from openpyxl.utils import get_column_letter
load_dotenv()
BASE_URL = "https://api.ransomware.live/v2"
API_TOKEN = os.getenv("RANSOMWARE_API_TOKEN", "")
HEADERS = {"accept": "application/json", "User-Agent": "Mozilla/5.0"}
if API_TOKEN: HEADERS["Authorization"] = f"Bearer {API_TOKEN}"
def _request(url):
    params = {"token": API_TOKEN} if API_TOKEN else {}
    try:
        r = requests.get(url, params=params, headers=HEADERS, timeout=30)
        return r.json() if r.status_code == 200 else []
    except: return []
def fetch_by_year(year):
    data = _request(f"{BASE_URL}/victims/{year}")
    return (data.get("victims") or data.get("data") or []) if isinstance(data, dict) else (data or [])
def parse_record(item, default_year):
    if not isinstance(item, dict): return None
    date_val = item.get("attackdate") or item.get("published") or item.get("discovered") or f"{default_year}-01-01"
    return {
        "Жертва": item.get("victim") or item.get("post_title") or item.get("name"),
        "Группа": item.get("group") or item.get("group_name"),
        "Дата атаки": str(date_val)[:10],
        "Страна": item.get("country"),
        "Отрасль": item.get("sector") or item.get("activity") or item.get("industry") or "Not Found",
        "Описание": item.get("description"),
        "Сайт компании": item.get("website"),
        "Ссылка на пост": item.get("claim_url"),
        "Скриншот": item.get("screenshot"),
        "Инфостилер": str(item.get("infostealer")) if item.get("infostealer") else None
    }
def main():
    print("Сбор данных 2022-2026...")
    all_rows = []
    for year in range(2022, 2027):
        print(f"Год {year}...")
        all_rows.extend([parse_record(i, year) for i in fetch_by_year(year) if parse_record(i, year)])
        time.sleep(0.8)
    df = pd.DataFrame(all_rows).dropna(axis=1, how='all')
    df = df.drop_duplicates(subset=["Жертва", "Группа", "Дата атаки"])
    df["Дата атаки"] = pd.to_datetime(df["Дата атаки"], errors="coerce").fillna(pd.Timestamp("2024-01-01")).dt.strftime('%Y-%m-%d')
    df = df.sort_values(by="Дата атаки", ascending=False).reset_index(drop=True)
    conn = sqlite3.connect("ransomware.db")
    df.to_sql("victims", conn, if_exists="replace", index=False)
    conn.close()
    writer = pd.ExcelWriter("ransomware_victims.xlsx", engine='openpyxl')
    df.to_excel(writer, index=False)
    for i, col in enumerate(df.columns):
        writer.sheets['Sheet1'].column_dimensions[get_column_letter(i+1)].width = min(max(df[col].astype(str).str.len().max(), len(str(col))) + 2, 50)
    writer.close()
    print(f"Готово! Собрано {len(df)} записей.")
if __name__ == "__main__": main()