"""
Pipeline ETL - Données météo en temps réel (OpenWeather)
AnalystLab Africa - Semaine 7

Étapes réalisées :
  - TÂCHE 1 - EXTRACTION     : récupérer les données météo brutes via l'API
  - TÂCHE 2 - TRANSFORMATION : nettoyer, convertir et structurer les données
  - TÂCHE 3 - CHARGEMENT     : enregistrer le jeu de données propre en CSV
"""

import os
import sys
from datetime import datetime, timezone

import pandas as pd
import requests
from dotenv import load_dotenv

# Assure l'affichage correct des accents dans la console
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

# Charge les variables du fichier .env (dont la clé API)
load_dotenv()
API_KEY = os.getenv("OPENWEATHER_API_KEY")

BASE_URL = "https://api.openweathermap.org/data/2.5/weather"

# Villes suivies : (requête API, nom d'affichage, pays)
# La requête utilise un code pays ISO (et reste en ASCII) pour éviter les homonymes.
CITIES = [
    ("Rennes,FR",      "Rennes",       "France"),
    ("Paris,FR",       "Paris",        "France"),
    ("Lome,TG",        "Lomé",         "Togo"),
    ("Abidjan,CI",     "Abidjan",      "Côte d'Ivoire"),
    ("Casablanca,MA",  "Casablanca",   "Maroc"),
    ("Dakar,SN",       "Dakar",        "Sénégal"),
    ("Cotonou,BJ",     "Cotonou",      "Bénin"),
    ("Ouagadougou,BF", "Ouagadougou",  "Burkina Faso"),
    ("Accra,GH",       "Accra",        "Ghana"),
    ("Douala,CM",      "Douala",       "Cameroun"),
    ("Lagos,NG",       "Lagos",        "Nigeria"),
]

# Traduction des conditions météo (champ "main" de l'API, en anglais)
CONDITIONS_FR = {
    "Clear": "Dégagé",
    "Clouds": "Nuageux",
    "Rain": "Pluie",
    "Drizzle": "Bruine",
    "Thunderstorm": "Orage",
    "Snow": "Neige",
    "Mist": "Brume",
    "Fog": "Brouillard",
    "Haze": "Brume sèche",
    "Smoke": "Fumée",
    "Dust": "Poussière",
    "Sand": "Sable",
    "Squall": "Rafales",
    "Tornado": "Tornade",
}


# ---------------------------------------------------------------------------
# TÂCHE 1 - Extraction
# ---------------------------------------------------------------------------

def fetch_city(query):
    """Interroge l'API OpenWeather pour une ville et renvoie le JSON brut."""
    params = {
        "q": query,
        "appid": API_KEY,
        "units": "metric",   # températures en degrés Celsius
        "lang": "fr",        # descriptions météo en français
    }
    response = requests.get(BASE_URL, params=params, timeout=10)
    response.raise_for_status()  # lève une erreur si le code HTTP != 200
    return response.json()


def parse_record(data, ville, pays):
    """Extrait les champs pertinents du JSON renvoyé par l'API."""
    return {
        "ville": ville,
        "pays": pays,
        "temperature": data["main"]["temp"],
        "ressenti": data["main"]["feels_like"],
        "humidite": data["main"]["humidity"],
        "pression": data["main"]["pressure"],
        "condition": data["weather"][0]["main"],
        "description": data["weather"][0]["description"],
        "vent": data["wind"]["speed"],
        # Horodatage de la mesure renvoyé par l'API (UTC, format unix)
        "dt_unix": data["dt"],
        # Décalage horaire local de la ville (en secondes) pour la transformation
        "decalage_utc": data.get("timezone", 0),
        # Moment où l'extraction a été lancée (UTC)
        "extrait_le": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }


def extract():
    """Extrait les données météo brutes pour toutes les villes."""
    records = []
    erreurs = []

    for query, ville, pays in CITIES:
        try:
            data = fetch_city(query)
            records.append(parse_record(data, ville, pays))
            print(f"  [OK]     {ville:<14} ({pays})")
        except requests.exceptions.HTTPError as e:
            erreurs.append((ville, str(e)))
            print(f"  [ERREUR] {ville:<14} -> {e}")
        except (KeyError, requests.exceptions.RequestException) as e:
            erreurs.append((ville, str(e)))
            print(f"  [ERREUR] {ville:<14} -> {e}")

    print(f"\n{len(records)} villes extraites, {len(erreurs)} erreur(s).")
    return records


