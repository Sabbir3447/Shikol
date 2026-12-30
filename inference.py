"""Reusable inference component for the AI4BD digit-recognition assessment."""
import numpy as np


class DigitRecognizer:
    """Wrap a fitted sklearn classifier; no training occurs during prediction."""

    def __init__(self, model, confidence_threshold):
        if not hasattr(model, "predict_proba") or not hasattr(model, "classes_"):
            raise TypeError("model must be a fitted classifier with predict_proba().")
        if not isinstance(confidence_threshold, (int, float)) or not 0.0 <= confidence_threshold <= 1.0:
            raise ValueError("confidence_threshold must be between 0 and 1.")
        self.model = model
        self.confidence_threshold = float(confidence_threshold)

    def predict(self, image):
        """Predict one normalized 8x8 NumPy image and return a structured dict."""
        if not isinstance(image, np.ndarray):
            raise TypeError("image must be a numpy.ndarray.")
        if image.shape != (8, 8):
            raise ValueError("image must have shape (8, 8).")
        if image.dtype.kind not in "iuf":
            raise TypeError("image must contain real numeric values.")
        if not np.isfinite(image).all():
            raise ValueError("image must not contain NaN or infinity.")
        if np.any(image < 0.0) or np.any(image > 1.0):
            raise ValueError("image values must be in [0, 1].")

        probabilities = self.model.predict_proba(image.reshape(1, 64))[0]
        best = int(np.argmax(probabilities))
        confidence = float(probabilities[best])
        return {
            "predicted_digit": int(self.model.classes_[best]),
            "confidence": confidence,
            "decision": "ACCEPT" if confidence >= self.confidence_threshold else "REVIEW",
        }
