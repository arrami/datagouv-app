import requests
import json

print("TEST DE CONNEXION API DATA.GOUV.FR")
print("=" * 60)

# Test 1 : Connexion basique
print("\nTest 1: Test de connexion...")
try:
    response = requests.get("https://www.data.gouv.fr/api/1/datasets/",
                          params={"q": "transport", "page_size": 1},
                          timeout=15)
    print(f"   Status code : {response.status_code}")
    print(f"   Content-Type : {response.headers.get('Content-Type')}")

    if response.status_code == 200:
        data = response.json()
        print(f"   Connexion OK !")
        print(f"   Nombre de resultats : {len(data.get('data', []))}")

        if data.get('data'):
            print(f"\n   Premier resultat :")
            print(f"   Titre : {data['data'][0].get('title')}")
            print(f"   URL : {data['data'][0].get('page')}")
    else:
        print(f"   Erreur HTTP : {response.status_code}")
        print(f"   Reponse : {response.text[:200]}")

except requests.exceptions.Timeout:
    print("   Timeout - La requete a pris trop de temps")
except requests.exceptions.ConnectionError:
    print("   Erreur de connexion - Verifiez votre connexion internet")
except Exception as e:
    print(f"   Erreur : {type(e).__name__} - {e}")

# Test 2 : Acces direct sans parametres
print("\nTest 2: Test sans parametres de recherche...")
try:
    response = requests.get("https://www.data.gouv.fr/api/1/datasets/",
                          params={"page_size": 2},
                          timeout=10)
    if response.status_code == 200:
        data = response.json()
        print(f"   {len(data.get('data', []))} datasets recuperes")
        for ds in data.get('data', []):
            print(f"   - {ds.get('title')}")
except Exception as e:
    print(f"   Erreur : {e}")

print("\n" + "=" * 60)
print("Test termine !")