import streamlit as st
import pandas as pd
from datetime import date, timedelta
from pathlib import Path

st.set_page_config(page_title="MineCare", page_icon="⚙️", layout="wide")

DATA = Path("minecare_data.csv")
COLUMNS = ["id", "equipement", "type", "localisation", "statut", "temperature", "vibration", "heures", "derniere_maintenance", "prochaine_maintenance", "notes"]

def load_data():
    if DATA.exists():
        df = pd.read_csv(DATA)
        for c in COLUMNS:
            if c not in df.columns:
                df[c] = ""
        return df[COLUMNS]
    return pd.DataFrame([
        ["P-001", "Pompe centrifuge principale", "Pompe", "Atelier A", "En service", 68.0, 4.2, 1250, str(date.today()-timedelta(days=25)), str(date.today()+timedelta(days=5)), "Exemple de données à remplacer"],
        ["P-002", "Pompe de transfert", "Pompe", "Zone B", "À inspecter", 82.0, 7.8, 2140, str(date.today()-timedelta(days=60)), str(date.today()-timedelta(days=2)), "Exemple : vibration élevée"],
        ["M-001", "Moteur électrique", "Moteur", "Atelier A", "En service", 55.0, 2.1, 980, str(date.today()-timedelta(days=15)), str(date.today()+timedelta(days=15)), "Exemple de données à remplacer"],
    ], columns=COLUMNS)

def save_data(df):
    df.to_csv(DATA, index=False)

if "df" not in st.session_state:
    st.session_state.df = load_data()

df = st.session_state.df.copy()

st.sidebar.title("⚙️ MineCare")
page = st.sidebar.radio("Navigation", ["Tableau de bord", "Équipements", "Ajouter un équipement", "Maintenance", "Alertes", "Rapports"])
st.sidebar.caption("Prototype MVP — données de démonstration")

st.title("MineCare")
st.caption("Gestion de maintenance industrielle — prototype de démonstration")

if page == "Tableau de bord":
    today = date.today()
    dates = pd.to_datetime(df["prochaine_maintenance"], errors="coerce")
    overdue = (dates.dt.date < today).sum()
    soon = ((dates.dt.date >= today) & (dates.dt.date <= today + timedelta(days=7))).sum()
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Équipements", len(df))
    c2.metric("En service", int((df["statut"] == "En service").sum()))
    c3.metric("Maintenances en retard", int(overdue))
    c4.metric("À prévoir sous 7 jours", int(soon))
    st.subheader("État du parc")
    st.dataframe(df[["id", "equipement", "localisation", "statut", "prochaine_maintenance"]], use_container_width=True, hide_index=True)
    st.info("Les indicateurs de température et de vibration sont des saisies manuelles dans ce prototype. Ils ne proviennent pas de capteurs réels et ne constituent pas un diagnostic de sécurité.")

elif page == "Équipements":
    st.subheader("Parc d'équipements")
    search = st.text_input("Rechercher par nom, identifiant ou localisation")
    view = df.copy()
    if search:
        mask = view.astype(str).apply(lambda col: col.str.contains(search, case=False, na=False)).any(axis=1)
        view = view[mask]
    st.dataframe(view, use_container_width=True, hide_index=True)
    st.download_button("Télécharger les équipements (CSV)", view.to_csv(index=False).encode("utf-8"), "equipements_minecare.csv", "text/csv")
    if len(df):
        selected = st.selectbox("Équipement à modifier", df["id"].astype(str).tolist())
        row_index = df.index[df["id"].astype(str) == selected][0]
        row = df.loc[row_index]
        with st.form("edit_equipment"):
            name = st.text_input("Nom", str(row["equipement"]))
            location = st.text_input("Localisation", str(row["localisation"]))
            status = st.selectbox("Statut", ["En service", "À inspecter", "Hors service"], index=["En service", "À inspecter", "Hors service"].index(row["statut"]) if row["statut"] in ["En service", "À inspecter", "Hors service"] else 0)
            temp = st.number_input("Température (°C)", value=float(row["temperature"] or 0))
            vib = st.number_input("Vibration (mm/s)", value=float(row["vibration"] or 0), min_value=0.0)
            hours = st.number_input("Heures de fonctionnement", value=int(float(row["heures"] or 0)), min_value=0)
            next_date = st.date_input("Prochaine maintenance", value=pd.to_datetime(row["prochaine_maintenance"], errors="coerce").date() if pd.notna(pd.to_datetime(row["prochaine_maintenance"], errors="coerce")) else date.today())
            notes = st.text_area("Notes", str(row["notes"]))
            submitted = st.form_submit_button("Enregistrer les modifications")
            if submitted:
                st.session_state.df.loc[row_index, ["equipement","localisation","statut","temperature","vibration","heures","prochaine_maintenance","notes"]] = [name,location,status,temp,vib,hours,str(next_date),notes]
                save_data(st.session_state.df)
                st.success("Équipement mis à jour.")
                st.rerun()

