"""Song Analyzer Test UI — upload MP3, see all extracted features."""
import streamlit as st
import tempfile
import os
import sys
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
from analyzer import AudioAnalyzer

st.set_page_config(page_title="Song Analyzer", layout="wide")
st.title("Song Analyzer — Debug View")

uploaded = st.file_uploader("Upload an MP3", type=["mp3"])
if not uploaded:
    st.info("Upload an MP3 to analyze its audio features.")
    st.stop()

# Save to temp file (librosa needs a path)
with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as tmp:
    tmp.write(uploaded.read())
    tmp_path = tmp.name

try:
    with st.spinner("Analyzing..."):
        analyzer = AudioAnalyzer()
        result = analyzer.analyze_file(tmp_path)
finally:
    os.unlink(tmp_path)

# --- Summary ---
st.header("Summary")
cols = st.columns(5)
cols[0].metric("BPM", result["metrics"]["bpm"])
cols[1].metric("Energy", result["metrics"]["energy_score"])
cols[2].metric("Duration", f'{result["metrics"]["duration"]}s')
cols[3].metric("Vocals", "Yes" if result["is_vocal"] else "No")
cols[4].metric("Format", result["preferred_format"])

# --- Moods ---
st.header("AI-Predicted Moods")
st.write(", ".join(f"**{m}**" for m in result["moods"]))

# --- Visual Chart ---
st.header("Key Features")
raw = result["raw_features"]
chart_data = {
    "Spectral Centroid": raw["centroid_mean"],
    "Bandwidth": raw["bandwidth_mean"],
    "Rolloff": raw["rolloff_mean"],
    "Onset Strength": raw["onset_strength"],
    "H/P Ratio": raw["h_p_ratio"],
}
st.bar_chart(pd.DataFrame({"Value": chart_data}))

# --- Raw Sensor Dump ---
st.header("Raw Sensor Dump")

# Flatten arrays into individual rows
rows = {}
for k, v in raw.items():
    if isinstance(v, list):
        for i, val in enumerate(v):
            rows[f"{k}[{i}]"] = round(val, 6)
    else:
        rows[k] = round(v, 6)

st.dataframe(pd.DataFrame({"Feature": rows.keys(), "Value": rows.values()}), use_container_width=True)
