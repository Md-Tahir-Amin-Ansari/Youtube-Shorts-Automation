
import librosa
import numpy as np
import json
import os
import warnings
import joblib

warnings.filterwarnings('ignore')

# ML Artifact Paths
MODEL_PATH = os.path.join(os.path.dirname(__file__), "mood_model.pkl")
BINARIZER_PATH = os.path.join(os.path.dirname(__file__), "mood_binarizer.pkl")

# Load AI Brain if exists
AI_BRAIN = None
AI_BINARIZER = None
try:
    if os.path.exists(MODEL_PATH) and os.path.exists(BINARIZER_PATH):
        AI_BRAIN = joblib.load(MODEL_PATH)
        AI_BINARIZER = joblib.load(BINARIZER_PATH)
        print("[ANALYZER] AI Brain Loaded Successfully.")
except Exception as e:
    print(f"[ANALYZER] Warning: Could not load AI Brain: {e}")

# Mood Fingerprints derived from your song_analyzer.html archetypes
MOOD_ARCHETYPES = {
    "Happy":      {"valence": 90, "energy": 70, "danceability": 75, "acousticness": 20, "instrumentalness": 10, "tempo_min": 100},
    "Sad":        {"valence": 10, "energy": 20, "danceability": 20, "acousticness": 60, "instrumentalness": 20, "tempo_max": 90},
    "Angry":      {"valence": 15, "energy": 95, "danceability": 60, "acousticness": 10, "instrumentalness": 10, "tempo_min": 120},
    "Calm":       {"valence": 60, "energy": 10, "danceability": 10, "acousticness": 80, "instrumentalness": 80, "tempo_max": 100},
    "Energetic":  {"valence": 70, "energy": 90, "danceability": 80, "acousticness": 10, "instrumentalness": 10, "tempo_min": 120},
    "Romantic":   {"valence": 75, "energy": 20, "danceability": 20, "acousticness": 90, "instrumentalness": 30, "tempo_max": 100},
    "Dark":       {"valence": 5,  "energy": 60, "danceability": 20, "acousticness": 20, "instrumentalness": 90},
    "Melancholic":{"valence": 20, "energy": 30, "danceability": 15, "acousticness": 70, "instrumentalness": 40},
    "Euphoric":   {"valence": 95, "energy": 90, "danceability": 85, "acousticness": 10, "instrumentalness": 0,  "tempo_min": 110},
    "Groovy":     {"valence": 70, "energy": 70, "danceability": 95, "acousticness": 30, "instrumentalness": 20, "tempo_min": 90},
    "Focus":      {"valence": 50, "energy": 15, "danceability": 10, "acousticness": 20, "instrumentalness": 95},
    "Tense":      {"valence": 20, "energy": 70, "danceability": 10, "acousticness": 10, "instrumentalness": 80},
    "Epic":       {"valence": 50, "energy": 95, "danceability": 30, "acousticness": 20, "instrumentalness": 90, "dynamic_range_min": 0.5},
    "Lazy":       {"valence": 70, "energy": 5,  "danceability": 10, "acousticness": 50, "instrumentalness": 10, "tempo_max": 90},
    "Dreamy":     {"valence": 60, "energy": 10, "danceability": 10, "acousticness": 90, "instrumentalness": 90, "tempo_max": 90},
    "Scary":      {"valence": 5,  "energy": 80, "danceability": 20, "acousticness": 20, "instrumentalness": 90},
    "Mysterious": {"valence": 30, "energy": 50, "danceability": 10, "acousticness": 20, "instrumentalness": 95},
    "Bright":     {"valence": 90, "energy": 30, "danceability": 30, "acousticness": 50, "instrumentalness": 10}
}

