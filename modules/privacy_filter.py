# modules/privacy_filter.py — RF4 : Règle de décision + floutage
import cv2
from config import BLUR_KERNEL_SIZE, MINOR_AGE_THRESHOLD, FAIL_SAFE_BLUR


class PrivacyFilter:
    """
    Applique un flou gaussien sur la zone du visage si :
      - age < MINOR_AGE_THRESHOLD  (mineur confirmé)
      - OU estimation échouée ET FAIL_SAFE_BLUR=True (règle sécurité)
    """

    def apply(
        self,
        frame,
        x: int, y: int, w: int, h: int,
        age: int,
        estimation_ok: bool,
    ) -> bool:
        """
        Modifie `frame` en place.
        Retourne True si le flou a été appliqué, False sinon.
        """
        is_minor = (
            (estimation_ok and age < MINOR_AGE_THRESHOLD)
            or (not estimation_ok and FAIL_SAFE_BLUR)
        )

        if is_minor:
            roi = frame[y: y + h, x: x + w]
            if roi.size > 0:
                frame[y: y + h, x: x + w] = cv2.GaussianBlur(roi, BLUR_KERNEL_SIZE, 0)
            return True

        return False
