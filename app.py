import streamlit as st
from supabase import create_client 
  
supabase = create_client(   
    st.secrets["SUPABASE_URL"],  
    st.secrets["SUPABASE_KEY"] 
)         
import json         
import os     
import uuid 
import unicodedata


# =====================================
# ESPACE VENDEUR - CONNEXION
# =====================================

if "vendeur_id" not in st.session_state:
    st.session_state["vendeur_id"] = None

if "access_token" not in st.session_state:
    st.session_state["access_token"] = None

if "refresh_token" not in st.session_state:
    st.session_state["refresh_token"] = None

# Restaurer la session après chaque rechargement
if st.session_state["access_token"] and st.session_state["refresh_token"]:
    try:
        session = supabase.auth.set_session(
            st.session_state["access_token"],
            st.session_state["refresh_token"]
        )
        st.session_state["vendeur_id"] = session.user.id
        st.session_state["access_token"] = session.access_token
        st.session_state["refresh_token"] = session.refresh_token
    except Exception:
        st.session_state["vendeur_id"] = None
        st.session_state["access_token"] = None
        st.session_state["refresh_token"] = None

st.subheader("👤 Espace vendeur")

if st.session_state["vendeur_id"] is None:

    choix = st.radio(
        "Que souhaitez-vous faire ?",
        ["Créer un compte", "Se connecter"],
        horizontal=True
    )

    if choix == "Créer un compte":

        with st.form("inscription_vendeur"):
            email = st.text_input("Adresse e-mail")
            mot_de_passe = st.text_input(
                "Mot de passe",
                type="password"
            )

            inscription = st.form_submit_button(
                "Créer mon compte"
            )

            if inscription:
                if email and mot_de_passe:
                    try:
                        resultat = supabase.auth.sign_up({
                            "email": email,
                            "password": mot_de_passe
                        })

                        if resultat.session:
                            st.session_state["vendeur_id"] = resultat.user.id
                            st.session_state["access_token"] = resultat.session.access_token
                            st.session_state["refresh_token"] = resultat.session.refresh_token
                            st.success("Compte créé avec succès !")
                            st.rerun()
                        else:
                            st.success(
                                "Compte créé ! Vérifiez votre e-mail "
                                "pour confirmer votre inscription."
                            )

                    except Exception as e:
                        st.error(f"Erreur d'inscription : {e}")
                else:
                    st.warning("Remplissez les deux champs.")

    else:

        with st.form("connexion_vendeur"):
            email = st.text_input("Adresse e-mail")
            mot_de_passe = st.text_input(
                "Mot de passe",
                type="password"
            )

            connexion = st.form_submit_button(
                "Se connecter"
            )

            if connexion:
                try:
                    resultat = supabase.auth.sign_in_with_password({
                        "email": email,
                        "password": mot_de_passe
                    })

                    st.session_state["vendeur_id"] = resultat.user.id
                    st.session_state["access_token"] = resultat.session.access_token
                    st.session_state["refresh_token"] = resultat.session.refresh_token

                    st.success("Connexion réussie !")
                    st.rerun()

                except Exception as e:
                    st.error(f"Erreur de connexion : {e}")

else:
    st.success("Vous êtes connecté à votre espace vendeur.")

    if st.button("Se déconnecter"):
        supabase.auth.sign_out()
        st.session_state["vendeur_id"] = None
        st.session_state["access_token"] = None
        st.session_state["refresh_token"] = None
        st.rerun()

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
recherche = ""

if mode == "🔎 Je cherche un produit":

    with st.form("formulaire_recherche"):
        recherche = st.text_input(
            "Quel produit recherchez-vous ?",
            placeholder="Exemple : vélo, robe, ordinateur..."
        )

        bouton_recherche = st.form_submit_button("🔍 Rechercher")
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

                st.success("Votre annonce a été enregistrée dans Supabase !")
                st.write("Annonce enregistrée :", nouvelle_annonce["titre"])
                st.rerun()

            except Exception as e:
                st.error(f"Erreur lors de la publication : {e}")

        else:
            st.warning(
                "Veuillez remplir le titre, la description et la ville."
            )
         
        if "annonce_selectionnee" not in st.session_state:
            st.session_state["annonce_selectionnee"] = None

    
         # AFFICHAGE DES DERNIÈRES ANNONCES


# AFFICHAGE DES DERNIÈRES ANNONCES

st.divider()

st.subheader("🛍️ Dernières annonces")

