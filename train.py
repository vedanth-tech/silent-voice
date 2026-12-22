"""
SILENTVOICE - Robust Pure-NumPy Model Training Pipeline (Phase 4 / Stable 50-Sign Upgrade)
Trains a 50-sign Softmax Classifier with L2 regularization using pure NumPy.
Generates confusion matrix and class separation diagnostic reports.
Exports model weights to model/sign_model.json.
"""

import os
import json
import numpy as np

from features import extract_features
from translation import get_all_signs

DATASET_DIR = os.path.join("dataset", "landmarks")
MODEL_DIR = "model"
REPORTS_DIR = "reports"
SIGNS = get_all_signs()
CONFIDENCE_THRESHOLD = 0.70  # Below this, return 'Uncertain'

class RobustSoftmaxClassifier:
    """
    Multinomial Logistic Regression (Softmax Classifier) implemented in pure NumPy.
    Trained with Adam optimizer and calibrated L2 weight decay.
    """
    def __init__(self, num_classes=50, num_features=70, lr=0.05, l2_reg=0.00001):
        self.num_classes = num_classes
        self.num_features = num_features
        self.lr = lr
        self.l2_reg = l2_reg

        # Xavier / Glorot Initialization
        limit = np.sqrt(6.0 / (num_features + num_classes))
        self.W = np.random.uniform(-limit, limit, (num_classes, num_features)).astype(np.float32)
        self.b = np.zeros(num_classes, dtype=np.float32)

        # Feature normalization parameters
        self.mean = np.zeros(num_features, dtype=np.float32)
        self.scale = np.ones(num_features, dtype=np.float32)

    def fit_scaler(self, X):
        self.mean = np.mean(X, axis=0)
        self.scale = np.std(X, axis=0)
        self.scale[self.scale < 1e-6] = 1.0

    def transform(self, X):
        return (X - self.mean) / self.scale

    @staticmethod
    def softmax(z):
        # Numerically stable softmax
        exp_z = np.exp(z - np.max(z, axis=1, keepdims=True))
        return exp_z / np.sum(exp_z, axis=1, keepdims=True)

    def fit(self, X, y, epochs=700, batch_size=32):
        self.fit_scaler(X)
        X_norm = self.transform(X)
        num_samples = X.shape[0]

        # One-hot encode targets
        Y = np.zeros((num_samples, self.num_classes), dtype=np.float32)
        Y[np.arange(num_samples), y] = 1.0

        # Adam optimizer state
        mW, vW = np.zeros_like(self.W), np.zeros_like(self.W)
        mb, vb = np.zeros_like(self.b), np.zeros_like(self.b)
        beta1, beta2, eps = 0.9, 0.999, 1e-8

        t = 0
        for epoch in range(1, epochs + 1):
            indices = np.random.permutation(num_samples)
            X_shuffled = X_norm[indices]
            Y_shuffled = Y[indices]

            for i in range(0, num_samples, batch_size):
                t += 1
                xb = X_shuffled[i:i + batch_size]
                yb = Y_shuffled[i:i + batch_size]
                m = xb.shape[0]

                # Forward pass
                logits = np.dot(xb, self.W.T) + self.b
                probs = self.softmax(logits)

                # Gradient with L2 regularization
                err = probs - yb
                grad_W = np.dot(err.T, xb) / m + self.l2_reg * self.W
                grad_b = np.sum(err, axis=0) / m

                # Adam updates for W
                mW = beta1 * mW + (1 - beta1) * grad_W
                vW = beta2 * vW + (1 - beta2) * (grad_W ** 2)
                m_hat = mW / (1 - beta1 ** t)
                v_hat = vW / (1 - beta2 ** t)
                self.W -= self.lr * m_hat / (np.sqrt(v_hat) + eps)

                # Adam updates for b
                mb = beta1 * mb + (1 - beta1) * grad_b
                vb = beta2 * vb + (1 - beta2) * (grad_b ** 2)
                mb_hat = mb / (1 - beta1 ** t)
                vb_hat = vb / (1 - beta2 ** t)
                self.b -= self.lr * mb_hat / (np.sqrt(vb_hat) + eps)

    def predict_proba(self, X):
        X_norm = self.transform(X)
        logits = np.dot(X_norm, self.W.T) + self.b
        return self.softmax(logits)

    def predict(self, X):
        probs = self.predict_proba(X)
        return np.argmax(probs, axis=1), np.max(probs, axis=1)

def load_dataset():
    """Loads landmark JSON datasets and extracts handedness-aware features."""
    X = []
    y = []
    counts = {}

    for label_idx, sign in enumerate(SIGNS):
        file_path = os.path.join(DATASET_DIR, f"{sign.lower()}.json")
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Missing dataset file: {file_path}. Run seed_dataset.py first.")

        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        samples = data.get("samples", [])
        counts[sign] = len(samples)

        for sample in samples:
            landmarks = sample.get("landmarks", [])
            handedness = sample.get("handedness", "Right")
            if len(landmarks) == 21:
                feat = extract_features(landmarks, handedness=handedness)
                X.append(feat)
                y.append(label_idx)

    return np.array(X, dtype=np.float32), np.array(y, dtype=np.int64), counts

