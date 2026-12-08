import requests


url = "https://api.gleif.org/api/v1/lei-records"
params = {
    "filter[entity.legalAddress.country]": "DE",
    "page[size]": "50",
    "page[number]": "1",
    "filter[entity.status]": "ACTIVE",
    "filter[entity.category]": "GENERAL",
}
response = requests.get(url, params=params)
print("status:", response.status_code)

companies = response.json()["data"]
print("got back:", len(companies), "companies")

for c in companies:
    entity = c["attributes"]["entity"]
    name = entity["legalName"]["name"]
    status = entity["status"]
    founded = entity.get("creationDate")
    print(str(status), str(founded)[:10], "|", name)