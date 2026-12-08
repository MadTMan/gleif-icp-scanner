import requests

url = "https://api.gleif.org/api/v1/lei-records/984500C4FB7EE4794944"
response = requests.get(url, headers={"Accept": "application/vnd.api+json"})

print("status:", response.status_code)

entity = response.json()["data"]["attributes"]["entity"]

print("name:  ", entity["legalName"]["name"])
print("country:", entity["legalAddress"]["country"])
print("city:  ", entity["legalAddress"]["city"])
print("form:  ", entity["legalForm"]["id"])