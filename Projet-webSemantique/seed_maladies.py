import requests

BACKEND = 'http://127.0.0.1:5000'

maladies = [
    {"name": "Grippe", "gravitéMaladie": "moyenne"},
    {"name": "Fievre", "gravitéMaladie": "faible"},
    {"name": "Toux", "gravitéMaladie": "faible"},
    {"name": "Diabete", "gravitéMaladie": "élevée"},
    {"name": "Hypertension", "gravitéMaladie": "élevée"},
    {"name": "Asthme", "gravitéMaladie": "moyenne"},
    {"name": "Bronchite", "gravitéMaladie": "moyenne"},
    {"name": "Covid19", "gravitéMaladie": "élevée"}
]

for m in maladies:
    try:
        r = requests.post(f"{BACKEND}/maladie", json=m, timeout=5)
        if r.status_code in (200,201):
            print(f"Created: {m['name']} ({r.status_code})")
        else:
            print(f"Failed to create {m['name']}: {r.status_code} - {r.text}")
    except Exception as e:
        print(f"Error creating {m['name']}: {e}")

# Fetch list of maladies to verify
try:
    r = requests.get(f"{BACKEND}/maladies", timeout=5)
    if r.status_code == 200:
        print('\nCurrent maladies:')
        for it in r.json():
            print('-', it.get('name'), '/', it.get('gravitéMaladie'))
    else:
        print('Failed to fetch maladies:', r.status_code, r.text)
except Exception as e:
    print('Error fetching maladies:', e)
