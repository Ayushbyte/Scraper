from __future__ import annotations

from pathlib import Path
from typing import List

import cv2


def sample_video_frames(
    video_path: Path,
    output_dir: Path,
    sample_every_seconds: int = 3,
    scene_threshold: float = 0.20,
) -> List[Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        return []

    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    step = max(1, int(fps * sample_every_seconds))
    frame_idx = 0
    saved: List[Path] = []
    prev_hist = None

    while True:
        ok, frame = cap.read()
        if not ok:
            break
        should_save = frame_idx == 0 or frame_idx % step == 0
        hist = cv2.calcHist([frame], [0], None, [64], [0, 256])
        if prev_hist is not None:
            diff = cv2.compareHist(prev_hist, hist, cv2.HISTCMP_BHATTACHARYYA)
            if diff >= scene_threshold:
                should_save = True
        if should_save:
            out_path = output_dir / f"frame_{frame_idx:08d}.jpg"
            cv2.imwrite(str(out_path), frame)
            saved.append(out_path)
        prev_hist = hist
        frame_idx += 1

    cap.release()
    return saved

