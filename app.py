import streamlit as st
import json
import os
import uuid
# =====================================
# GESTION DES ANNONCES
# =====================================

FICHIER_ANNONCES = "annonces.json" 

def charger_annonces():

    if os.path.exists(FICHIER_ANNONCES): 

        try:
            with open(FICHIER_ANNONCES, "r", encoding="utf-8") as fichier:

                contenu = fichier.read().strip()

                if not contenu:
                    return []

                annonces = json.loads(contenu)

                if isinstance(annonces, list):
                    return annonces

                return []

        except (json.JSONDecodeError, OSError):
            return []

    return []


    


def sauvegarder_annonces(annonces):

    with open(FICHIER_ANNONCES, "w", encoding="utf-8") as fichier:
        json.dump(
            annonces,
            fichier,
            ensure_ascii=False,
            indent=4
        )

st.set_page_config(
    page_title="VenteLien",
    page_icon="🤝",
    layout="wide"
)

st.markdown("""
<style>

.stApp {
    background-color: #f7faf9;
}

h1, h2, h3 {
    color: #12355b;
}

.stButton > button {
    background-color: #009b72;
    color: white;
    border-radius: 10px;
    border: none;
}

</style>
""", unsafe_allow_html=True)

col1, col2 = st.columns([3, 1])


with col1:
    st.title("🤝 VenteLien")
    st.caption("Les vendeurs et les clients se rencontrent.")

st.divider()

st.header("Trouvez, achetez, vendez avec VenteLien !")

st.write(
    "Découvrez les produits et services "
    "proposés partout en France."
)

mode = st.radio(
    "Que souhaitez-vous faire ?",
    [
        "🔎 Je cherche un produit",
        "🛍️ Je souhaite vendre"
    ],
    horizontal=True
)

st.divider()

# =====================================
# ESPACE CLIENT
# =====================================

recherche = ""
categorie = "Toutes les catégories"

if mode == "🔎 Je cherche un produit":

    st.subheader("🔎 Rechercher un produit")

    recherche = st.text_input(
        "Que recherchez-vous ?",
        placeholder="Exemple : sac à main, chaussures..."
    )

    categories = [
        "Toutes les catégories",
        "Mode",
        "Maison",
        "Électronique",
        "Services",
        "Automobile",
        "Immobilier",
        "Autres"
    ]

    categorie = st.selectbox(
        "Choisissez une catégorie",
        categories
    )

# =====================================
# ESPACE VENDEUR
# =====================================

else:

    st.subheader("🛍️ Publier une annonce")

    with st.form("form_publication"):

        nom = st.text_input("Nom du produit ou service")

        categorie_annonce = st.selectbox(
            "Catégorie",
            [
                "Mode",
                "Maison",
                "Électronique",
                "Services",
                "Automobile",
                "Immobilier",
                "Autres"
            ]
        )

        prix = st.number_input(
            "Prix en euros",
            min_value=0.0,
            step=1.0
        )

        ville = st.text_input("Ville")

        description = st.text_area("Description")

        photo = st.file_uploader(
            "📸 Ajouter une photo du produit",
            type=["jpg", "jpeg", "png", "webp"]
        )

        email = st.text_input("Votre adresse email")

        publier = st.form_submit_button(
            "Publier mon annonce"
        )

        if publier:

            if nom and ville and description and email:

                photo_path = None

                if photo is not None:

                    os.makedirs("images", exist_ok=True)

                    extension = os.path.splitext(photo.name)[1]

                    nom_photo = f"{uuid.uuid4().hex}{extension}"

                    photo_path = os.path.join("images", nom_photo)

                    with open(photo_path, "wb") as fichier:
                        fichier.write(photo.getvalue())

                nouvelles_annonces = charger_annonces()

                nouvelles_annonces.append({
                    "nom": nom,
                    "prix": prix,
                    "ville": ville,
                    "categorie": categorie_annonce,
                    "description": description,
                    "email": email,
                    "emoji": "🛍️",
                    "photo": photo_path
                })

                sauvegarder_annonces(nouvelles_annonces)

                st.success("Votre annonce a été enregistrée !")

                st.rerun()

            else:

                st.error("Veuillez remplir tous les champs.")


annonces = charger_annonces() + [
    {
        "nom": "Canapé 3 places",
        "prix": 250,
        "ville": "Paris",
        "categorie": "Maison",
        "emoji": "🛋️"
    },
    {
        "nom": "iPhone 14",
        "prix": 650,
        "ville": "Lyon",
        "categorie": "Électronique",
        "emoji": "📱"
    },
    {
        "nom": "Vélo tout terrain",
        "prix": 180,
        "ville": "Toulouse",
        "categorie": "Autres",
        "emoji": "🚲"
    },
    {
        "nom": "Robot cuiseur",
        "prix": 350,
        "ville": "Marseille",
        "categorie": "Maison",
        "emoji": "🍳"
    }
]

st.subheader("🛍️ Dernières annonces")


resultats = []

for annonce in annonces:

    correspond_recherche = (
        recherche.lower() in annonce["nom"].lower()
        or recherche.lower() in annonce["ville"].lower()
    )

    correspond_categorie = (
        categorie == "Toutes les catégories"
        or categorie == annonce["categorie"]
    )

    if correspond_recherche and correspond_categorie:
        resultats.append(annonce)

if not resultats:

    st.info("Aucune annonce trouvée.")

else:

    for i in range(0, len(resultats), 4):

        colonnes = st.columns(4)

        for j, annonce in enumerate(
            resultats[i:i + 4]
        ):

            with colonnes[j]:

                with st.container(border=True):

                    if annonce.get("photo") and os.path.exists(annonce["photo"]):

                      st.image(
                         annonce["photo"],
                         use_container_width=True
    )

                    else:

                       st.title(annonce["emoji"])

                    st.subheader(annonce["nom"])

                    st.success(
                        f"{annonce['prix']} €"
                    )

                    st.write(
                        f"📍 {annonce['ville']}"
                    )

st.divider()

st.subheader("Pourquoi choisir VenteLien ?")

col1, col2, col3 = st.columns(3)

with col1:
    st.write("🤝 Contact direct")

with col2:
    st.write("📍 Partout en France")

with col3:
    st.write("🛍️ Tous les produits")
