
import json
import os
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import MultiLabelBinarizer
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
import joblib

# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RUBRICS_FILE = os.path.join(BASE_DIR, "rubrics.json")
MODEL_OUTPUT = os.path.join(BASE_DIR, "mood_model.pkl")
BINARIZER_OUTPUT = os.path.join(BASE_DIR, "mood_binarizer.pkl")

def train_ai_brain():
    print("--- 🧠 TRAINING AI MUSIC BRAIN ---")
    
    # 1. Load Rubrics
    if not os.path.exists(RUBRICS_FILE):
        print(f"Error: {RUBRICS_FILE} not found!")
        return
        
    with open(RUBRICS_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    print(f"Loaded {len(data)} labeled songs.")

    # 2. Extract Features (X) and Labels (y)
    X_list = []
    y_list = []
    
    for entry in data:
        # Flatten raw_features (handling nested lists like mfccs, contrast, tonnetz)
        f = entry['raw_features']
        feature_vector = [
            f['bpm'], f['rms_mean'], f['rms_var'], f['zcr_mean'], 
            f['centroid_mean'], f['bandwidth_mean'], f['rolloff_mean'], 
            f['flatness_mean'], f['h_p_ratio'], f['onset_strength'], f['tempo_stability'], f['chroma_mean']
        ]
        # Append lists
        feature_vector.extend(f['mfccs'])
        feature_vector.extend(f['contrast'])
        feature_vector.extend(f['tonnetz'])
        
        X_list.append(feature_vector)
        y_list.append(entry['moods'])

    X = np.array(X_list)
    
    # 3. Encode Multi-Label Targets
    mlb = MultiLabelBinarizer()
    y = mlb.fit_transform(y_list)
    print(f"Binarized {len(mlb.classes_)} unique moods: {mlb.classes_}")

    # 4. Train Model
    # We use a small test split just to check sanity, but train on most
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.1, random_state=42)
    
    print("Fitting Random Forest Model...")
    # n_estimators=100 is good for small datasets to avoid overfitting while maintaining depth
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)
    
    # 5. Evaluate (roughly, given small dataset)
    score = model.score(X_test, y_test)
    print(f"Model Sanity Score (Accuracy): {score*100:.1f}%")

    # 6. Save Artifacts
    print(f"Saving model to {MODEL_OUTPUT}...")
    joblib.dump(model, MODEL_OUTPUT)
    joblib.dump(mlb, BINARIZER_OUTPUT)
    
    print("\nSUCCESS: AI Brain is now alive and ready to predict!")

if __name__ == "__main__":
    train_ai_brain()
