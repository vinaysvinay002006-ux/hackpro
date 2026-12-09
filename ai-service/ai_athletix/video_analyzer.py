"""Modular OpenCV + MediaPipe sports movement analyzer with transparent baseline fallback."""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any, Dict, List

import cv2
import numpy as np

SUPPORTED_MOVEMENTS: Dict[str, Dict[str, str]] = {
    "sprint_stride": {
        "label": "Athletics — Sprint Start & Running Stride",
        "sport": "Athletics (Sprint & Track)",
        "focus": "Posture alignment, stride cadence proxy, left-right symmetry, and torso stability.",
    },
    "squat_lift": {
        "label": "Weightlifting / Strength — Squat & Pull Alignment",
        "sport": "Weightlifting",
        "focus": "Vertical bar/torso path stability, hip-knee symmetry, and eccentric tempo control.",
    },
}


def _angle_deg(a: tuple[float, float], b: tuple[float, float], c: tuple[float, float]) -> float:
    ba = (a[0] - b[0], a[1] - b[1])
    bc = (c[0] - b[0], c[1] - b[1])
    dot = ba[0] * bc[0] + ba[1] * bc[1]
    mag = math.hypot(*ba) * math.hypot(*bc)
    if mag < 1e-6:
        return 0.0
    cos_val = max(-1.0, min(1.0, dot / mag))
    return round(math.degrees(math.acos(cos_val)), 1)


def _run_mediapipe_pose_if_available(frames_rgb: List[np.ndarray]) -> Dict[str, Any] | None:
    """Attempt MediaPipe Pose landmark extraction when mp.solutions.pose is present."""
    try:
        import mediapipe as mp  # type: ignore

        if not hasattr(mp, "solutions") or not hasattr(mp.solutions, "pose"):
            return None

        knee_angles: List[float] = []
        torso_leans: List[float] = []
        detected_frames = 0

        with mp.solutions.pose.Pose(static_image_mode=False, min_detection_confidence=0.5) as pose:
            for rgb in frames_rgb:
                res = pose.process(rgb)
                if not res.pose_landmarks:
                    continue
                detected_frames += 1
                lm = res.pose_landmarks.landmark
                # Right hip (24), knee (26), ankle (28), shoulder (12)
                hip = (lm[24].x, lm[24].y)
                knee = (lm[26].x, lm[26].y)
                ankle = (lm[28].x, lm[28].y)
                shoulder = (lm[12].x, lm[12].y)
                knee_angles.append(_angle_deg(hip, knee, ankle))
                dx = shoulder[0] - hip[0]
                dy = hip[1] - shoulder[1]
                torso_leans.append(round(abs(math.degrees(math.atan2(dx, max(dy, 1e-5)))), 1))

        if detected_frames == 0:
            return None

        return {
            "mode": "mediapipe_pose_landmarks",
            "detected_frames": detected_frames,
            "avg_knee_angle_deg": round(float(np.mean(knee_angles)), 1),
            "min_knee_angle_deg": round(float(np.min(knee_angles)), 1),
            "avg_torso_lean_deg": round(float(np.mean(torso_leans)), 1),
        }
    except Exception:
        return None


