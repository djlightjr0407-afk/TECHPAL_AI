import unittest
from engine.diagnostic_engine import create_diagnosis
from engine.ml_engine import SymptomClassifier


class MLClassifierTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.classifier = SymptomClassifier()

    def test_performance_prediction(self):
        result = self.classifier.predict("My applications are very slow and take ages to open")
        self.assertEqual(result["category"], "Performance")
        self.assertGreaterEqual(result["confidence"], 0)
        self.assertLessEqual(result["confidence"], 1)

    def test_prediction_probabilities_sum_to_one(self):
        result = self.classifier.predict("My laptop cannot connect to Wi-Fi")
        self.assertAlmostEqual(sum(result["probabilities"].values()), 1.0, places=5)

    def _shown_category(self, symptom):
        analysis = {"status": "Normal", "findings": []}
        return create_diagnosis(symptom, self.classifier.predict(symptom), analysis, {})["category"]

    def test_clear_symptom_is_not_shown_as_other(self):
        self.assertEqual(self._shown_category("My Wi-Fi keeps disconnecting"), "Network")

    def test_nonsense_is_shown_as_other(self):
        self.assertEqual(self._shown_category("asdfghjkl qwerty"), "Other")

    def test_empty_symptom_rejected(self):
        with self.assertRaises(ValueError):
            self.classifier.predict("  ")


if __name__ == "__main__":
    unittest.main()
