# Explorateur Data.gouv.fr

Application Python pour rechercher et explorer les données ouvertes françaises sur data.gouv.fr.

## Fonctionnalités

- **Recherche simplifiée** : Trouvez des jeux de données par mot-clé
- **Filtres avancés** : Filtrez par format (CSV, Excel, JSON, PDF)
- **Deux interfaces** :
  - Version console : interface en ligne de commande
  - Version web : interface graphique moderne avec Streamlit
- **Export CSV** : Téléchargez les résultats de recherche
- **Téléchargement automatique** : Récupérez les fichiers de données
- **Affichage détaillé** : Visualisez les métadonnées complètes

## Installation

### Prérequis
- Python 3.8 ou supérieur
- pip (gestionnaire de paquets Python)
- Connexion internet

### Étapes

1. **Ouvrez PowerShell dans le dossier du projet**

2. **Créez l'environnement virtuel**
   ```powershell
   python -m venv venv
   venv\Scripts\activate

3. **Installez les dépendances**
    ```powershell
    pip install -r requirements.txt


## Utilisation

1. **Version Console**

    ```powershell
     python app.py

2. **Version Web**

    ```powershell
    streamlit run app_web.py


## Exemples de recherches

- établissements scolaires Lyon
- transports publics
- logement immobilier
- éducation nationale

## Structure
- app.py : Application console
- app_web.py : Application web Streamlit
- requirements.txt : Dépendances Python



## Documentation

- API data.gouv.fr : https://www.data.gouv.fr/fr/apidoc/
- Streamlit : https://docs.streamlit.io/
- Licence : MIT License
- Auteur : Stéphane ARRAMI