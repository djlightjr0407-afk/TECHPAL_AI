"""Small TF-IDF + Logistic Regression symptom text classifier."""
from pathlib import Path
import csv

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline


class SymptomClassifier:
    """Train a reproducible text classifier from the bundled CSV dataset.

    The bundled examples are educational seed data, not a clinical/technical
    ground-truth dataset. Confidence is model confidence, not fault probability.
    """
    def __init__(self, dataset_path=None):
        self.dataset_path = Path(dataset_path) if dataset_path else (
            Path(__file__).resolve().parents[1] / "data" / "symptoms.csv"
        )
        self.model = None
        self.categories = set()
        self.train()

    def train(self):
        texts, labels = [], []
        with self.dataset_path.open("r", encoding="utf-8", newline="") as csv_file:
            for row in csv.DictReader(csv_file):
                text = row["symptom"].strip()
                label = row["category"].strip()
                if text and label:
                    texts.append(text)
                    labels.append(label)
        if len(set(labels)) < 2 or len(texts) < 8:
            raise ValueError("The symptom dataset needs at least 8 examples across 2 or more categories.")

        self.model = Pipeline([
            ("tfidf", TfidfVectorizer(ngram_range=(1, 2), lowercase=True, strip_accents="unicode")),
            ("classifier", LogisticRegression(C=30, max_iter=1000, class_weight="balanced")),
        ])
        self.model.fit(texts, labels)
        self.categories = set(labels)
        self.training_examples = len(texts)
        return self

    def predict(self, symptom):
        if not symptom or not symptom.strip():
            raise ValueError("Please provide a symptom description.")
        if self.model is None:
            raise RuntimeError("The model has not been trained.")
        probabilities = self.model.predict_proba([symptom])
        classes = self.model.named_steps["classifier"].classes_
        best_index = int(probabilities[0].argmax())
        return {
            "category": str(classes[best_index]),
            "confidence": float(probabilities[0][best_index]),
            "probabilities": {
                str(label): float(probabilities[0][index])
                for index, label in enumerate(classes)
            },
            "training_examples": self.training_examples,
        }
