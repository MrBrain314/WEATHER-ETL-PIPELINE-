# 🌦️ Pipeline ETL Météo - Données en temps réel (OpenWeather)

> Projet de la **Semaine 7** du stage en analyse de données **AnalystLab Africa**.
> Construction d'un pipeline **ETL** (Extract - Transform - Load) qui récupère la
> météo en temps réel de 11 villes via une API, la nettoie, la stocke et l'analyse.

---

## 📋 1. Présentation du projet

Les analystes travaillent rarement avec des données déjà propres : elles viennent
d'API, de bases de données, de fichiers... et doivent être **extraites, nettoyées,
transformées puis stockées** avant toute analyse. Ce processus s'appelle l'**ETL**
(*Extract, Transform, Load*).

Ce projet met en oeuvre un pipeline ETL complet et automatisable sur des données
météorologiques réelles, puis en propose une analyse visuelle.

## 🌍 2. Source des données

- **API OpenWeather** : https://openweathermap.org/api
- Endpoint utilisé : *Current Weather Data* (`/data/2.5/weather`)
- Données récupérées pour **11 villes** sur 3 continents :
  Rennes, Paris, Lomé, Abidjan, Casablanca, Dakar, Cotonou, Ouagadougou, Accra,
  Douala, Lagos.
- Champs collectés : ville, pays, température, ressenti, humidité, pression,
  condition météo, description, vent, horodatage de la mesure.

## 🔄 3. Le processus ETL

```
   API OpenWeather
         │
         ▼
 ┌───────────────┐     ┌───────────────┐     ┌───────────────┐
 │   EXTRACT     │ --> │  TRANSFORM    │ --> │     LOAD      │
 │ récupérer le  │     │ nettoyer,     │     │ enregistrer   │
 │ JSON de l'API │     │ convertir,    │     │ en CSV        │
 │ (11 villes)   │     │ structurer    │     │ (data/)       │
 └───────────────┘     └───────────────┘     └───────────────┘
                                                     │
                                                     ▼
                                          analyse_meteo.ipynb
                                          (constats + graphiques)
```

- **Extract** 📥 : connexion à l'API avec une clé, récupération des données brutes
  (JSON) pour chaque ville, avec gestion des erreurs (une ville en échec ne bloque
  pas les autres).
- **Transform**  : mise en tableau (Pandas), conversion de l'horodatage Unix en
  heure **locale** de chaque ville, conversion du vent en km/h, traduction des
  conditions en français, arrondis, renommage des colonnes avec leurs unités.
- **Load** 💾 : enregistrement du jeu de données propre en **CSV** (encodage
  `utf-8-sig` pour une ouverture correcte des accents dans Excel).

## 📁 4. Structure du projet

```
Week 7/
├── etl_weather.py          #  le pipeline ETL (Extract -> Transform -> Load)
├── analyse_meteo.ipynb     #  analyse et visualisations (6 graphiques)
├── requirements.txt        #  dépendances Python
├── .env.example            #  modèle pour créer votre .env
├── .env                    #  clé API (créé par vos soins, non versionné)
├── .gitignore              #  protège le .env et les fichiers temporaires
├── README.md               #  ce fichier
└── data/
    └── meteo_villes.csv     # ✅ jeu de données traité (généré par le pipeline)
```

### Colonnes du jeu de données produit

| Colonne | Description | Unité |
|---|---|---|
| `ville` / `pays` | Localisation | - |
| `temperature_c` | Température actuelle | °C |
| `ressenti_c` | Température ressentie | °C |
| `humidite_pct` | Taux d'humidité | % |
| `pression_hpa` | Pression atmosphérique | hPa |
| `condition` | Catégorie météo (en français) | - |
| `description` | Description détaillée | - |
| `vent_kmh` | Vitesse du vent | km/h |
| `date_heure_locale` | Heure locale de la mesure | - |
| `extrait_le` | Horodatage de l'extraction (UTC) | - |

## ⚙️ 5. Installation

**Prérequis** : Python 3.9+ et une clé API OpenWeather (gratuite).

1. Installer les dépendances :
   ```bash
   pip install -r requirements.txt
   ```
2. Créer un fichier `.env` (en copiant `.env.example`) et y coller sa clé API :
   ```
   OPENWEATHER_API_KEY=votre_cle_ici
   ```
   > 🔒 Le fichier `.env` est ignoré par Git (`.gitignore`) : la clé n'est jamais
   > publiée sur GitHub.

## ▶️ 6. Utilisation

L'ordre est important : le notebook lit le CSV **produit** par le pipeline.

1. Lancer le pipeline (récupère la météo, produit le CSV) :
   ```bash
   python etl_weather.py
   ```
2. Ouvrir `analyse_meteo.ipynb` et exécuter toutes les cellules (**Run All**)
   pour générer les constats et les graphiques. Un contrôle qualité rapide
   (valeurs manquantes, doublons) est effectué au chargement du jeu de données.

## 📊 7. Analyse et constats

Le notebook produit 6 visualisations : températures par ville, humidité, réel vs
ressenti (graphique en haltère), vent, répartition des conditions, et relation
température / humidité.

> ⚠️ **Portée des constats.** Les résultats sont un **instantané** : ils décrivent
> la météo **à l'instant précis** de l'extraction. À chaque exécution du pipeline,
> le CSV est écrasé et l'analyse change. On ne peut donc **pas** en tirer de
> conclusions climatiques générales (un jour de canicule, Rennes peut dépasser
> Dakar). Pour de vraies tendances, il faudrait collecter ces données de façon
> **répétée** dans le temps, puis étudier les moyennes? ce qui reviendrait à
> **automatiser** ce pipeline (cron, Airflow...).

## 🛠️ 8. Outils utilisés

- **Python** - langage principal
- **Requests** - appels à l'API
- **Pandas** - manipulation et nettoyage des données
- **Matplotlib** - visualisations
- **python-dotenv** - gestion de la clé API
- **Jupyter Notebook** - analyse exploratoire

## 🚀 9. Aller plus loin (contexte production)

Ce pipeline illustre le coeur d'un ETL. En environnement professionnel, on
ajouterait par-dessus la même logique :
- une **orchestration** automatique (Airflow, Prefect) pour l'exécuter à intervalle régulier ;
- un **stockage** en base de données plutôt qu'en CSV ;
- des **logs**, des **tests** et un **monitoring** ;
- un **historique** des exécutions (au lieu d'écraser le CSV).

---

## 👤 Auteur

Projet réalisé dans le cadre du stage **AnalystLab Africa** - Cohorte C, Semaine 7.

- 🎥 Démonstration vidéo : https://drive.google.com/file/d/1GlxJnH9HsaI6lw7xHe4LwDNo3n8sJArv/view?usp=drive_link
- 💼 Publication LinkedIn : *(Bientot)*
