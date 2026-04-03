from sklearn.datasets import load_wine
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
import numpy as np

class WineModel:
    def __init__(self):
        data = load_wine()
        X_train, X_test, y_train, y_test = train_test_split(
            data.data, data.target, test_size=0.2, random_state=42
        )
        self.model = RandomForestClassifier(n_estimators=10, random_state=42)
        self.model.fit(X_train, y_train)
        self.target_names = data.target_names

    def predict(self, features: list):
        arr = np.array(features).reshape(1, -1)
        pred = self.model.predict(arr)[0]
        proba = self.model.predict_proba(arr)[0][pred]
        return self.target_names[pred], float(proba)

# Instance globale
wine_model = WineModel()