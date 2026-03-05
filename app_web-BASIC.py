import streamlit as st
import requests
import pandas as pd

st.set_page_config(page_title="Data.gouv.fr Explorer", layout="wide")
st.title("Explorateur Data.gouv.fr")

sujet = st.text_input("Rechercher un jeu de donnees :", placeholder="ex: transports, logement...")

if st.button("Rechercher"):
    if sujet:
        with st.spinner("Recherche en cours..."):
            response = requests.get(
                "https://www.data.gouv.fr/api/1/datasets/",
                params={"q": sujet, "page_size": 10},
                timeout=15
            )

            if response.status_code == 200:
                datasets = response.json().get("data", [])

                if datasets:
                    st.success(str(len(datasets)) + " resultats trouves")

                    # Tableau interactif
                    df_data = []
                    for ds in datasets:
                        df_data.append({
                            'Titre': ds.get('title'),
                            'Organisation': ds.get('organization', {}).get('name', 'N/A'),
                            'Lien': ds.get('page')
                        })

                    df = pd.DataFrame(df_data)
                    st.dataframe(df, use_container_width=True)

                    # Bouton download CSV
                    csv = df.to_csv(index=False)
                    st.download_button(
                        label="Telecharger en CSV",
                        data=csv,
                        file_name="resultats.csv",
                        mime="text/csv"
                    )
                else:
                    st.warning("Aucun resultat")
    else:
        st.error("Entrez un mot-cle")