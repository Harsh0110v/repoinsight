import streamlit as st


def apply_styles():
    st.markdown("""
        <style>

        html, body, [class*="css"] {
            font-family: "Segoe UI", Arial, sans-serif;
        }

        .stApp {
            font-family: "Segoe UI", Arial, sans-serif;
        }

        h1 {
            font-size: 2.2rem !important;
            font-weight: 700 !important;
            letter-spacing: -0.5px;
        }

        h2 {
            font-size: 1.65rem !important;
            font-weight: 600 !important;
        }

        h3 {
            font-size: 1.25rem !important;
            font-weight: 600 !important;
        }

        .stMarkdown p {
            font-size: 1rem;
            line-height: 1.7;
        }

        .stMarkdown li {
            font-size: 1rem;
            line-height: 1.7;
        }

        [data-testid="stMetric"] {
            background-color: #1E293B;
            border: 1px solid #334155;
            border-radius: 12px;
            padding: 18px;
        }

        [data-testid="stMetricValue"] {
            font-size: 1.9rem;
            font-weight: 700;
        }

        [data-testid="stSidebar"] {
            border-right: 1px solid #334155;
        }

        .stButton button {
            border-radius: 8px;
            font-weight: 600;
            min-height: 42px;
        }

        .block-container {
            padding-top: 2rem;
            padding-bottom: 3rem;
            max-width: 1500px;
        }

        </style>
    """, unsafe_allow_html=True)