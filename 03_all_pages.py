import requests

url = "https://api.gleif.org/api/v1/lei-records"

all_companies = []

for page in range(1, 5):
    params = {
        "filter[entity.legalAddress.country]": "DE",
        "filter[entity.category]": "GENERAL",
        "filter[entity.status]": "ACTIVE",
        "page[size]": "50",
        "page[number]": page,
    }

    response = requests.get(url, params=params)
    companies = response.json()["data"]

    all_companies = all_companies + companies

    first_name = companies[0]["attributes"]["entity"]["legalName"]["name"]
    print("page", page, "gave", len(companies), "| first:", first_name)

print("collected in total:", len(all_companies))