elif page == "Ajouter un équipement":
    st.subheader("Enregistrer un équipement")
    with st.form("add_equipment", clear_on_submit=True):
        equipment_id = st.text_input("Identifiant unique (ex. P-003)")
        name = st.text_input("Nom de l'équipement")
        kind = st.selectbox("Type", ["Pompe", "Moteur", "Compresseur", "Convoyeur", "Autre"])
        location = st.text_input("Localisation")
        status = st.selectbox("Statut", ["En service", "À inspecter", "Hors service"])
        temp = st.number_input("Température (°C)", min_value=0.0, value=25.0)
        vib = st.number_input("Vibration (mm/s)", min_value=0.0, value=0.0)
        hours = st.number_input("Heures de fonctionnement", min_value=0, value=0)
        last = st.date_input("Dernière maintenance", value=date.today())
        next_date = st.date_input("Prochaine maintenance", value=date.today()+timedelta(days=30))
        notes = st.text_area("Notes")
        submitted = st.form_submit_button("Ajouter l'équipement")
        if submitted:
            if not equipment_id.strip() or not name.strip():
                st.error("L'identifiant et le nom sont obligatoires.")
            elif equipment_id.strip() in st.session_state.df["id"].astype(str).tolist():
                st.error("Cet identifiant existe déjà.")
            else:
                new_row = [equipment_id.strip(), name.strip(), kind, location, status, temp, vib, hours, str(last), str(next_date), notes]
                st.session_state.df.loc[len(st.session_state.df)] = new_row
                save_data(st.session_state.df)
                st.success("Équipement ajouté.")
                st.rerun()

elif page == "Maintenance":
    st.subheader("Planification des maintenances")
    maintenance = df[["id","equipement","localisation","derniere_maintenance","prochaine_maintenance","statut"]].copy()
    maintenance["prochaine_maintenance"] = pd.to_datetime(maintenance["prochaine_maintenance"], errors="coerce")
    maintenance = maintenance.sort_values("prochaine_maintenance")
    st.dataframe(maintenance, use_container_width=True, hide_index=True)
    st.caption("Pour modifier une date, ouvrez la rubrique Équipements et modifiez l'équipement concerné.")

elif page == "Alertes":
    st.subheader("Alertes indicatives")
    if df.empty:
        st.write("Aucun équipement enregistré.")
    else:
        for _, r in df.iterrows():
            messages = []
            try:
                if float(r["temperature"]) >= 80:
                    messages.append("Température élevée (seuil indicatif ≥ 80 °C)")
                if float(r["vibration"]) >= 7:
                    messages.append("Vibration élevée (seuil indicatif ≥ 7 mm/s)")
                due = pd.to_datetime(r["prochaine_maintenance"], errors="coerce")
                if pd.notna(due) and due.date() < date.today():
                    messages.append("Maintenance en retard")
            except (ValueError, TypeError):
                pass
            if messages:
                st.warning(f"{r['id']} — {r['equipement']}: " + " ; ".join(messages))
            else:
                st.success(f"{r['id']} — {r['equipement']}: aucune alerte selon les seuils de démonstration.")
    st.caption("Les seuils sont des exemples configurables, pas des limites constructeur. Vérifiez toujours les consignes du fabricant et les procédures HSE.")

elif page == "Rapports":
    st.subheader("Rapport du parc")
    st.write(f"Date du rapport : {date.today().isoformat()}")
    st.write(f"Nombre total d'équipements : {len(df)}")
    st.write(df["statut"].value_counts().rename_axis("Statut").reset_index(name="Nombre"))
    st.download_button("Exporter toutes les données (CSV)", df.to_csv(index=False).encode("utf-8"), "rapport_minecare.csv", "text/csv")

st.divider()
st.caption("MineCare MVP | Version initiale de démonstration. Avant un usage réel en entreprise : ajouter authentification, sauvegardes, base de données distante, gestion multi-utilisateurs, sécurité et validation technique des seuils.")
