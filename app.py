import requests
import json
import csv
import os

def rechercher_simple():
    """Recherche simple avec export CSV"""
    print("=" * 60)
    print("EXPLORATEUR DATA.GOUV.FR - VERSION COMPLETE")
    print("=" * 60)

    while True:
        try:
            print("\nMENU PRINCIPAL")
            print("1. Recherche simple")
            print("2. Recherche avec filtre de format")
            print("3. Quitter")

            choix_menu = input("\nVotre choix (1-3) : ").strip()

            if choix_menu == "3":
                print("Au revoir !")
                break

            if choix_menu == "1":
                sujet = input("\nRecherche (mot-cle) : ").strip()
                datasets = executer_recherche(sujet)

            elif choix_menu == "2":
                sujet = input("\nRecherche (mot-cle) : ").strip()
                print("\nFormats disponibles :")
                print("  1. CSV")
                print("  2. Excel")
                print("  3. JSON")
                print("  4. Tous formats")
                format_choix = input("Votre choix (1-4) : ").strip()

                formats = {"1": "csv", "2": "xlsx", "3": "json", "4": ""}
                format_selected = formats.get(format_choix, "")

                datasets = executer_recherche(sujet, format=format_selected)
            else:
                continue

            if datasets:
                afficher_resultats(datasets)

                # Menu post-recherche
                print("\nOPTIONS DISPONIBLES")
                print("1. Exporter en CSV")
                print("2. Telecharger les fichiers de donnees")
                print("3. Nouvelle recherche")
                print("4. Retour au menu principal")

                choix_post = input("\nVotre choix (1-4) : ").strip()

                if choix_post == "1":
                    exporter_csv(datasets, sujet)
                elif choix_post == "2":
                    telecharger_fichiers(datasets)
                elif choix_post == "4":
                    continue

        except KeyboardInterrupt:
            print("\n\nInterruption par l'utilisateur")
            break
        except Exception as e:
            print("Erreur inattendue : " + str(type(e).__name__))
            print("Details : " + str(e))

def executer_recherche(sujet, format=""):
    """Execute la recherche sur l'API"""
    if not sujet:
        print("Veuillez entrer un mot-cle")
        return []

    print("\nRecherche en cours...")

    url = "https://www.data.gouv.fr/api/1/datasets"
    params = {
        "q": sujet,
        "page_size": 10
    }

    if format:
        params["format"] = format

    try:
        response = requests.get(url, params=params, timeout=15)

        if response.status_code == 400:
            print("Erreur 400: Requete invalide")
            return []

        if response.status_code != 200:
            print("Status HTTP : " + str(response.status_code))
            return []

        data = response.json()
        datasets = data.get("data", [])

        if not datasets:
            print("Aucun resultat trouve")
            print("Essayez d'autres mots-cles : transport, energie, sante, logement")

        return datasets

    except requests.exceptions.Timeout:
        print("Timeout - La requete a pris trop de temps")
        return []
    except requests.exceptions.ConnectionError:
        print("Erreur de connexion - Verifiez votre internet")
        return []
    except Exception as e:
        print("Erreur : " + str(type(e).__name__))
        print("Details : " + str(e))
        return []

def afficher_resultats(datasets):
    """Affiche les resultats de facon lisible"""
    print("\n" + "=" * 60)
    print(str(len(datasets)) + " RESULTAT(S) TROUVE(S)")
    print("=" * 60)

    for i, ds in enumerate(datasets, 1):
        titre = ds.get('title', 'Sans titre')
        page = ds.get('page', '')
        desc = ds.get('description', '')
        org = ds.get('organization', {}).get('name', 'N/A')
        nb_resources = len(ds.get('resources', []))

        if desc:
            desc = desc[:150] + "..." if len(desc) > 150 else desc
        else:
            desc = "Pas de description"

        print("\n" + str(i) + ". " + titre)
        print("   Organisation : " + org)
        print("   Description : " + desc)
        print("   Fichiers disponibles : " + str(nb_resources))
        print("   Lien : " + page)
        print("-" * 60)

