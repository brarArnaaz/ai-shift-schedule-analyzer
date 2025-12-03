import pandas as pd
import requests
import streamlit as st

# Backend FastAPI URL
BACKEND_URL = "http://localhost:8000"

# Page config
st.set_page_config(page_title="AI Shift Schedule Analyzer", layout="wide")

st.title("AI Shift Schedule Insight & Conflict Analyzer")

st.markdown(
    "Upload a shift schedule CSV to preview its contents locally. "
    "You can then send it to the backend to see the parsed schedule "
    "and a placeholder analysis result."
)

# --------------------------
# Session state setup
# --------------------------
if "parsed_schedule" not in st.session_state:
    st.session_state["parsed_schedule"] = None

if "analysis_result" not in st.session_state:
    st.session_state["analysis_result"] = None

# --------------------------
# File Upload
# --------------------------

uploaded_file = st.file_uploader("Upload shift schedule CSV", type=["csv"])

if uploaded_file is not None:
    # --- Local preview ---
    st.subheader("Raw CSV Preview (Local)")

    try:
        df = pd.read_csv(uploaded_file)
        st.dataframe(df, use_container_width=True)
    except Exception as e:
        st.error(f"Could not read CSV: {e}")

    # --------------------------
    # Two action buttons
    # --------------------------
    col1, col2 = st.columns(2)

    # ===========================================================
    # Button 1: /schedule/preview (parsed schedule from backend)
    # ===========================================================
    with col1:
        if st.button("Preview Parsed Schedule (from backend)"):
            uploaded_file.seek(0)  # ensure file pointer reset

            files = {
                "file": (uploaded_file.name, uploaded_file.getvalue(), "text/csv")
            }

            with st.spinner("Sending file to backend for parsing..."):
                try:
                    resp = requests.post(
                        f"{BACKEND_URL}/schedule/preview",
                        files=files,
                        timeout=30,
                    )
                except Exception as e:
                    st.error(f"Request to backend failed: {e}")
                else:
                    if resp.ok:
                        st.session_state["parsed_schedule"] = resp.json()
                        st.info("Parsed schedule updated from backend.")
                    else:
                        st.error(f"Backend error {resp.status_code}: {resp.text}")

    # ===========================================================
    # Button 2: /schedule/analyze (placeholder full analysis)
    # ===========================================================
    with col2:
        if st.button("Run Full Analysis (placeholder)"):
            uploaded_file.seek(0)

            files = {
                "file": (uploaded_file.name, uploaded_file.getvalue(), "text/csv")
            }

            with st.spinner("Sending file to backend for analysis..."):
                try:
                    resp = requests.post(
                        f"{BACKEND_URL}/schedule/analyze",
                        files=files,
                        timeout=60,
                    )
                except Exception as e:
                    st.error(f"Request to backend failed: {e}")
                else:
                    if resp.ok:
                        st.session_state["analysis_result"] = resp.json()
                        st.info("Analysis result updated from backend.")
                    else:
                        st.error(f"Backend error {resp.status_code}: {resp.text}")

    # -------------------------------------------------------
    # Display parsed schedule if we have it
    # -------------------------------------------------------
    parsed = st.session_state.get("parsed_schedule")
    if parsed is not None:
        st.subheader("Departments (from backend)")
        depts_df = pd.DataFrame(parsed.get("departments", []))
        st.dataframe(depts_df, use_container_width=True)

        st.subheader("Employees (from backend)")
        emps_df = pd.DataFrame(parsed.get("employees", []))
        st.dataframe(emps_df, use_container_width=True)

        st.subheader("Shifts (from backend)")
        shifts_df = pd.DataFrame(parsed.get("shifts", []))
        st.dataframe(shifts_df, use_container_width=True)

    # -------------------------------------------------------
    # Display analysis result if we have it
    # -------------------------------------------------------
    analysis = st.session_state.get("analysis_result")
    if analysis is not None:
        st.subheader("Overall Risk Score")
        st.metric(
            "Risk Score",
            f"{analysis.get('overall_risk_score', 0):.1f}",
        )

        st.subheader("AI Summary (placeholder)")
        st.write(analysis.get("ai_summary", ""))

        st.subheader("Conflicts (placeholder)")
        conflicts = analysis.get("conflicts", [])
        if conflicts:
            conflicts_df = pd.DataFrame(conflicts)
            st.dataframe(conflicts_df, use_container_width=True)
        else:
            st.info("No conflicts returned yet (logic not implemented).")

        st.subheader("Metrics (placeholder)")
        metrics = analysis.get("metrics", [])
        if metrics:
            metrics_df = pd.DataFrame(metrics)
            st.dataframe(metrics_df, use_container_width=True)
        else:
            st.info("No metrics returned yet (logic not implemented).")
