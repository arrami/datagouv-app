import streamlit as st
import requests
import pandas as pd
import json

st.set_page_config(
    page_title="Data.gouv.fr Explorer",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Titre et description
st.title("Explorateur Data.gouv.fr")
st.markdown("Recherchez et explorez les donnees ouvertes francaises")

# Sidebar pour les options
with st.sidebar:
    st.header("Options de recherche")

    format_filter = st.selectbox(
        "Format de fichier",
        ["Tous", "CSV", "Excel", "JSON", "PDF"]
    )

    nb_resultats = st.slider("Nombre de resultats", 5, 50, 10)

    st.markdown("---")
    st.markdown("**A propos**")
    st.markdown("Application basee sur l'API data.gouv.fr")

# Zone de recherche principale
col1, col2 = st.columns([4, 1])

with col1:
    sujet = st.text_input(
        "Recherche",
        placeholder="Ex: transports, logement, energie, education...",
        label_visibility="collapsed"
    )

with col2:
    btn_recherche = st.button("Rechercher", use_container_width=True)

# Session state pour stocker les resultats
if 'datasets' not in st.session_state:
    st.session_state.datasets = []

# Execution de la recherche
if btn_recherche and sujet:
    with st.spinner("Recherche en cours..."):

        # Preparation des parametres
        params = {
            "q": sujet,
            "page_size": nb_resultats
        }

        # Ajout du filtre de format
        formats_map = {"CSV": "csv", "Excel": "xlsx", "JSON": "json", "PDF": "pdf"}
        if format_filter != "Tous" and format_filter in formats_map:
            params["format"] = formats_map[format_filter]

        try:
            response = requests.get(
                "https://www.data.gouv.fr/api/1/datasets",
                params=params,
                timeout=15
            )

            if response.status_code == 200:
                data = response.json()
                st.session_state.datasets = data.get("data", [])

                if not st.session_state.datasets:
                    st.warning("Aucun resultat trouve. Essayez d'autres mots-cles.")
            else:
                st.error("Erreur HTTP : " + str(response.status_code))

        except Exception as e:
            st.error("Erreur de connexion : " + str(e))

# Affichage des resultats
if st.session_state.datasets:
    datasets = st.session_state.datasets

    # Statistiques
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Resultats trouves", len(datasets))
    with col2:
        total_files = sum(len(ds.get('resources', [])) for ds in datasets)
        st.metric("Fichiers disponibles", total_files)
    with col3:
        orgs = [ds.get('organization') for ds in datasets if ds.get('organization')]
        orgs_uniques = len(set(org.get('name', '') for org in orgs if org))
        st.metric("Organisations", orgs_uniques)

    st.markdown("---")

    # Affichage detaille
    for i, ds in enumerate(datasets, 1):
        with st.expander(str(i) + ". " + ds.get('title', 'Sans titre'), expanded=(i==1)):

            col1, col2 = st.columns([3, 1])

            with col1:
                # Organisation - CORRECTION ICI
                org = ds.get('organization')
                if org:
                    st.markdown("**Organisation :** " + org.get('name', 'N/A'))
                else:
                    st.markdown("**Organisation :** N/A")

                # Description
                desc = ds.get('description', '')
                if not desc:
                    desc = 'Pas de description'
                st.markdown("**Description :**")
                st.write(desc[:300] + "..." if len(desc) > 300 else desc)

                # Metadonnees
                col_a, col_b = st.columns(2)
                with col_a:
                    last_mod = ds.get('last_modified', 'N/A')
                    if last_mod:
                        st.markdown("**Derniere MAJ :** " + str(last_mod)[:10])
                    else:
                        st.markdown("**Derniere MAJ :** N/A")
                with col_b:
                    freq = ds.get('frequency', 'N/A')
                    st.markdown("**Frequence :** " + str(freq) if freq else "N/A")

                # Resources (fichiers)
                resources = ds.get('resources', [])
                if resources:
                    st.markdown("**Fichiers disponibles (" + str(len(resources)) + ") :**")

                    for j, res in enumerate(resources, 1):
                        with st.container():
                            col_f1, col_f2, col_f3 = st.columns([3, 1, 1])
                            with col_f1:
                                st.text(str(j) + ". " + res.get('title', 'Fichier ' + str(j)))
                            with col_f2:
                                fmt = res.get('format', 'N/A')
                                st.text(str(fmt).upper() if fmt else 'N/A')
                            with col_f3:
                                url = res.get('url')
                                if url:
                                    st.link_button("Lien", url)

            with col2:
                # Bouton lien externe
                page = ds.get('page')
                if page:
                    st.link_button("Voir sur data.gouv.fr", page, use_container_width=True)

                # Nombre de ressources
                nb_resources = len(ds.get('resources', []))
                st.info(str(nb_resources) + " fichier(s)")

    # Section export
    st.markdown("---")
    st.subheader("Export des donnees")

    col1, col2 = st.columns(2)

    with col1:
        # Preparation des donnees pour export - CORRECTION ICI
        df_data = []
        for ds in datasets:
            # Gestion securisee de l'organisation
            org = ds.get('organization')
            org_name = org.get('name', '') if org else ''

            # Gestion securisee de la description
            desc = ds.get('description', '')
            desc = desc[:200] if desc else ''

            df_data.append({
                'Titre': ds.get('title', ''),
                'Organisation': org_name,
                'Description': desc,
                'Lien': ds.get('page', ''),
                'Nombre de fichiers': len(ds.get('resources', []))
            })

        df = pd.DataFrame(df_data)

        # Bouton telechargement CSV
        csv = df.to_csv(index=False, sep=';')
        st.download_button(
            label="Telecharger en CSV",
            data=csv,
            file_name="resultats_data_gouv.csv",
            mime="text/csv",
            use_container_width=True
        )

    with col2:
        # Affichage JSON brut
        if st.button("Voir les donnees JSON"):
            st.json(datasets)

# Instructions si pas de recherche
if not sujet and not st.session_state.datasets:
    st.markdown("---")
    st.info("Entrez un mot-cle pour commencer la recherche")

    st.markdown("### Exemples de recherches populaires :")

    exemples = [
        ("Transports", "Donnees sur les transports publics, routes, etc."),
        ("Logement", "Prix immobiliers, construction, etc."),
        ("Education", "Ecoles, universites, resultats scolaires"),
        ("Environnement", "Qualite de l'air, eau, climat"),
        ("Sante", "Hopitaux, maladies, statistiques sanitaires")
    ]

    cols = st.columns(len(exemples))
    for i, (titre, desc) in enumerate(exemples):
        with cols[i]:
            st.markdown("**" + titre + "**")
            st.caption(desc)