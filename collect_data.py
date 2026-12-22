"""
SILENTVOICE - Data Collection Module (Phase 4)
Workflow to append user-captured MediaPipe hand landmark samples directly to the dataset.
Avoids saving raw video files by storing strictly normalized 21-point 3D landmark coordinates.
"""

import os
import json
import time
import argparse
from typing import List, Dict, Any

from translation import get_all_signs

DATASET_DIR = os.path.join("dataset", "landmarks")
VALID_SIGNS = get_all_signs()

def ensure_dataset_dir():
    os.makedirs(DATASET_DIR, exist_ok=True)

def get_sign_file_path(sign: str) -> str:
    return os.path.join(DATASET_DIR, f"{sign.lower()}.json")

def load_sign_dataset(sign: str) -> Dict[str, Any]:
    path = get_sign_file_path(sign)
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {"sign": sign, "sample_count": 0, "samples": []}

def save_landmark_sample(sign: str, landmarks: List[Dict[str, float]], handedness: str = "Right") -> Dict[str, Any]:
    """
    Appends a new 21-point landmark sample to the dataset for a given sign, recording handedness.
    """
    sign = sign.upper().strip()
    if sign not in VALID_SIGNS:
        raise ValueError(f"Invalid sign: {sign}. Allowed signs: {VALID_SIGNS}")

    if len(landmarks) not in [21, 42]:
        raise ValueError(f"Expected 21 or 42 landmarks, got {len(landmarks)}")

    ensure_dataset_dir()
    data = load_sign_dataset(sign)

    clean_hand = str(handedness).strip().capitalize()
    if clean_hand not in ["Right", "Left", "Both"]:
        clean_hand = "Right"

    sample_id = f"{sign.lower()}_{len(data['samples']) + 1:04d}"
    new_sample = {
        "id": sample_id,
        "sign": sign,
        "handedness": clean_hand,
        "timestamp": int(time.time()),
        "landmarks": [
            {
                "x": round(float(pt['x']), 5),
                "y": round(float(pt['y']), 5),
                "z": round(float(pt.get('z', 0.0)), 5)
            }
            for pt in landmarks
        ]
    }

    data['samples'].append(new_sample)
    data['sample_count'] = len(data['samples'])

    out_path = get_sign_file_path(sign)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    return {
        "status": "success",
        "sign": sign,
        "sample_id": sample_id,
        "total_samples": data['sample_count'],
        "file": out_path
    }

def print_dataset_stats():
    """Prints sample counts for all 50 signs."""
    ensure_dataset_dir()
    print("=" * 50)
    print("  SILENTVOICE - 50-Sign Dataset Status")
    print("=" * 50)
    total = 0
    for sign in VALID_SIGNS:
        data = load_sign_dataset(sign)
        count = data.get("sample_count", 0)
        total += count
        print(f"  {sign:<8} : {count:>4} samples ({get_sign_file_path(sign)})")
    print("-" * 50)
    print(f"  TOTAL    : {total:>4} landmark samples (0 video bytes)")
    print("=" * 50)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="SILENTVOICE Data Collection Utility")
    parser.add_argument("--status", action="store_true", help="Show current dataset sample counts")
    args = parser.parse_args()

    print_dataset_stats()
