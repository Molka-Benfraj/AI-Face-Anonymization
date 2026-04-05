# Système de Protection de la Vie Privée — Floutage des Mineurs

> Détecte les visages dans une vidéo, estime l'âge, et floute automatiquement les visages des personnes de moins de 18 ans.

---

## Table des matières

1. [Ce que fait ce projet](#ce-que-fait-ce-projet)
2. [Architecture](#architecture)
3. [Installation — étape par étape](#installation--étape-par-étape)
4. [Lancer le projet](#lancer-le-projet)
5. [Options de la ligne de commande](#options-de-la-ligne-de-commande)
6. [Métriques CSV & Power BI](#métriques-csv--power-bi)
7. [Cas de tests](#cas-de-tests)
8. [Limites connues](#limites-connues)

---

## Ce que fait ce projet

| Fonction | Description |
|---|---|
| Lecture vidéo | Webcam ou fichier mp4/avi |
| Détection de visages | OpenCV Haar Cascade (temps réel) |
| Estimation d'âge | DeepFace (modèle deep learning) |
| Décision | âge < 18 → flou, âge ≥ 18 → encadré vert |
| Visualisation | Flux live annoté (âge, label Minor/Adult) |
| Export CSV | `logs/metrics.csv` importable dans Power BI |
| Sauvegarde vidéo | Optionnel → `outputs/` |

---

## Architecture

```
projet-ahlem/
├── main.py                  ← Point d'entrée
├── config.py                ← Paramètres (seuil âge, flou, FPS…)
├── requirements.txt
├── README.md
├── modules/
│   ├── video_capture.py     ← RF1 : webcam / fichier vidéo
│   ├── face_detector.py     ← RF2 : détection multi-visages
│   ├── age_estimator.py     ← RF3 : estimation d'âge (DeepFace)
│   ├── privacy_filter.py    ← RF4 : décision flou / laissé visible
│   ├── display.py           ← RF5 : affichage live
│   └── metrics_logger.py    ← RF6 : export CSV
├── logs/
│   └── metrics.csv          ← généré automatiquement
└── outputs/
    └── video_protected.mp4  ← généré si --save
```

**Pipeline de traitement :**
```
Capture → Frame → Détection visages → Crop visage
→ Estimation âge → Décision (<18 ou ≥18) → Flou si mineur
→ Affichage + Export CSV + Export vidéo (optionnel)
```

---

## Installation — étape par étape

### Étape 1 — Installer Python 3.10+

1. Aller sur : https://www.python.org/downloads/
2. Télécharger **Python 3.11** (recommandé, stable)
3. **IMPORTANT** : cocher ✅ `Add Python to PATH` pendant l'installation
4. Vérifier dans un terminal :
   ```cmd
   python --version
   ```
   Vous devez voir : `Python 3.11.x`

---

### Étape 2 — Ouvrir un terminal dans le dossier du projet

Dans Windows Explorer, naviguer vers `E:\projet ahlem`, puis :  
- Clic droit → **Ouvrir dans le terminal** (ou PowerShell)

Ou via le terminal :
```cmd
cd "E:\projet ahlem"
```

---

### Étape 3 — Créer un environnement virtuel

Un environnement virtuel isole les bibliothèques de ce projet.

```cmd
python -m venv venv
```

Activer l'environnement :
```cmd
venv\Scripts\activate
```

> ✅ Vous devez voir `(venv)` au début de la ligne de commande.

---

### Étape 4 — Installer les dépendances

```cmd
pip install -r requirements.txt
```

> ⚠️ Cette installation peut prendre **5 à 10 minutes** car elle installe TensorFlow (requis par DeepFace).  
> Taille totale estimée : ~1.5 GB.

Ce qui sera installé :
| Bibliothèque | Rôle |
|---|---|
| `opencv-python` | Vidéo, détection, flou, affichage |
| `deepface` | Estimation d'âge par deep learning |
| `tensorflow` | Moteur de calcul pour DeepFace (installé automatiquement) |
| `pandas` | Export CSV pour Power BI |
| `numpy` | Calcul matriciel |

---

### Étape 5 — Premier lancement (téléchargement des modèles)

Au **premier lancement**, DeepFace télécharge les modèles (~200 MB).  
C'est normal, cela ne se passe qu'une seule fois :

```cmd
python main.py
```

Vous verrez dans le terminal :
```
Downloading VGG-Face weights...
```

---

## Lancer le projet

### Avec la webcam (par défaut)
```cmd
python main.py
```

### Avec un fichier vidéo
```cmd
python main.py --source "ma_video.mp4"
```

### Sauvegarder la vidéo floutée
```cmd
python main.py --source "ma_video.mp4" --save
```

### Sans affichage (serveur sans écran)
```cmd
python main.py --source "ma_video.mp4" --no-display
```

**Quitter** : appuyer sur la touche `q` dans la fenêtre vidéo.

---

## Options de la ligne de commande

| Option | Défaut | Description |
|---|---|---|
| `--source` | `0` | `0` = webcam, chemin = fichier vidéo |
| `--save` | désactivé | Enregistre la vidéo dans `outputs/` |
| `--no-display` | désactivé | Pas de fenêtre graphique |

---

## Métriques CSV & Power BI

Le fichier `logs/metrics.csv` est généré automatiquement.

### Colonnes exportées

| Colonne | Description |
|---|---|
| `timestamp` | Horodatage ISO |
| `video_name` | Nom de la source |
| `frame_id` | Numéro de la frame |
| `faces_detected` | Nombre de visages détectés |
| `minors_blurred` | Nombre de mineurs floutés |
| `fps` | FPS au moment de la frame |
| `processing_ms` | Temps de traitement (ms) |
| `age_estimation_errors` | Echecs DeepFace |

### Importer dans Power BI

1. Ouvrir Power BI Desktop
2. **Accueil → Obtenir des données → Texte/CSV**
3. Sélectionner `logs/metrics.csv`
4. Cliquer **Charger**
5. Créer les visuels : courbe FPS, histogramme mineurs, taux d'erreurs…

---

## Cas de tests

| Test | Scénario | Résultat attendu |
|---|---|---|
| CT1 | 1 adulte dans la vidéo | Pas de flou, cadre vert |
| CT2 | 1 enfant dans la vidéo | Visage flouté, label "Minor" |
| CT3 | Adulte + enfant ensemble | Seul l'enfant est flouté |
| CT4 | Faible luminosité | Erreurs loguées, fail-safe floute |
| CT5 | Visage partiellement caché | Détection partielle, erreur loguée |
| CT6 | Performance | FPS moyen ≥ 10 sur PC standard |
| CT7 | Export CSV | Power BI lit le fichier correctement |

---

## Limites connues

- **Estimation d'âge imprécise** : DeepFace peut se tromper de ±5 ans. En cas de doute, le paramètre `FAIL_SAFE_BLUR = True` floute par défaut.
- **Performance** : Sur CPU seul, traitement ~3-8 FPS selon le PC. Avec GPU NVIDIA (CUDA), on dépasse facilement 15 FPS.
- **Visages de profil** : Le Haar Cascade détecte surtout les visages de face. Les profils peuvent être manqués.
- **Aucun stockage** : Aucune image ni vidéo n'est stockée par défaut (zéro stockage, seul le CSV de métriques est conservé).

---

## Dépannage rapide

| Problème | Solution |
|---|---|
| `python` non reconnu | Réinstaller Python en cochant "Add to PATH" |
| Erreur `No module named cv2` | `pip install opencv-python` |
| Erreur `No module named deepface` | `pip install deepface` |
| Webcam noire / ne s'ouvre pas | Vérifier `--source 1` ou `--source 2` |
| DeepFace très lent | Normal sur CPU ; réduire `ANALYSIS_EVERY` dans `config.py` |
