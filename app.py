import streamlit as st
from supabase import create_client 

supabase = create_client( 
    st.secrets["SUPABASE_URL"],
    st.secrets["SUPABASE_KEY"]
) 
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

if mode == "🛍️ Je souhaite vendre":

    st.subheader("🛍️ Publier une annonce")

    with st.form("formulaire_annonce"):

        titre = st.text_input("Nom du produit ou service")
        description = st.text_area("Description")

        prix = st.number_input(
            "Prix (€)",
            min_value=0.0,
            step=1.0
        )

        ville = st.text_input("Ville")

        photo = st.file_uploader(
            "Photo du produit",
            type=["jpg", "jpeg", "png"]
        )

        publier = st.form_submit_button("Publier mon annonce")

    if publier:
        if titre and description and ville:

            try:
                nouvelle_annonce = {
                    "titre": titre,
                    "description": description,
                    "prix": prix,
                    "ville": ville,
                    "photo_url": None
                }

                if photo is not None:
                    import uuid

                    nom_photo = (
                        f"{uuid.uuid4()}.{photo.name.split('.')[-1]}"
                    )

                    supabase.storage.from_(
                        "photos-annonces"
                    ).upload(
                        nom_photo,
                        photo.getvalue(),
                        {"content-type": photo.type}
                    )

                    nouvelle_annonce["photo_url"] = (
                        supabase.storage.from_(
                            "photos-annonces"
                        ).get_public_url(nom_photo)
                    )

                supabase.table("annonces").insert(
                    nouvelle_annonce
                ).execute()

                st.success("Votre annonce a été publiée avec succès !")
                st.rerun()

            except Exception as e:
                st.error(f"Erreur lors de la publication : {e}")

        else:
            st.warning(
                "Veuillez remplir le titre, la description et la ville."
            )

    
         # AFFICHAGE DES DERNIÈRES ANNONCES


# AFFICHAGE DES DERNIÈRES ANNONCES

st.divider()

st.subheader("🛍️ Dernières annonces")

try:
    resultat = supabase.table("annonces") \
        .select("*") \
        .order("created_at", desc=True) \
        .execute()

    annonces = resultat.data

    if annonces:
        for annonce in annonces:

            col1, col2 = st.columns([1, 2])

            with col1:
                photo = annonce.get("photo_url")

                if photo:
                    st.image(
                        photo,
                        use_container_width=True
                    )
                else:
                    titre = annonce.get("titre", "").lower()

                    if "vélo" in titre or "velo" in titre:
                        image_defaut = "https://images.unsplash.com/photo-1485965120184-e220f721d03e?w=600"

                    elif "voiture" in titre:
                        image_defaut = "https://images.unsplash.com/photo-1492144534655-ae79c964c9d7?w=600"

                    elif "téléphone" in titre or "telephone" in titre:
                        image_defaut = "https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w=600"

                    elif "ordinateur" in titre or "pc" in titre:
                        image_defaut = "https://images.unsplash.com/photo-1496181133206-80ce9b88a853?w=600"
                    elif "jupe" in titre:
                       image_defaut = "https://images.unsplash.com/photo-1583496661160-fb5886a0aaaa?w=600"

                    elif "robe" in titre:
                      image_defaut = "https://images.unsplash.com/photo-1595777457583-95e059d581b8?w=600"

                    elif "vêtement" in titre or "vetement" in titre:
                       image_defaut = "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600" 

                    elif "meuble" in titre or "canapé" in titre:
                        image_defaut = "https://images.unsplash.com/photo-1555041469-a586c61ea9bc?w=600"

                    else:
                        image_defaut = "https://placehold.co/600x400?text=Photo+non+disponible"

                    st.image(
                        image_defaut,
                        use_container_width=True
                    )

            with col2:
                st.markdown(f"### {annonce['titre']}")
                st.write(annonce.get("description", ""))
                st.write(f"💶 Prix : {annonce.get('prix', 0)} €")
                st.write(f"📍 Ville : {annonce.get('ville', '')}")

            st.divider()

    else:
        st.info("Aucune annonce trouvée.")

except Exception as e:
    st.error(f"Erreur de chargement des annonces : {e}")
