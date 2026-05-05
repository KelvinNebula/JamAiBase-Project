"""Acoustic Guard page renderer."""

from __future__ import annotations

import streamlit as st

from components.action_table import render_action_table
from config.projects import PROJECTS
from services.jamai_client import JamAIClient


def render_page(client: JamAIClient) -> None:
    project = PROJECTS["acoustic_guard"]
    st.title(project.name)
    st.write(project.description)
    st.caption(
        "Note: `reference_audio` is for playback only and is not submitted to JamAI outputs."
    )
    render_action_table(project, client)