try:
    resultat = supabase.table("annonces") \
        .select("*") \
        .order("created_at", desc=True) \
        .execute()
    annonces = resultat.data or []
   
    if recherche:
        annonces = [
            annonce for annonce in annonces
            if unicodedata.normalize("NFD", recherche.lower()).encode("ascii", "ignore").decode("utf-8") in (
               unicodedata.normalize(
              "NFD",
        (
            (annonce.get("titre") or "")
            + " "
            + (annonce.get("description") or "")
            + " "
            + (annonce.get("ville") or "")
        ).lower()
    ).encode("ascii", "ignore").decode("utf-8")
)
            
        ]
    if annonces:
        for annonce in annonces:

            col1, col2 = st.columns([1, 2])
            with col1:
                 photo = annonce.get("photo_url")
                 titre_annonce = (annonce.get("titre") or "").lower()

                 if photo:
                   st.image(photo, use_container_width=True)
                 else:

                  if "vélo" in titre_annonce or "velo" in titre_annonce :
                    image_defaut = "https://images.unsplash.com/photo-1485965120184-e220f721d03e?w=600"
                  elif "voiture" in titre_annonce:
                    image_defaut = "https://images.unsplash.com/photo-1492144534655-ae79c964c9d7?w=600"
                  elif "téléphone" in titre_annonce or "telephone" in titre_annonce:
                    image_defaut = "https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w=600"
                  elif "ordinateur" in titre_annonce or "pc" in titre_annonce:
                    image_defaut = "https://images.unsplash.com/photo-1496181133206-80ce9b88a853?w=600"
                  elif "jupe" in titre_annonce:
                    image_defaut = "https://images.unsplash.com/photo-1583496661160-fb5886a0aaaa?w=600"
                  elif "robe" in titre_annonce :
                    image_defaut = "https://images.unsplash.com/photo-1595777457583-95e059d581b8?w=600"
                  elif "chaussure" in titre_annonce or "basket" in titre_annonce:
                    image_defaut = "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600"
                  elif "sac" in titre_annonce:
                    image_defaut = "https://images.unsplash.com/photo-1584917865442-de89df76afd3?w=600"
                  elif "pantalon" in titre_annonce:
                    image_defaut = "https://images.unsplash.com/photo-1542272604-787c3835535d?w=600"
                  elif "télévision" in titre_annonce or "television" in titre_annonce  or "tv" in titre_annonce:
                    image_defaut = "https://images.unsplash.com/photo-1593359677879-a4bb92f829d1?w=600"
                  elif "réfrigérateur" in titre_annonce or "refrigerateur" in titre_annonce:
                    image_defaut = "https://images.unsplash.com/photo-1571175443880-49e1d25b2bc5?w=600"
                  elif "machine à laver" in titre_annonce:
                    image_defaut = "https://images.unsplash.com/photo-1626806787461-102c1bfaaea1?w=600"
                  elif "jouet" in titre_annonce:
                    image_defaut = "https://images.unsplash.com/photo-1558060370-d644479cb6f7?w=600"
                  elif "sport" in titre_annonce:
                    image_defaut = "https://images.unsplash.com/photo-1517836357463-d25dfeac3438?w=600"
                  elif "meuble" in titre_annonce or "canapé" in titre_annonce :
                    image_defaut = "https://images.unsplash.com/photo-1555041469-a586c61ea9bc?w=600"
                  else:
                     image_defaut = "https://placehold.co/600x400?text=Photo+non+disponible"
                 if not photo: 
                     st.image(image_defaut, use_container_width=True)

            with col2:
                  st.markdown(f"### {annonce['titre']}")
                  st.write(f"💶 Prix : {annonce.get('prix', 0)} €")
                  st.write(f"📍 Ville : {annonce.get('ville', '')}")

            if st.button("👁️ Voir l'annonce", key=f"voir_{annonce['id']}"):
                st.session_state["annonce_selectionnee"] = annonce["id"]
                st.rerun()

        st.divider()
    else:
              
        if recherche:
            st.warning(f"Aucun produit trouvé pour : {recherche}")
    # Détails uniquement après un clic
    if st.session_state.get("annonce_selectionnee") is not None:

        resultat_detail = supabase.table("annonces") \
            .select("*") \
            .eq("id", st.session_state["annonce_selectionnee"]) \
            .execute()

        if resultat_detail.data:
            annonce_detail = resultat_detail.data[0]

            st.subheader("📦 Détails de l'annonce")
            st.markdown(f"### {annonce_detail.get('titre', '')}")
            st.write(annonce_detail.get("description", ""))
            st.write(f"💶 Prix : {annonce_detail.get('prix', 0)} €")
            st.write(f"📍 Ville : {annonce_detail.get('ville', '')}")

        if st.button("✖️ Fermer la fiche", key="fermer_fiche"):
            st.session_state["annonce_selectionnee"] = None
            st.rerun()
      
except Exception as e:
    st.error(f"Erreur de chargement des annonces : {e}")