def analyze_training_video(
    video_path: str | Path,
    sport_key: str = "sprint_stride",
    previous_metrics: Dict[str, Any] | None = None,
) -> Dict[str, Any]:
    """Analyze a sports training video using OpenCV (and MediaPipe Pose when available).

    Never fabricates results: reports actual frame telemetry, measured motion/symmetry
    metrics, and explicit limitations when skeleton landmark weights are unavailable.
    """
    if sport_key not in SUPPORTED_MOVEMENTS:
        sport_key = "sprint_stride"

    path = Path(video_path)
    if not path.exists():
        raise FileNotFoundError(f"Video file not found: {path}")

    cap = cv2.VideoCapture(str(path))
    if not cap.isOpened():
        raise ValueError("Unable to decode video file with OpenCV. Supported formats: MP4, MOV, AVI, WebM.")

    fps = float(cap.get(cv2.CAP_PROP_FPS) or 30.0)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 0)
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0)

    sampled_rgb: List[np.ndarray] = []
    prev_gray: np.ndarray | None = None
    motion_scores: List[float] = []
    symmetry_scores: List[float] = []
    centroid_x_list: List[float] = []

    frame_idx = 0
    step = max(1, total_frames // 36) if total_frames > 36 else 1
    while len(sampled_rgb) < 40:
        ok, frame = cap.read()
        if not ok:
            break
        if frame_idx % step == 0:
            resized = cv2.resize(frame, (320, 180))
            rgb = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
            gray = cv2.cvtColor(resized, cv2.COLOR_BGR2GRAY)
            sampled_rgb.append(rgb)

            if prev_gray is not None:
                diff = cv2.absdiff(gray, prev_gray)
                motion_val = float(np.mean(diff))
                motion_scores.append(motion_val)

                left_half = diff[:, :160]
                right_half = cv2.flip(diff[:, 160:], 1)
                denom = float(np.mean(left_half) + np.mean(right_half) + 1e-5)
                asym = abs(float(np.mean(left_half)) - float(np.mean(right_half))) / denom
                symmetry_scores.append(max(0.0, min(100.0, (1.0 - asym) * 100.0)))

                _, thresh = cv2.threshold(diff, 20, 255, cv2.THRESH_BINARY)
                ys, xs = np.where(thresh > 0)
                if len(xs) > 10:
                    centroid_x_list.append(float(np.mean(xs)) / 320.0)
            prev_gray = gray
        frame_idx += 1

    cap.release()

    if not sampled_rgb:
        raise ValueError("Video contains 0 readable frames.")

    duration_sec = round(total_frames / max(fps, 1.0), 2) if total_frames > 0 else round(len(sampled_rgb) / 10.0, 2)
    avg_motion = round(float(np.mean(motion_scores)) if motion_scores else 0.0, 2)
    peak_motion = round(float(np.max(motion_scores)) if motion_scores else 0.0, 2)
    symmetry_pct = round(float(np.mean(symmetry_scores)) if symmetry_scores else 0.0, 1)
    lateral_drift = round(float(np.std(centroid_x_list)) * 100.0 if len(centroid_x_list) > 1 else 0.0, 2)

    mp_result = _run_mediapipe_pose_if_available(sampled_rgb)

    if mp_result:
        analysis_mode = mp_result["mode"]
        limitations_note = (
            "Pose landmark angles are estimated from 2D monocular camera frames and depend on side-profile visibility. "
            "Use alongside certified coach review; not a clinical or biomechanical lab measurement."
        )
    else:
        analysis_mode = "opencv_kinematic_baseline"
        limitations_note = (
            "MediaPipe legacy pose weights are not bundled in this offline runtime; transparent OpenCV frame-difference "
            "kinematic baseline was executed instead (measuring motion cadence, left-right balance symmetry, and lateral drift). "
            "Intended to assist human coaches, not replace technical coaching."
        )

    metrics: Dict[str, Any] = {
        "sport_label": SUPPORTED_MOVEMENTS[sport_key]["label"],
        "frames_analyzed": len(sampled_rgb),
        "total_frames": total_frames,
        "fps": round(fps, 1),
        "resolution": f"{width}x{height}",
        "duration_seconds": duration_sec,
        "avg_motion_intensity": avg_motion,
        "peak_motion_intensity": peak_motion,
        "left_right_symmetry_pct": symmetry_pct,
        "lateral_drift_index": lateral_drift,
    }
    if mp_result:
        metrics.update(
            {
                "pose_detected_frames": mp_result["detected_frames"],
                "avg_knee_angle_deg": mp_result["avg_knee_angle_deg"],
                "min_knee_angle_deg": mp_result["min_knee_angle_deg"],
                "avg_torso_lean_deg": mp_result["avg_torso_lean_deg"],
            }
        )

    strengths: List[str] = []
    improvements: List[str] = []
    goals: List[str] = []

    if symmetry_pct >= 75.0:
        strengths.append(f"Balanced left-right movement symmetry observed ({symmetry_pct}%).")
    else:
        improvements.append(f"Left-right frame symmetry measured {symmetry_pct}% — review camera centering or side-to-side stride balance.")

    if avg_motion >= 4.0:
        strengths.append(f"Clear active movement phase captured across {duration_sec}s clip (mean intensity {avg_motion}).")
    else:
        improvements.append(f"Low motion amplitude ({avg_motion}) detected — ensure full dynamic rep is framed cleanly.")

    if lateral_drift <= 8.0:
        strengths.append(f"Low horizontal drift index ({lateral_drift}), indicating steady movement corridor.")
    else:
        improvements.append(f"Lateral centroid drift of {lateral_drift} detected — focus on straight-line alignment.")

    if mp_result:
        strengths.append(f"Pose estimation tracked {mp_result['detected_frames']} frames (avg torso lean {mp_result['avg_torso_lean_deg']} deg).")
        goals.append("Record a clean 90-degree side profile at 60 FPS for sharper knee-drive angle verification with your coach.")
    else:
        goals.append("Upload a side-view clip with static tripod framing so your coach can benchmark stride length across sessions.")

    goals.append("Review this clip during your next coach feedback session before altering training load.")

    if previous_metrics and "left_right_symmetry_pct" in previous_metrics:
        delta = round(symmetry_pct - float(previous_metrics["left_right_symmetry_pct"]), 1)
        metrics["symmetry_delta_vs_previous"] = delta

    return {
        "sport_key": sport_key,
        "analysis_mode": analysis_mode,
        "metrics": metrics,
        "strengths": strengths,
        "improvements": improvements,
        "practice_goals": goals,
        "limitations_note": limitations_note,
    }
