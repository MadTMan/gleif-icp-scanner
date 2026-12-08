import requests
import json

response = requests.get("https://api.gleif.org/api/v1/lei-records/894500VOH0ODK82QH537")
data = response.json()

print("level 1:", list(data.keys()))
print("level 2:", list(data["data"].keys()))
print("level 3:", list(data["data"]["attributes"].keys()))
print("level 4:", list(data["data"]["attributes"]["entity"].keys()))

# print(json.dumps(data["data"]["attributes"]["entity"]["legalAddress"], indent=2))
print(json.dumps(data["data"]["attributes"]["entity"]["status"], indent=2))
print(json.dumps(data["data"]["attributes"]["entity"]["legalForm"], indent=2))