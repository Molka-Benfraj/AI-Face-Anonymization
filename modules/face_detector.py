# modules/face_detector.py — RF2 : Détection multi-visages
import cv2
from config import FACE_SCALE_FACTOR, FACE_MIN_NEIGHBORS, FACE_MIN_SIZE


class FaceDetector:
    """
    Détecte tous les visages dans une frame via le classifieur Haar
    (intégré à OpenCV, aucun téléchargement supplémentaire requis).
    """

    def __init__(self):
        cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        self.classifier = cv2.CascadeClassifier(cascade_path)
        if self.classifier.empty():
            raise RuntimeError(
                "Fichier Haar cascade introuvable. "
                "Vérifiez votre installation OpenCV."
            )

    def detect(self, frame) -> list[tuple[int, int, int, int]]:
        """
        Retourne une liste de boîtes englobantes : [(x, y, w, h), ...]
        """
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.classifier.detectMultiScale(
            gray,
            scaleFactor=FACE_SCALE_FACTOR,
            minNeighbors=FACE_MIN_NEIGHBORS,
            minSize=FACE_MIN_SIZE,
        )
        if len(faces) == 0:
            return []
        return [tuple(f) for f in faces.tolist()]