def exporter_csv(datasets, sujet):
    """Exporte les resultats en fichier CSV"""
    nom_fichier = "resultats_data_gouv_" + sujet.replace(" ", "_")[:30] + ".csv"

    try:
        with open(nom_fichier, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f, delimiter=';')

            # En-tetes
            writer.writerow(['Titre', 'Organisation', 'Description', 'Lien', 'Nombre de fichiers'])

            # Donnees
            for ds in datasets:
                writer.writerow([
                    ds.get('title', ''),
                    ds.get('organization', {}).get('name', ''),
                    ds.get('description', ''),
                    ds.get('page', ''),
                    len(ds.get('resources', []))
                ])

        print("\nFichier CSV cree : " + nom_fichier)
        print("Ouverture automatique...")

        # Ouverture automatique du fichier
        os.startfile(nom_fichier)

    except Exception as e:
        print("Erreur lors de l'export : " + str(e))

def telecharger_fichiers(datasets):
    """Telecharge les fichiers de donnees associes aux datasets"""
    print("\nTELECHARGEMENT DES FICHIERS")
    print("=" * 60)

    # Creation du dossier de telechargement
    dossier = "downloads_data_gouv"
    if not os.path.exists(dossier):
        os.makedirs(dossier)
        print("Dossier cree : " + dossier)

    print("\nCombien de datasets voulez-vous explorer ? (max 5)")
    try:
        nb_datasets = int(input("Nombre (1-5) : "))
        nb_datasets = min(nb_datasets, min(5, len(datasets)))
    except:
        nb_datasets = 3

    total_telecharges = 0

    for i, ds in enumerate(datasets[:nb_datasets]):
        print("\n[" + str(i+1) + "/" + str(nb_datasets) + "] " + ds.get('title', 'Sans titre')[:50])

        try:
            # Recupere les details du dataset (resources)
            ds_id = ds.get('id')
            if not ds_id:
                print("  ID non disponible, passe...")
                continue

            url_detail = "https://www.data.gouv.fr/api/1/datasets/" + ds_id + "/"
            resp = requests.get(url_detail, timeout=10)

            if resp.status_code != 200:
                print("  Impossible de recuperer les details")
                continue

            detail = resp.json()
            resources = detail.get('resources', [])

            if not resources:
                print("  Aucun fichier disponible")
                continue

            print("  " + str(len(resources)) + " fichier(s) disponible(s)")

            # Telecharge le premier fichier (ou tous si petit)
            for j, res in enumerate(resources[:2]):  # Limite a 2 fichiers par dataset
                titre_fichier = res.get('title', 'fichier_' + str(j))
                url_fichier = res.get('url')
                format_fichier = res.get('format', 'inconnu')

                if not url_fichier:
                    continue

                # Nom du fichier
                nom_fichier = titre_fichier.replace(" ", "_").replace("/", "_")
                nom_fichier = nom_fichier[:80] + "." + format_fichier.lower()
                chemin_complet = os.path.join(dossier, nom_fichier)

                print("  Telechargement : " + titre_fichier[:40])

                try:
                    resp_fichier = requests.get(url_fichier, timeout=60)

                    if resp_fichier.status_code == 200:
                        with open(chemin_complet, 'wb') as f:
                            f.write(resp_fichier.content)

                        taille = len(resp_fichier.content) / 1024  # En Ko
                        print("    -> Sauvegarde : " + nom_fichier[:50] + " (" + str(int(taille)) + " Ko)")
                        total_telecharges += 1
                    else:
                        print("    -> Echec du telechargement")

                except Exception as e:
                    print("    -> Erreur : " + str(e))

        except Exception as e:
            print("  Erreur lors du traitement : " + str(e))

    print("\n" + "=" * 60)
    print("TELECHARGEMENT TERMINE")
    print("Total fichiers telecharges : " + str(total_telecharges))
    print("Dossier : " + os.path.abspath(dossier))
    print("=" * 60)

if __name__ == "__main__":
    rechercher_simple()