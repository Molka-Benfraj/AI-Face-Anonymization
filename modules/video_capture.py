# modules/video_capture.py — RF1 : Acquisition vidéo
import cv2


class VideoCapture:
    """
    Ouvre une webcam (source=0) ou un fichier vidéo (source="chemin/video.mp4").
    Utilisable comme context manager : with VideoCapture(0) as cap:
    """

    def __init__(self, source=0):
        self.source = source
        self.cap = cv2.VideoCapture(source)
        if not self.cap.isOpened():
            raise RuntimeError(
                f"Impossible d'ouvrir la source vidéo : {source}\n"
                "Vérifiez que la webcam est connectée ou que le fichier existe."
            )

    # ---- propriétés -------------------------------------------------------

    @property
    def fps(self):
        """FPS déclaré de la source (30 par défaut si inconnu)."""
        fps = self.cap.get(cv2.CAP_PROP_FPS)
        return fps if fps and fps > 0 else 30.0

    @property
    def width(self):
        return int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))

    @property
    def height(self):
        return int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    @property
    def video_name(self):
        """Nom court de la source (pour les métriques CSV)."""
        if isinstance(self.source, int):
            return f"webcam_{self.source}"
        # Extrait le nom de fichier depuis le chemin
        return str(self.source).replace("\\", "/").split("/")[-1]

    # ---- lecture ----------------------------------------------------------

    def read(self):
        """Retourne (ok: bool, frame: ndarray)."""
        return self.cap.read()

    def release(self):
        self.cap.release()

    # ---- context manager --------------------------------------------------

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.release()
