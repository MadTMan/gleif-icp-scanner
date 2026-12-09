import csv
import time

import requests

CSV_FILE = "scored_companies.csv"
SHORTLIST_CUTOFF = 70
BASE_URL = "https://api.hubapi.com/crm/objects/2026-09/companies"
SEARCH_PAUSE = 0.25


def load_key():
    with open(".env", encoding="utf-8") as f:
        for line in f:
            if "=" not in line:
                continue
            name, value = line.split("=", 1)
            if name.strip() == "HUBSPOT_SERVICE_KEY":
                return value.strip()
    raise SystemExit("No HUBSPOT_SERVICE_KEY line found in .env")


def read_shortlist():
    rows = []
    with open(CSV_FILE, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if int(row["score"]) >= SHORTLIST_CUTOFF:
                rows.append(row)
    return rows


def find_company_id(session, name):
    body = {
        "filterGroups": [
            {"filters": [{"propertyName": "name", "operator": "EQ", "value": name}]}
        ],
        "limit": 1,
    }
    response = session.post(BASE_URL + "/search", json=body)
    response.raise_for_status()
    results = response.json()["results"]
    if results:
        return results[0]["id"]
    return None


def properties_for(row):
    return {
        "name": row["name"],
        "city": row["city"],
        "icp_score": int(row["score"]),
        "description": f"GLEIF LEI {row['lei']}",
    }


def create_company(session, row):
    return session.post(BASE_URL, json={"properties": properties_for(row)})


def update_company(session, company_id, row):
    return session.patch(BASE_URL + "/" + company_id, json={"properties": properties_for(row)})

session = requests.Session()
session.headers.update({"Authorization": "Bearer " + load_key()})

shortlist = read_shortlist()
print(len(shortlist), "companies scored", SHORTLIST_CUTOFF, "or above")

created = 0
updated = 0
failed = 0

for row in shortlist:
    time.sleep(SEARCH_PAUSE)
    company_id = find_company_id(session, row["name"])

    if company_id is None:
        response = create_company(session, row)
        action, expected = "create", 201
    else:
        response = update_company(session, company_id, row)
        action, expected = "update", 200

    if response.status_code == expected:
        print(action, row["name"])
        if action == "create":
            created += 1
        else:
            updated += 1
    else:
        print("failed", response.status_code, response.text[:200])
        failed += 1

print()
print("created", created, "- updated", updated, "- failed", failed)