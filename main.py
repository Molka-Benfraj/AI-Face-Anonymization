"""
main.py — Point d'entrée du système de protection de la vie privée
==================================================================
Utilisation :
    python main.py                        # webcam
    python main.py --source video.mp4     # fichier vidéo
    python main.py --source video.mp4 --save   # + enregistrement du résultat
    python main.py --source video.mp4 --no-display  # sans fenêtre (serveur)
"""

import argparse
import logging
import os
import sys
import time

import cv2

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("main")


# ── Argument CLI ───────────────────────────────────────────────────────────────

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Système de floutage automatique des visages de mineurs"
    )
    parser.add_argument(
        "--source", default="0",
        help="Source vidéo : '0' = webcam, chemin vers un fichier mp4/avi"
    )
    parser.add_argument(
        "--save", action="store_true",
        help="Enregistrer la vidéo traitée dans outputs/"
    )
    parser.add_argument(
        "--no-display", action="store_true",
        help="Ne pas afficher la fenêtre (mode sans GUI)"
    )
    parser.add_argument(
        "--fast-mode", action="store_true",
        help="Mode rapide : floute tous les visages sans estimation d'âge (temps réel garanti)"
    )
    return parser.parse_args()


# ── Boucle principale ──────────────────────────────────────────────────────────

def main() -> None:
    args = parse_args()

    # Résoudre la source (int pour webcam, str pour fichier)
    source = int(args.source) if args.source.strip().isdigit() else args.source

    # ---- Import des modules locaux ----------------------------------------
    from modules.video_capture  import VideoCapture
    from modules.face_detector  import FaceDetector
    from modules.age_estimator  import AgeEstimator
    from modules.privacy_filter import PrivacyFilter
    from modules.display        import draw_face_annotation, draw_stats_overlay
    from modules.metrics_logger import MetricsLogger
    from config                 import CSV_LOG_PATH, OUTPUT_DIR, ANALYSIS_EVERY

    # ---- Initialisation des composants ------------------------------------
    logger.info("Ouverture de la source vidéo…")
    try:
        cap = VideoCapture(source)
    except RuntimeError as exc:
        logger.error(str(exc))
        sys.exit(1)

    detector  = FaceDetector()
    estimator = None if args.fast_mode else AgeEstimator()
    privacy   = PrivacyFilter()
    metrics   = MetricsLogger(CSV_LOG_PATH)
    
    if args.fast_mode:
        logger.info("⚡ MODE RAPIDE activé : tous les visages seront floutés (pas d'estimation d'âge)")

    video_name = cap.video_name
    logger.info("Source : %s  |  FPS déclaré : %.1f", video_name, cap.fps)

    # ---- Optionnel : enregistrement vidéo (RF7) ---------------------------
    writer = None
    if args.save:
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        safe_name = video_name.replace(" ", "_")
        out_path  = os.path.join(OUTPUT_DIR, f"{safe_name}_protected.mp4")
        fourcc    = cv2.VideoWriter_fourcc(*"mp4v")
        writer    = cv2.VideoWriter(out_path, fourcc, cap.fps, (cap.width, cap.height))
        logger.info("Enregistrement activé → %s", out_path)

    # ---- Variables de suivi -----------------------------------------------
    frame_id         = 0
    fps_display      = 0.0
    fps_window_start = time.time()
    FPS_WINDOW        = 30          # recalculer le FPS toutes les 30 frames

    # Cache age : {face_index: (age, ok)}  — réutilisé entre les frames
    age_cache: dict[int, tuple[int, bool]] = {}

    logger.info("Traitement en cours… Appuyez sur 'q' pour quitter.")

    # ---- Boucle frame par frame -------------------------------------------
    with cap:
        while True:
            t_start = time.perf_counter()

            ok, frame = cap.read()
            if not ok:
                logger.info("Fin du flux vidéo.")
                break

            frame_id   += 1
            age_errors  = 0
            minors_count = 0

            # Détection des visages (RF2)
            faces = detector.detect(frame)

            # Mise à jour du cache âge tous les ANALYSIS_EVERY frames
            if not args.fast_mode and frame_id % ANALYSIS_EVERY == 0:
                age_cache = {}
                for idx, (x, y, w, h) in enumerate(faces):
                    crop = frame[y: y + h, x: x + w]
                    age, est_ok = estimator.estimate(crop)
                    age_cache[idx] = (age, est_ok)
                    if not est_ok:
                        age_errors += 1
            elif args.fast_mode:
                # En mode rapide : considérer tous les visages comme mineurs (floutage systématique)
                age_cache = {idx: (0, False) for idx in range(len(faces))}

            # Application des effets (RF3 / RF4 / RF5)
            for idx, (x, y, w, h) in enumerate(faces):
                age, est_ok = age_cache.get(idx, (0, False))

                # Floutage mineur (RF4)
                blurred = privacy.apply(frame, x, y, w, h, age, est_ok)
                if blurred:
                    minors_count += 1

                # Annotation visuelle (RF5)
                draw_face_annotation(frame, x, y, w, h, age, blurred, est_ok)

            # Calcul FPS glissant
            if frame_id % FPS_WINDOW == 0:
                elapsed      = time.time() - fps_window_start
                fps_display  = FPS_WINDOW / elapsed if elapsed > 0 else 0.0
                fps_window_start = time.time()

            t_end          = time.perf_counter()
            processing_ms  = (t_end - t_start) * 1000

            # Affichage (RF5)
            if not args.no_display:
                draw_stats_overlay(frame, fps_display, len(faces), minors_count)
                cv2.imshow("Privacy Protection System — [q] quitter", frame)
                if cv2.waitKey(1) & 0xFF == ord("q"):
                    logger.info("Arrêt demandé par l'utilisateur.")
                    break

            # Export vidéo optionnel (RF7)
            if writer:
                writer.write(frame)

            # Log métriques CSV toutes les 5 frames (RF6)
            if frame_id % 5 == 0:
                metrics.log(
                    video_name, frame_id,
                    len(faces), minors_count,
                    fps_display, processing_ms,
                    age_errors,
                )

    # ---- Nettoyage --------------------------------------------------------
    if writer:
        writer.release()
    cv2.destroyAllWindows()
    logger.info("Terminé. Métriques sauvegardées → %s", CSV_LOG_PATH)


if __name__ == "__main__":
    main()
