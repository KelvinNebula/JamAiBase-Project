"""Main Streamlit app entrypoint."""

from __future__ import annotations

import streamlit as st

from components.sidebar import render_sidebar
from app_pages import acoustic_guard, smartledger, talentstream
from services.jamai_client import JamAIClient

st.set_page_config(page_title="JamAI Multi-Project Auditors", layout="wide")


def render_home() -> None:
    st.title("JamAI Base Multi-Project Auditors")
    st.write("Use the left sidebar to open one of the three auditor projects.")

    st.subheader("Dashboard Overview")
    st.write(
        "Welcome to the JamAI Multi-Project Auditor Suite. This dashboard serves as a unified "
        "command center for specialized AI agents built on the JamAI Base orchestration platform. "
        "By leveraging Action-Table-based logic and state-of-the-art Vision-Language Models (VLMs), "
        "this suite automates complex decision-making across three distinct domains: industrial "
        "safety via Acoustic Guard, human capital management via TalentStream AI, and financial "
        "compliance via SmartLedger AI. Each project utilizes a multi-stage reasoning pipeline to "
        "transform raw sensor and document data into quantitative, actionable insights, bridging the "
        "gap between raw data acquisition and industrial-grade automation."
    )

    st.markdown(
        """
        - Acoustic Guard PdM Auditor
        - TalentStream AI: Multi-Stage Resume Auditor
        - SmartLedger AI Auditor
        """
    )


def main() -> None:
    if "current_page" not in st.session_state:
        st.session_state["current_page"] = "home"

    current_page = render_sidebar(st.session_state["current_page"])
    st.session_state["current_page"] = current_page

    client = JamAIClient()
    if current_page == "acoustic_guard":
        acoustic_guard.render_page(client)
    elif current_page == "talentstream":
        talentstream.render_page(client)
    elif current_page == "smartledger":
        smartledger.render_page(client)
    else:
        render_home()


if __name__ == "__main__":
    main()
