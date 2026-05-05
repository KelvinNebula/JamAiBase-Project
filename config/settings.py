"""Runtime settings for the JamAI Streamlit app."""

from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    jamai_api_key: str = os.getenv("JAMAI_API_KEY", "")
    jamai_api_key_acoustic: str = os.getenv("JAMAI_API_KEY_ACOUSTIC", "")
    jamai_api_key_talentstream: str = os.getenv("JAMAI_API_KEY_TALENTSTREAM", "")
    jamai_api_key_smartledger: str = os.getenv("JAMAI_API_KEY_SMARTLEDGER", "")
    jamai_base_url: str = os.getenv("JAMAI_API_BASE_URL", "https://cloud.jamaibase.com")
    jamai_project_id: str = os.getenv("JAMAI_PROJECT_ID", "")
    jamai_project_id_acoustic: str = os.getenv(
        "JAMAI_PROJECT_ID_ACOUSTIC",
        "proj_650859c47c4e2ab86e3969d6",
    )
    jamai_project_id_talentstream: str = os.getenv(
        "JAMAI_PROJECT_ID_TALENTSTREAM",
        "proj_113f6d4c79d992b8671fad0a",
    )
    jamai_project_id_smartledger: str = os.getenv("JAMAI_PROJECT_ID_SMARTLEDGER", "")
    request_timeout_seconds: int = int(os.getenv("JAMAI_TIMEOUT_SECONDS", "120"))

    # JamAI model names used in this project.
    model_vl: str = os.getenv("JAMAI_MODEL_VL", "ELLM Qwen3 VL (30B-A3B)")
    model_text: str = os.getenv("JAMAI_MODEL_TEXT", "ELLM Qwen3 (30B-A3B, 2507)")

    sidebar_host_name: str = os.getenv("JAMAI_HOST_NAME", "")
    sidebar_host_url: str = os.getenv("JAMAI_HOST_URL", "")


settings = Settings()