class AudioAnalyzer:
    def __init__(self, sample_duration=30):
        self.sample_duration = sample_duration

    def analyze_file(self, file_path):
        """Extracts mechanical features and assigns moods using the archetypes."""
        filename = os.path.basename(file_path)
        
        # 1. Load Audio
        y, sr = librosa.load(file_path, duration=self.sample_duration)
        duration = librosa.get_duration(y=y, sr=sr)
        
        # 2. Extract Raw Mechanical Features
        tempo, _ = librosa.beat.beat_track(y=y, sr=sr)
        bpm = float(tempo[0]) if hasattr(tempo, '__len__') else float(tempo)
        
        rms = librosa.feature.rms(y=y)
        energy_mean = np.mean(rms)
        energy_var = np.var(rms) 
        
        centroid = librosa.feature.spectral_centroid(y=y, sr=sr)
        centroid_mean = np.mean(centroid)
        
        zcr = librosa.feature.zero_crossing_rate(y)
        zcr_mean = np.mean(zcr)
        
        chroma = librosa.feature.chroma_stft(y=y, sr=sr)
        chroma_mean = np.mean(chroma)
        
        onset_strength = np.mean(librosa.onset.onset_strength(y=y, sr=sr))

        # 3. Extract Raw Sensors (The Ultimate Array)
        sensors = self._extract_raw_sensors(y, sr, bpm)
        
        # 4. Predict Moods (AI Brain vs Legacy Guess)
        if AI_BRAIN and AI_BINARIZER:
            # Flatten features exactly like in training
            feature_vector = [
                sensors['bpm'], sensors['rms_mean'], sensors['rms_var'], sensors['zcr_mean'], 
                sensors['centroid_mean'], sensors['bandwidth_mean'], sensors['rolloff_mean'], 
                sensors['flatness_mean'], sensors['h_p_ratio'], sensors['onset_strength'], sensors['tempo_stability'], sensors['chroma_mean']
            ]
            feature_vector.extend(sensors['mfccs'])
            feature_vector.extend(sensors['contrast'])
            feature_vector.extend(sensors['tonnetz'])
            
            # Predict
            probs = AI_BRAIN.predict_proba([feature_vector])
            # Note: predict_proba for multi-label returns a list of arrays (one per class)
            # We want the probability of each class being "1"
            final_mood_scores = []
            for i, class_probs in enumerate(probs):
                # probability of label i being present
                # class_probs[0] is prob of 0, class_probs[1] is prob of 1
                prob_present = class_probs[0][1] if len(class_probs[0]) > 1 else 0
                final_mood_scores.append({"name": AI_BINARIZER.classes_[i], "score": float(prob_present)})
            
            # Sort and pick top 5
            sorted_moods = sorted(final_mood_scores, key=lambda x: x["score"], reverse=True)
            top_moods = [m["name"] for m in sorted_moods if m["score"] > 0][:5]
            
            # Fallback if no strong predictions
            if not top_moods:
                top_moods = ["Focus", "Calm"] # Default neutral moods
        else:
            # Legacy Guess
            top_moods = ["Energetic", "Epic"] if bpm > 110 else ["Calm", "Dreamy"]
            if sensors["flatness_mean"] > 0.05: top_moods.append("Tense")
        
        # 5. Suitability Metric (Shorts vs Longform)
        # Shorts score rewards: High BPM, High Punch (Onsets), Low Duration, Fast Rhythms.
        # Documentary score rewards: High Energy Variation (narrative movement), Mid-Low BPM.
        shorts_score = (bpm / 120) + (onset_strength * 2) - (energy_var * 10)
        pref_format = "short" if shorts_score > 1.5 else "landscape"
        
        # 6. Vocal Detection
        is_vocal = self._detect_vocals(y, sr)
        
        # Standardized Catalog Formatting
        clean_name = filename.lower().replace(" - ", "___").replace(" ", "_").replace(".mp3", "")
        
        return {
            "name": clean_name,
            "file": filename,
            "moods": top_moods,
            "preferred_format": pref_format,
            "is_vocal": is_vocal,
            "metrics": {
                "bpm": float(round(bpm, 1)),
                "energy_score": float(round(energy_mean * 100, 1)),
                "duration": float(round(duration, 1))
            },
            "raw_features": sensors # THE PURIFIED ML INPUTS
        }

    def _extract_raw_sensors(self, y, sr, bpm):
        """THE ULTIMATE SENSOR ARRAY: Captures pure physics for ML training."""
        
        # --- Core Features ---
        rms = librosa.feature.rms(y=y)
        zcr = librosa.feature.zero_crossing_rate(y)
        centroid = librosa.feature.spectral_centroid(y=y, sr=sr)
        bandwidth = librosa.feature.spectral_bandwidth(y=y, sr=sr)
        rolloff = librosa.feature.spectral_rolloff(y=y, sr=sr)
        flatness = librosa.feature.spectral_flatness(y=y)
        
        # --- Harmonic/Percussive Split (Texture Ratio) ---
        y_harmonic, y_percussive = librosa.effects.hpss(y)
        harmonic_rms = np.mean(librosa.feature.rms(y=y_harmonic))
        percussive_rms = np.mean(librosa.feature.rms(y=y_percussive))
        h_p_ratio = float(harmonic_rms / (percussive_rms + 0.0001))

        # --- Timbral Textures ---
        mfccs = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)
        contrast = librosa.feature.spectral_contrast(y=y, sr=sr)
        
        # --- Harmonic/Tonal Features ---
        chroma = librosa.feature.chroma_stft(y=y, sr=sr)
        tonnetz = librosa.feature.tonnetz(y=librosa.effects.harmonic(y), sr=sr)

        # --- Meta Features ---
        onset_env = librosa.onset.onset_strength(y=y, sr=sr)
        onset_strength_mean = float(np.mean(onset_env))
        
        # Dynamic Range (RMS Variance)
        dynamic_range = float(np.var(rms) * 1000)

        # Tempo Stability (Requires more than 30s usually, but we take the variance of the onset env as proxy)
        tempo_stability = float(np.var(onset_env))

        return {
            "bpm": float(bpm),
            "rms_mean": float(np.mean(rms)),
            "rms_var": dynamic_range,
            "zcr_mean": float(np.mean(zcr)),
            "centroid_mean": float(np.mean(centroid)),
            "bandwidth_mean": float(np.mean(bandwidth)),
            "rolloff_mean": float(np.mean(rolloff)),
            "flatness_mean": float(np.mean(flatness)),
            "h_p_ratio": h_p_ratio,
            "onset_strength": onset_strength_mean,
            "tempo_stability": tempo_stability,
            "chroma_mean": float(np.mean(chroma)),
            "mfccs": [float(m) for m in np.mean(mfccs, axis=1)],
            "contrast": [float(c) for c in np.mean(contrast, axis=1)],
            "tonnetz": [float(t) for t in np.mean(tonnetz, axis=1)]
        }


    def _score_moods(self, features, energy_var):
        results = []
        for name, ideals in MOOD_ARCHETYPES.items():
            # 1. Core Euclidean distance on the 5 main properties
            dist = 0
            for key in ["valence", "energy", "danceability", "acousticness", "instrumentalness"]:
                # Normalize difference to 0-1 scale before squaring
                diff = (features[key] - ideals[key]) / 100.0
                dist += diff ** 2
            
            # 2. SOFT Penalties for tempo and dynamic range (add to distance, not overwrite)
            tempo = features["tempo"]
            if "tempo_min" in ideals and tempo < ideals["tempo_min"]:
                # How far below the minimum? Penalize proportionally
                penalty = ((ideals["tempo_min"] - tempo) / ideals["tempo_min"]) ** 2
                dist += penalty * 0.5  # Weight of 0.5, not 5000
            
            if "tempo_max" in ideals and tempo > ideals["tempo_max"]:
                penalty = ((tempo - ideals["tempo_max"]) / 200) ** 2  # 200 BPM as max scale
                dist += penalty * 0.5
            
            dyn_range = features["dynamic_range"]
            if "dynamic_range_min" in ideals and dyn_range < ideals["dynamic_range_min"]:
                penalty = ((ideals["dynamic_range_min"] - dyn_range) / 100) ** 2
                dist += penalty * 0.3
            
            # 3. Convert distance to a match score (lower distance = higher score)
            score = 1 / (np.sqrt(dist) + 0.001)  # Avoid division by zero
            results.append({"name": name, "score": score})
        
        # 4. Normalize to percentages
        total_score = sum(r["score"] for r in results)
        for r in results:
            r["pct"] = round((r["score"] / total_score) * 100, 2)
        
        # Return sorted by percentage, highest first
        return sorted(results, key=lambda x: x["pct"], reverse=True)

    def _detect_vocals(self, y, sr):
        flatness = librosa.feature.spectral_flatness(y=y)
        return bool(np.mean(flatness) > 0.05) 

