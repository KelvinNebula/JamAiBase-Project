"""Sidebar component for page navigation."""

from __future__ import annotations

import streamlit as st

from config.settings import settings

MENU_OPTIONS = {
    "home": "Jam AI Project",
    "acoustic_guard": "Acoustic Guard PdM Auditor",
    "talentstream": "TalentStream AI: Multi-Stage Resume Auditor",
    "smartledger": "SmartLedger AI Auditor",
}


def render_sidebar(current_page: str = "home") -> str:
    with st.sidebar:
        st.markdown(
            """
<style>
section[data-testid="stSidebar"] .stMarkdown { line-height: 1.2; }
.jamai-sidebar-title { font-size: 22px; font-weight: 700; margin: 6px 0 10px 0; }
.jamai-sidebar-subtitle { font-size: 13px; opacity: 0.85; margin: 0 0 14px 0; }
.jamai-sidebar-group { margin-top: 10px; }
.jamai-sidebar-footer { font-size: 14px; opacity: 0.85; }

/* Keep footer pinned to bottom of sidebar */
section[data-testid="stSidebar"] { position: relative; }
.jamai-sidebar-footer-wrap {
  position: fixed;
  bottom: 14px;
  left: 14px;
  right: 14px;
}

/* Dark-blue active button styling */
section[data-testid="stSidebar"] button[kind="primary"] {
  background: #1e3a8a !important;
  border: 1px solid #1e3a8a !important;
}
section[data-testid="stSidebar"] button[kind="primary"]:hover {
  background: #1d4ed8 !important;
  border: 1px solid #1d4ed8 !important;
}
</style>
""",
            unsafe_allow_html=True,
        )

        st.markdown('<div class="jamai-sidebar-title">JamAI Auditors</div>', unsafe_allow_html=True)
        st.markdown(
            '<div class="jamai-sidebar-subtitle">Select a project page</div>',
            unsafe_allow_html=True,
        )

        # Buttons with selected-state styling. Uses session_state to persist active page.
        selected_page = current_page if current_page in MENU_OPTIONS else "home"
        for key, label in MENU_OPTIONS.items():
            is_active = key == selected_page
            btn_label = f"• {label}" if is_active else label
            if st.button(
                btn_label,
                key=f"nav_{key}",
                use_container_width=True,
                type="primary" if is_active else "secondary",
            ):
                # Update global page state immediately so highlight matches on first click.
                st.session_state["current_page"] = key
                st.rerun()

            st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

        st.divider()

        footer_left = "Powered by JamAI Base"
        if settings.sidebar_host_name:
            if settings.sidebar_host_url:
                footer_left += f" · Host: [{settings.sidebar_host_name}]({settings.sidebar_host_url})"
            else:
                footer_left += f" · Host: {settings.sidebar_host_name}"
        st.markdown(
            f'<div class="jamai-sidebar-footer-wrap"><div class="jamai-sidebar-footer">{footer_left}</div></div>',
            unsafe_allow_html=True,
        )

    return selected_page
