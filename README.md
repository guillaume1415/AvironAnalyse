# Analyse Aviron

Application web d'analyse longitudinale des performances en aviron, construite avec Python/Streamlit.

## Fonctionnalités

### Onglet 1 — Suivi longitudinal
- Sélection d'une ou plusieurs nations
- Plage d'années personnalisable
- Choix des compétitions : Championnats du monde, Championnats d'Europe, Jeux Olympiques, Coupe du monde, U23, Junior
- Filtre par catégorie : Sénior, U23, Junior, Para
- Options : exclure les poids légers (PL), exclure les WCH les années olympiques
- 4 métriques : Engagés, Finalistes (Finale A), Médaillés (top 3), Champions (rang 1)
- Survol des points → détail des embarcations concernées (ex : `W2x, M4-, M8+`)

### Onglet 2 — Classement des nations
- Tableau Or / Argent / Bronze trié hiérarchiquement
- Filtre par genre (Total / Men / Women / Mixed)
- Options : exclure les poids légers, exclure les Mixed events

### Thème
Bascule **Mode clair / sombre** disponible dans le panneau latéral gauche.

---

## Installation

### Prérequis
- Python 3.10 ou supérieur

### Étapes

```bash
# 1. Cloner ou copier ce dossier
cd AvironAnalyse

# 2. Créer un environnement virtuel (recommandé)
python3 -m venv .venv
source .venv/bin/activate      # Linux / macOS
# .venv\Scripts\activate       # Windows

# 3. Installer les dépendances
pip install -r requirements.txt

# 4. Lancer l'application
streamlit run app.py
```

L'application s'ouvre automatiquement sur `http://localhost:8501`.

---

## Structure des données

Placez le dossier `DATA` dans le même répertoire que `app.py`.  
L'application le détecte automatiquement. Si ce n'est pas possible, elle demande le chemin au démarrage.

Structure attendue :

```
DATA/
├── olympics_2000_2024/
│   ├── OG_2000/
│   │   ├── results.csv
│   │   ├── equipage.csv
│   │   └── pace.csv
│   └── ...
├── world_championships_2001_2025/
├── world_cup_2000_2025_edy/
├── ideurope_2010_2025/
├── world_u23_championships_2015_2025/
└── world_junior_championships_2015_2025/
```

Seuls les fichiers `results.csv` sont utilisés par l'application.

### Format attendu (`results.csv`)

| Colonne | Description |
|---|---|
| `DisplayName` | Code pays IOC 3 lettres (ex : `FRA`) |
| `categorieclass` | Classe d'embarcation (ex : `M2x`, `LW1x`, `BM4+`) |
| `categorie` | Type de course (`FA`, `FB`, `H1`… ou description complète) |
| `Rank` | Classement final |
| `competitionYear` | Année |
| `competitionTypeDisplayName` | Type de compétition (World Rowing) |

### Convention des préfixes de classe

| Préfixe | Signification |
|---|---|
| _(aucun)_ | Senior |
| `B` | U23 |
| `J` | Junior (U19) |
| `L` | Poids léger (Lightweight) |
| `BL` | U23 Poids léger |
| `PR` | Para |
| `Mix` | Mixed gender |

---

## Sources

Données issues des fichiers officiels World Rowing (format CSV exporté depuis la base de données FISA).

Compétitions couvertes :
- **JO** : 2000 – 2024
- **WCH** : 2001 – 2025 (sauf années olympiques)
- **ECH** : 2010 – 2025
- **World Cup** : 2000 – 2025 (manches 2, 3, finales)
- **WCH U23** : 2015 – 2025
- **WCH Junior** : 2015 – 2025
- **ECH U23** : 2021 – 2025
