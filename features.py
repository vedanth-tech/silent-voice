"""
SILENTVOICE - Feature Extraction Module (Phase 4 / Stable Invariant Engine)
Extracts 70 geometric features from 21 MediaPipe hand landmarks:
- Complete 3D palm-aligned orthonormal coordinates (invariant to hand distance and scale).
- Global hand orientation signals (palm normal and pointing direction) to distinguish
  orientation-specific signs (e.g. HELLO vs BAD, GO vs WHERE).
- Normalized fingertip distances from palm.
- Inter-finger span distances.
- Mirror-invariant reflection for Left hand.
"""

import math
from typing import List, Dict, Any, Union

WRIST = 0
THUMB_TIP = 4
INDEX_MCP = 5
INDEX_TIP = 8
MIDDLE_MCP = 9
MIDDLE_TIP = 12
RING_MCP = 13
RING_TIP = 16
PINKY_MCP = 17
PINKY_TIP = 20

FINGERTIP_INDICES = [THUMB_TIP, INDEX_TIP, MIDDLE_TIP, RING_TIP, PINKY_TIP]

def euclidean_distance(p1: Dict[str, float], p2: Dict[str, float]) -> float:
    return math.sqrt(
        (p1['x'] - p2['x']) ** 2 +
        (p1['y'] - p2['y']) ** 2 +
        (p1.get('z', 0.0) - p2.get('z', 0.0)) ** 2
    )

def extract_features(landmarks: List[Union[Dict[str, float], List[float]]], handedness: str = "Right") -> List[float]:
    """
    Extracts a 70-dimensional 3D rotation-invariant and orientation-aware feature vector
    from 21 MediaPipe hand landmarks.
    """
    if len(landmarks) < 21:
        raise ValueError(f"Expected 21 landmarks, received {len(landmarks)}")

    pts = []
    for pt in landmarks:
        if isinstance(pt, dict):
            pts.append({'x': float(pt['x']), 'y': float(pt['y']), 'z': float(pt.get('z', 0.0))})
        else:
            pts.append({'x': float(pt[0]), 'y': float(pt[1]), 'z': float(pt[2]) if len(pt) > 2 else 0.0})

    wrist = pts[WRIST]
    middle_mcp = pts[MIDDLE_MCP]
    index_mcp = pts[INDEX_MCP]

    # Primary vector u = Wrist -> Middle MCP
    ux = middle_mcp['x'] - wrist['x']
    uy = middle_mcp['y'] - wrist['y']
    uz = middle_mcp.get('z', 0.0) - wrist.get('z', 0.0)
    palm_scale = math.sqrt(ux * ux + uy * uy + uz * uz)
    if palm_scale < 1e-6:
        palm_scale = 1.0

    u_hat_x = ux / palm_scale
    u_hat_y = uy / palm_scale
    u_hat_z = uz / palm_scale

    # Secondary vector v = Wrist -> Index MCP
    vx = index_mcp['x'] - wrist['x']
    vy = index_mcp['y'] - wrist['y']
    vz = index_mcp.get('z', 0.0) - wrist.get('z', 0.0)

    # Palm normal vector w = u x v
    wx = uy * vz - uz * vy
    wy = uz * vx - ux * vz
    wz = ux * vy - uy * vx
    norm_w = math.sqrt(wx * wx + wy * wy + wz * wz)
    if norm_w < 1e-6:
        w_hat_x, w_hat_y, w_hat_z = 0.0, 0.0, 1.0
    else:
        w_hat_x = wx / norm_w
        w_hat_y = wy / norm_w
        w_hat_z = wz / norm_w

    # Lateral axis v_perp = w_hat x u_hat
    v_perp_x = w_hat_y * u_hat_z - w_hat_z * u_hat_y
    v_perp_y = w_hat_z * u_hat_x - w_hat_x * u_hat_z
    v_perp_z = w_hat_x * u_hat_y - w_hat_y * u_hat_x
    norm_v = math.sqrt(v_perp_x * v_perp_x + v_perp_y * v_perp_y + v_perp_z * v_perp_z)
    if norm_v > 1e-6:
        v_perp_x /= norm_v
        v_perp_y /= norm_v
        v_perp_z /= norm_v

    is_left = str(handedness).strip().lower() == "left"
    features = []

    # 1. 3D Coordinates in palm frame with orientation slots (60 values for points 1-20)
    for i in range(1, 21):
        if i == 9:
            # Point 9 (Middle MCP): Primary vector direction in camera space
            orient_ux = -u_hat_x if is_left else u_hat_x
            features.extend([orient_ux, u_hat_y, w_hat_z])
            continue
        if i == 5:
            # Point 5 (Index MCP): Lateral orientation
            pt = pts[i]
            dx = pt['x'] - wrist['x']
            dy = pt['y'] - wrist['y']
            dz = pt.get('z', 0.0) - wrist.get('z', 0.0)
            proj_x = (dx * v_perp_x + dy * v_perp_y + dz * v_perp_z) / palm_scale
            if is_left:
                proj_x = -proj_x
            proj_y = (dx * u_hat_x + dy * u_hat_y + dz * u_hat_z) / palm_scale
            features.extend([proj_x, proj_y, w_hat_y])
            continue

        pt = pts[i]
        dx = pt['x'] - wrist['x']
        dy = pt['y'] - wrist['y']
        dz = pt.get('z', 0.0) - wrist.get('z', 0.0)

        proj_x = (dx * v_perp_x + dy * v_perp_y + dz * v_perp_z) / palm_scale
        if is_left:
            proj_x = -proj_x
        proj_y = (dx * u_hat_x + dy * u_hat_y + dz * u_hat_z) / palm_scale
        proj_z = (dx * w_hat_x + dy * w_hat_y + dz * w_hat_z) / palm_scale

        features.extend([proj_x, proj_y, proj_z])

    # 2. Normalized distances from wrist to each fingertip (5 values)
    for tip_idx in FINGERTIP_INDICES:
        dist = euclidean_distance(wrist, pts[tip_idx]) / palm_scale
        features.append(dist)

    # 3. Normalized inter-finger distances (4 values)
    features.append(euclidean_distance(pts[THUMB_TIP], pts[INDEX_TIP]) / palm_scale)
    features.append(euclidean_distance(pts[THUMB_TIP], pts[PINKY_TIP]) / palm_scale)
    features.append(euclidean_distance(pts[INDEX_TIP], pts[MIDDLE_TIP]) / palm_scale)
    features.append(euclidean_distance(pts[RING_TIP], pts[PINKY_TIP]) / palm_scale)

    # 4. Handedness signal feature (1 value: +1.0 for Right, -1.0 for Left, 0.0 for Unknown)
    if is_left:
        hand_signal = -1.0
    elif str(handedness).strip().lower() == "right":
        hand_signal = 1.0
    else:
        hand_signal = 0.0
    features.append(hand_signal)

    return features


