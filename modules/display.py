# modules/display.py — RF5 : Visualisation live
import cv2


def draw_face_annotation(
    frame,
    x: int, y: int, w: int, h: int,
    age: int,
    is_minor: bool,
    estimation_ok: bool,
) -> None:
    """
    Dessine un rectangle et un label sur le visage.
    Rouge = mineur (flouté)   |   Vert = adulte
    """
    color = (0, 0, 255) if is_minor else (0, 200, 0)   # BGR

    # Rectangle (uniquement si adulte — le mineur est déjà flouté)
    cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)

    # Label
    if estimation_ok:
        label = f"{'Minor' if is_minor else 'Adult'}  ~{age} ans"
    else:
        label = "Inconnu (flouté)"

    label_y = y - 10 if y > 25 else y + h + 22
    cv2.putText(
        frame, label,
        (x, label_y),
        cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2,
        cv2.LINE_AA,
    )


def draw_stats_overlay(frame, fps: float, faces: int, minors: int) -> None:
    """
    Affiche un bandeau de métriques en haut à gauche de la frame.
    """
    overlay = frame.copy()
    cv2.rectangle(overlay, (0, 0), (310, 75), (0, 0, 0), -1)
    cv2.addWeighted(overlay, 0.55, frame, 0.45, 0, frame)

    white = (255, 255, 255)
    font  = cv2.FONT_HERSHEY_SIMPLEX
    cv2.putText(frame, f"FPS     : {fps:5.1f}",          (8, 22), font, 0.58, white, 1, cv2.LINE_AA)
    cv2.putText(frame, f"Visages : {faces}",              (8, 45), font, 0.58, white, 1, cv2.LINE_AA)
    cv2.putText(frame, f"Mineurs : {minors}  (floutes)", (8, 68), font, 0.58, white, 1, cv2.LINE_AA)
