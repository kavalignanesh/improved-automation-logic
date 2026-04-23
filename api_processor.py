username = input("Enter GitHub username: ")
import requests
import json

username = "kavalignanesh"
url = f"https://api.github.com/users/{username}"

try:
    response = requests.get(url)
    response.raise_for_status()
    data = response.json()

    result = {
        "Username": data["login"],
        "Followers": data["followers"],
        "Public Repos": data["public_repos"]
    }

    print(result)

    with open("output.json", "w") as file:
        json.dump(result, file, indent=4)

    print("Data saved successfully 🚀")
print(f"Fetched data for {username}")
except Exception as e:
    print("Error:", e)
