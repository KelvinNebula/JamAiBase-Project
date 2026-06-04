"""TalentStream page renderer."""

from __future__ import annotations

import streamlit as st

from components.action_table import render_action_table
from config.projects import PROJECTS
from services.jamai_client import JamAIClient


def render_page(client: JamAIClient) -> None:
    project = PROJECTS["talentstream"]
    st.title(project.name)
    st.write(project.description)
    render_action_table(project, client)
