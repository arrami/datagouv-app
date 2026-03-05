import requests
import json

def rechercher():
    print("EXPLORATEUR DATA.GOUV.FR")
    print("=" * 50)

    while True:
        try:
            sujet = input("\nRecherche (ou 'quit') : ").strip()

            if sujet.lower() in ['quit', 'exit', 'q']:
                print("Au revoir !")
                break

            if not sujet:
                continue

            print("Recherche en cours...")

            # URL sans espace final
            url = "https://www.data.gouv.fr/api/1/datasets"
            params = {
                "q": sujet,
                "page_size": 5
            }

            response = requests.get(url, params=params, timeout=15)

            # Afficher URL pour debug
            # print("URL: " + response.url)

            if response.status_code == 400:
                print("Erreur 400: Requete invalide")
                print("Essayez un autre mot-cle")
                continue

            if response.status_code != 200:
                print("Status HTTP : " + str(response.status_code))
                continue

            try:
                data = response.json()
                datasets = data.get("data", [])
            except json.JSONDecodeError:
                print("Erreur: reponse non valide")
                continue

            if datasets:
                print("\n[" + str(len(datasets)) + " resultat(s) trouve(s)]\n")
                for i, ds in enumerate(datasets, 1):
                    titre = ds.get('title', 'Sans titre')
                    page = ds.get('page', '')
                    desc = ds.get('description', '')
                    if desc:
                        desc = desc[:100] + "..."
                    else:
                        desc = "Pas de description"

                    print(str(i) + ". " + titre)
                    print("   Description: " + desc)
                    print("   Lien: " + page)
                    print()
            else:
                print("Aucun resultat trouve")
                print("Essayez: transport, energie, sante")

        except Exception as e:
            print("Erreur: " + str(type(e).__name__))
            print("   Details: " + str(e))

if __name__ == "__main__":
    rechercher()