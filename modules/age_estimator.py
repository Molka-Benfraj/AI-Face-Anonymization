# modules/age_estimator.py — RF3 : Estimation d'âge par visage
import logging
from config import FAIL_SAFE_BLUR

logger = logging.getLogger(__name__)

# Taille minimale du crop envoyé à DeepFace (trop petit → erreur)
MIN_FACE_SIZE = 15


class AgeEstimator:
    """
    Estime l'âge d'un visage (crop BGR) à l'aide de DeepFace.
    Retourne (age: int, success: bool).
    - success=False si l'estimation a échoué (trop petite image, modèle indisponible…)
    - Si FAIL_SAFE_BLUR=True et success=False → le visage sera flouté par précaution (RNF3)
    """

    def __init__(self):
        # Import différé : DeepFace charge TensorFlow au premier import,
        # ce qui peut prendre quelques secondes.
        logger.info("Chargement de DeepFace / TensorFlow (première fois = téléchargement du modèle)…")
        from deepface import DeepFace  # noqa: PLC0415
        self._deepface = DeepFace
        logger.info("DeepFace prêt.")
        

    def estimate(self, face_bgr) -> tuple[int, bool]:
        """
        face_bgr : numpy array BGR (crop du visage)
        Retourne : (age_estimé, estimation_réussie)
        """
        # Vérification taille minimale
        if face_bgr is None or face_bgr.shape[0] < MIN_FACE_SIZE or face_bgr.shape[1] < MIN_FACE_SIZE:
            logger.debug("Crop trop petit, estimation ignorée.")
            return 0, False

        try:
            result = self._deepface.analyze(
                face_bgr,
                actions=["age"],
                enforce_detection=False,   # ne pas re-détecter le visage dans le crop
                silent=True,
            )
            # DeepFace renvoie une liste ou un dict selon la version
            age = result[0]["age"] if isinstance(result, list) else result["age"]
            return int(age), True

        except Exception as exc:
            logger.warning("Estimation d'âge échouée : %s", exc)
            return 0, False
