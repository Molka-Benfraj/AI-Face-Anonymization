# modules/metrics_logger.py — RF6 : Export métriques CSV (Power BI)
import csv
import os
from datetime import datetime

COLUMNS = [
    "timestamp",
    "video_name",
    "frame_id",
    "faces_detected",
    "minors_blurred",
    "fps",
    "processing_ms",
    "age_estimation_errors",
]


class MetricsLogger:
    """
    Écrit une ligne CSV par appel à log().
    Le fichier est créé avec en-tête s'il n'existe pas encore.
    Power BI peut importer ce CSV directement (Obtenir données → Texte/CSV).
    """

    def __init__(self, csv_path: str = "logs/metrics.csv"):
        self.csv_path = csv_path
        os.makedirs(os.path.dirname(csv_path), exist_ok=True)
        self._ensure_header()

    def _ensure_header(self):
        if not os.path.exists(self.csv_path):
            with open(self.csv_path, "w", newline="", encoding="utf-8") as f:
                csv.writer(f).writerow(COLUMNS)

    def log(
        self,
        video_name: str,
        frame_id: int,
        faces_detected: int,
        minors_blurred: int,
        fps: float,
        processing_ms: float,
        age_errors: int,
    ) -> None:
        row = [
            datetime.now().isoformat(timespec="seconds"),
            video_name,
            frame_id,
            faces_detected,
            minors_blurred,
            round(fps, 2),
            round(processing_ms, 2),
            age_errors,
        ]
        with open(self.csv_path, "a", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow(row)
