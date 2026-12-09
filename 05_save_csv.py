import csv
import datetime as dt

import requests

from scoring import score

URL = "https://api.gleif.org/api/v1/lei-records"
PAGES = 4
PAGE_SIZE = 50
OUTPUT_FILE = "scored_companies.csv"


def fetch_page(page):
    params = {
        "filter[entity.legalAddress.country]": "DE",
        "filter[entity.category]": "GENERAL",
        "filter[entity.status]": "ACTIVE",
        "page[size]": PAGE_SIZE,
        "page[number]": page,
    }
    response = requests.get(URL, params=params)
    response.raise_for_status()
    return response.json()["data"]


today = dt.date.today()
rows = []

for page in range(1, PAGES + 1):
    for company in fetch_page(page):
        entity = company["attributes"]["entity"]
        name = entity["legalName"]["name"]
        founded = entity.get("creationDate")
        rows.append((
            score(name, founded, today),
            company["id"],
            name,
            str(founded)[:10],
            entity["legalAddress"]["city"],
        ))
    print("page", page, "done")

rows.sort(reverse=True)

with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["score", "lei", "name", "founded", "city"])
    writer.writerows(rows)

print("wrote", len(rows), "rows to", OUTPUT_FILE)