# ---------------------------------------------------------------------------
# TÂCHE 2 - Transformation
# ---------------------------------------------------------------------------

def transform(records):
    """Nettoie et structure les données brutes en un DataFrame prêt à analyser."""
    # 1. On charge la liste de dictionnaires dans un tableau Pandas
    df = pd.DataFrame(records)

    # 2. Passage à l'heure LOCALE de chaque ville
    df["date_heure_locale"] = pd.to_datetime(
        df["dt_unix"] + df["decalage_utc"], unit="s"
    )

    # 3. Conversions d'unités et arrondis pour la lisibilité
    df["temperature"] = df["temperature"].round(1)   # degrés Celsius
    df["ressenti"] = df["ressenti"].round(1)          # degrés Celsius
    df["vent_kmh"] = (df["vent"] * 3.6).round(1)      # m/s -> km/h

    # 4. Texte : condition traduite en français, description avec majuscule
    df["condition"] = df["condition"].map(CONDITIONS_FR).fillna(df["condition"])
    df["description"] = df["description"].str.capitalize()

    # 5. Renommage : on ajoute les unités dans les noms de colonnes
    df = df.rename(columns={
        "temperature": "temperature_c",
        "ressenti": "ressenti_c",
        "humidite": "humidite_pct",
        "pression": "pression_hpa",
    })

    # 6. On garde et ordonne les colonnes utiles à l'analyse
    #    (dt_unix, decalage_utc et vent en m/s ont servi au calcul : on les retire)
    colonnes_finales = [
        "ville", "pays",
        "temperature_c", "ressenti_c", "humidite_pct", "pression_hpa",
        "condition", "description", "vent_kmh",
        "date_heure_locale", "extrait_le",
    ]
    df = df[colonnes_finales]

    print(f"Transformation terminée : {df.shape[0]} lignes, {df.shape[1]} colonnes.")
    return df


# ---------------------------------------------------------------------------
# TÂCHE 3 - Chargement (Load)
# ---------------------------------------------------------------------------

def load(df, dossier="data", nom_fichier="meteo_villes.csv"):
    """Enregistre le DataFrame propre dans un fichier CSV."""
    # Crée le dossier "data" s'il n'existe pas encore (sans erreur s'il existe déjà)
    os.makedirs(dossier, exist_ok=True)
    chemin = os.path.join(dossier, nom_fichier)

    df.to_csv(chemin, index=False, encoding="utf-8-sig")

    print(f"Données enregistrées dans '{chemin}' ({len(df)} lignes).")
    return chemin


# ---------------------------------------------------------------------------
# Point d'entrée
# ---------------------------------------------------------------------------

def main():
    # Vérification de la clé API avant tout appel réseau
    if not API_KEY or API_KEY == "colle_ta_cle_ici":
        print("ERREUR : clé API introuvable.")
        print("Crée un fichier .env (copie de .env.example) et colle ta clé "
              "OpenWeather dans OPENWEATHER_API_KEY.")
        sys.exit(1)

    print("=" * 55)
    print("PIPELINE ETL MÉTÉO - OpenWeather")
    print("=" * 55)
    print(f"Données récupérées le {datetime.now():%d/%m/%Y à %H:%M:%S}")

    # --- TÂCHE 1 : Extraction ---
    print("\n[1/3] Extraction des données...")
    records = extract()
    if not records:
        print("Aucune donnée extraite, arrêt du pipeline.")
        sys.exit(1)

    # --- TÂCHE 2 : Transformation ---
    print("\n[2/3] Transformation des données...")
    df = transform(records)

    # --- TÂCHE 3 : Chargement ---
    print("\n[3/3] Chargement des données...")
    load(df)

    # Aperçu du jeu de données propre
    print("\nAperçu du jeu de données transformé :")
    print(df.to_string(index=False))


if __name__ == "__main__":
    main()