def _to_pt(pt: Union[Dict[str, float], List[float]]) -> Dict[str, float]:
    if isinstance(pt, dict):
        return {'x': float(pt['x']), 'y': float(pt['y']), 'z': float(pt.get('z', 0.0))}
    return {'x': float(pt[0]), 'y': float(pt[1]), 'z': float(pt[2]) if len(pt) > 2 else 0.0}


def extract_two_hand_features(
    left_landmarks: List[Union[Dict[str, float], List[float]]],
    right_landmarks: List[Union[Dict[str, float], List[float]]],
    prev_left: List[Union[Dict[str, float], List[float]]] = None,
    prev_right: List[Union[Dict[str, float], List[float]]] = None,
) -> List[float]:
    """
    Extracts a 154-dimensional paired two-hand feature vector:
    70 Left + 70 Right + 14 inter-hand relational geometry & movement features.
    """
    if len(left_landmarks) < 21 or len(right_landmarks) < 21:
        raise ValueError("Two-hand feature extraction requires 21 landmarks for both Left and Right hands.")

    left_feat = extract_features(left_landmarks, handedness="Left")
    right_feat = extract_features(right_landmarks, handedness="Right")

    lp = [_to_pt(p) for p in left_landmarks[:21]]
    rp = [_to_pt(p) for p in right_landmarks[:21]]

    lw, rw = lp[WRIST], rp[WRIST]
    lm, rm = lp[MIDDLE_MCP], rp[MIDDLE_MCP]
    li, ri = lp[INDEX_MCP], rp[INDEX_MCP]

    palm_l = euclidean_distance(lw, lm) or 0.15
    palm_r = euclidean_distance(rw, rm) or 0.15
    avg_palm = (palm_l + palm_r) * 0.5 or 0.15

    dx = (rw['x'] - lw['x']) / avg_palm
    dy = (rw['y'] - lw['y']) / avg_palm
    dz = (rw['z'] - lw['z']) / avg_palm
    wrist_dist = euclidean_distance(lw, rw) / avg_palm
    index_tip_dist = euclidean_distance(lp[INDEX_TIP], rp[INDEX_TIP]) / avg_palm
    thumb_tip_dist = euclidean_distance(lp[THUMB_TIP], rp[THUMB_TIP]) / avg_palm
    palm_center_dist = euclidean_distance(lm, rm) / avg_palm
    vertical_symmetry = abs(lw['y'] - rw['y']) / avg_palm
    crossed_delta = (lw['x'] - rw['x']) / avg_palm

    def _vecs(w, m, idx):
        ux, uy, uz = m['x'] - w['x'], m['y'] - w['y'], m['z'] - w['z']
        u_len = math.sqrt(ux * ux + uy * uy + uz * uz) or 1.0
        vx, vy, vz = idx['x'] - w['x'], idx['y'] - w['y'], idx['z'] - w['z']
        nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
        n_len = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
        return (ux / u_len, uy / u_len, uz / u_len), (nx / n_len, ny / n_len, nz / n_len)

    u_l, n_l = _vecs(lw, lm, li)
    u_r, n_r = _vecs(rw, rm, ri)
    normal_dot = sum(n_l[i] * n_r[i] for i in range(3))
    up_dot = sum(u_l[i] * u_r[i] for i in range(3))

    move_l = move_r = delta_dist = 0.0
    if prev_left and prev_right and len(prev_left) >= 21 and len(prev_right) >= 21:
        plw = _to_pt(prev_left[WRIST])
        prw = _to_pt(prev_right[WRIST])
        move_l = euclidean_distance(lw, plw) / avg_palm
        move_r = euclidean_distance(rw, prw) / avg_palm
        prev_dist = euclidean_distance(plw, prw) / avg_palm
        delta_dist = wrist_dist - prev_dist

    return left_feat + right_feat + [
        wrist_dist, dx, dy, dz,
        index_tip_dist, thumb_tip_dist, palm_center_dist,
        normal_dot, up_dot,
        vertical_symmetry, crossed_delta,
        move_l, move_r, delta_dist,
    ]