def batch_process_bgm(music_dir, output_json, minimal=False):
    """Scans directory for mp3s, analyzes them, and writes a catalog JSON."""
    analyzer = AudioAnalyzer()
    catalog = []
    
    files = [f for f in os.listdir(music_dir) if f.endswith(".mp3")]
    print(f"Found {len(files)} tracks in {music_dir}")
    print(f"Mode: {'Minimal (Production)' if minimal else 'Full (Training)'}")
    
    for filename in files:
        file_path = os.path.join(music_dir, filename)
        try:
            result = analyzer.analyze_file(file_path)
            
            if minimal:
                # Production format for bgm_catalog.json
                entry = {
                    "name": result["name"],
                    "file": result["file"],
                    "moods": result["moods"]
                }
            else:
                # Full training format with all sensors
                entry = {
                    "name": result["name"],
                    "file": result["file"],
                    "moods": result["moods"],
                    "preferred_format": result["preferred_format"],
                    "metrics": result["metrics"],
                    "raw_features": result["raw_features"]
                }
            
            catalog.append(entry)
            print(f"  [OK] {filename} -> {result['moods'][:2]}")
        except Exception as e:
            print(f"  [ERROR] Failed to analyze {filename}: {e}")
            
    with open(output_json, "w", encoding="utf-8") as f:
        json.dump(catalog, f, indent=2)
    print(f"\nDone! Catalog saved to {output_json}")

if __name__ == "__main__":
    # Example usage:
    # batch_process_bgm("path/to/bgm/folder", "bgm_catalog.json")
    print("Analyzer ready for batch processing.")
