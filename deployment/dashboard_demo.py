"""Zero-key, public, sample-only DataPulse demonstration."""
import tempfile
from pathlib import Path
import pandas as pd
import streamlit as st
from demo_data import PRESETS, prepare, query

st.set_page_config(page_title="DataPulse | Public Demo", page_icon="◈", layout="wide")
st.title("◈ DataPulse")
st.caption("DATA WORKSPACE / PUBLIC SAMPLE DEMO")
st.info("Explore the included sample CSV. Public uploads, shared database writes, arbitrary SQL, and paid LLM calls are disabled. Run DataPulse locally for all features.")

@st.cache_resource
def sample_workspace():
    # This resource lives only in the runtime and contains no visitor data.
    directory = tempfile.TemporaryDirectory(prefix="datapulse-demo-")
    db = Path(directory.name) / "sample.db"
    return directory, db, prepare(db)

_, db, profile = sample_workspace()
studio, sql = st.tabs(["Dataset studio", "SQL explorer"])
with studio:
    a, b, c = st.columns(3)
    a.metric("Rows", profile["rows"])
    b.metric("Columns", profile["columns"])
    c.metric("Duplicate rows", profile["duplicate_rows"])
    st.subheader("Column profiles")
    st.dataframe(pd.DataFrame(profile["column_profiles"]), use_container_width=True)
    st.subheader("Numeric statistics")
    st.json(profile["numeric_summary"])
with sql:
    preset = st.selectbox("Choose a read-only SQL query", list(PRESETS))
    st.code(PRESETS[preset], language="sql")
    if st.button("Run query", type="primary"):
        result = query(preset, db)
        frame = pd.DataFrame(result["rows"], columns=result["columns"])
        st.dataframe(frame, use_container_width=True)
        st.caption(f"{result['row_count']} rows returned")
        st.download_button("Download sample results", frame.to_csv(index=False), "datapulse_demo_results.csv", "text/csv")