def compute_confusion_and_separation(clf, X, y):
    """
    Evaluates confusion matrix, precision per class, and inter-class centroid distances.
    """
    num_classes = len(SIGNS)
    probs = clf.predict_proba(X)
    preds = np.argmax(probs, axis=1)

    confusion = np.zeros((num_classes, num_classes), dtype=int)
    for true_label, pred_label in zip(y, preds):
        confusion[true_label, pred_label] += 1

    # Centroids in normalized feature space
    X_norm = clf.transform(X)
    centroids = np.zeros((num_classes, X.shape[1]), dtype=np.float32)
    for c in range(num_classes):
        c_idx = np.where(y == c)[0]
        if len(c_idx) > 0:
            centroids[c] = np.mean(X_norm[c_idx], axis=0)

    # Pairwise centroid distances
    dist_matrix = np.zeros((num_classes, num_classes), dtype=float)
    closest_pairs = []
    for i in range(num_classes):
        for j in range(i + 1, num_classes):
            dist = float(np.linalg.norm(centroids[i] - centroids[j]))
            dist_matrix[i, j] = dist
            dist_matrix[j, i] = dist
            closest_pairs.append({
                "class_a": SIGNS[i],
                "class_b": SIGNS[j],
                "centroid_distance": round(dist, 3)
            })

    closest_pairs.sort(key=lambda item: item["centroid_distance"])

    # Per-class accuracy
    class_accuracies = {}
    for c in range(num_classes):
        total = np.sum(confusion[c, :])
        correct = confusion[c, c]
        acc = (correct / total * 100.0) if total > 0 else 0.0
        class_accuracies[SIGNS[c]] = {
            "total_samples": int(total),
            "correct": int(correct),
            "accuracy_percent": round(float(acc), 2)
        }

    return {
        "confusion_matrix": confusion.tolist(),
        "class_accuracies": class_accuracies,
        "closest_sign_pairs": closest_pairs[:10],
        "all_distances_min": round(float(np.min([p["centroid_distance"] for p in closest_pairs])), 3)
    }

def train_model():
    """Trains the sign classifier, generates diagnostic report, and exports model weights."""
    os.makedirs(MODEL_DIR, exist_ok=True)
    os.makedirs(REPORTS_DIR, exist_ok=True)

    print("=" * 65)
    print("  SILENTVOICE - 50-Sign Invariant Softmax Classifier Training")
    print("=" * 65)

    # 1. Load Data
    X, y, counts = load_dataset()
    print(f"\n[1] Loaded {len(X)} samples across {len(SIGNS)} classes (70 features)")

    # 2. Stratified 80/20 train/test split
    np.random.seed(42)
    train_idx = []
    test_idx = []
    for cls in range(len(SIGNS)):
        cls_indices = np.where(y == cls)[0]
        np.random.shuffle(cls_indices)
        split = int(0.8 * len(cls_indices))
        train_idx.extend(cls_indices[:split])
        test_idx.extend(cls_indices[split:])

    X_train, y_train = X[train_idx], y[train_idx]
    X_test, y_test = X[test_idx], y[test_idx]

    print(f"[2] Dataset Split: {len(X_train)} Train / {len(X_test)} Test")

    # 3. Train Model
    clf = RobustSoftmaxClassifier(num_classes=len(SIGNS), num_features=70, lr=0.05, l2_reg=0.00001)
    clf.fit(X_train, y_train, epochs=850, batch_size=32)

    # 4. Evaluate Test Accuracy
    preds, confs = clf.predict(X_test)
    acc = np.mean(preds == y_test)
    print(f"\n[3] Model Training Complete!")
    print(f"    Overall Test Accuracy across 50 signs: {acc * 100:.2f}%\n")

    # 5. Diagnostic Separation Report
    diag = compute_confusion_and_separation(clf, X_test, y_test)
    report_path = os.path.join(REPORTS_DIR, "confusion_report.json")
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(diag, f, indent=2)
    print(f"[4] Diagnostic Report Saved: {report_path}")
    print("    Top 5 Closest Sign Pairs in Feature Space:")
    for pair in diag["closest_sign_pairs"][:5]:
        print(f"      - {pair['class_a']} <-> {pair['class_b']}: Centroid Distance = {pair['centroid_distance']}")

    # 6. Export JSON Model (For Browser and Python inference)
    centroids = []
    X_all_scaled = clf.transform(X)
    for cls in range(len(SIGNS)):
        cls_idx = np.where(y == cls)[0]
        if len(cls_idx) > 0:
            c_mean = np.mean(X_all_scaled[cls_idx], axis=0)
        else:
            c_mean = np.zeros(70, dtype=np.float32)
        centroids.append([round(float(v), 6) for v in c_mean])

    model_json = {
        "model_type": "softmax_classifier",
        "framework": "numpy_pure",
        "version": "2.2.0",
        "classes": SIGNS,
        "feature_dim": 70,
        "confidence_threshold": CONFIDENCE_THRESHOLD,
        "accuracy": round(float(acc) * 100, 2),
        "scaler": {
            "mean": [round(float(v), 6) for v in clf.mean],
            "scale": [round(float(v), 6) for v in clf.scale]
        },
        "weights": [[round(float(w), 6) for w in row] for row in clf.W],
        "intercept": [round(float(b), 6) for b in clf.b],
        "centroids": centroids
    }

    json_path = os.path.join(MODEL_DIR, "sign_model.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(model_json, f, indent=2)
    print(f"\n[5] Saved Trained Model: {json_path}")
    print("=" * 65)

    return acc

if __name__ == "__main__":
    train_model()
