import datetime as dt

import requests

from scoring import score

URL = "https://api.gleif.org/api/v1/lei-records"
PAGES = 4
PAGE_SIZE = 50
SHORTLIST_CUTOFF = 70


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
scored = []

for page in range(1, PAGES + 1):
    for company in fetch_page(page):
        entity = company["attributes"]["entity"]
        name = entity["legalName"]["name"]
        founded = entity.get("creationDate")
        points = score(name, founded, today)
        scored.append((points, str(founded)[:10], name))
    print("page", page, "done - running total", len(scored))

scored.sort(reverse=True)

print()
print("top 20 of", len(scored), "companies")
for points, founded, name in scored[:20]:
    print(f"{points:3d}  {founded}  {name}")

shortlist = [row for row in scored if row[0] >= SHORTLIST_CUTOFF]
print()
print("scored", SHORTLIST_CUTOFF, "or above:", len(shortlist), "of", len(scored))