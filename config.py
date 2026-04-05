
# ============================================================
# config.py — Paramètres globaux du système
# ============================================================

# --- Seuil d'âge ---
MINOR_AGE_THRESHOLD = 12          # âge < 12 → floutage (meilleure détection des enfants)

# --- Flou ---
BLUR_KERNEL_SIZE = (51, 51)       # noyau Gaussien (doit être impair)

# --- Détection de visages (Haar Cascade) ---
FACE_SCALE_FACTOR = 1.02
FACE_MIN_NEIGHBORS = 3
FACE_MIN_SIZE = (15, 15)          # visages trop petits ignorés

# --- Performance ---
# Analyser l'âge seulement 1 frame sur ANALYSIS_EVERY
# (réduit la charge CPU, l'estimation est mise en cache entre les frames)
ANALYSIS_EVERY = 30               # 1 = chaque frame, 30 = 1 sur 30 (~1x/sec à 30fps)

# --- Règle de sécurité (RNF3) ---
# True  → si estimation d'âge échoue, flouter par précaution
# False → si estimation échoue, ne pas flouter
FAIL_SAFE_BLUR = True

# --- Chemins ---
CSV_LOG_PATH = "logs/metrics.csv"
OUTPUT_DIR   = "outputs"
