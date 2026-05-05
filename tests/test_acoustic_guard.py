from config.projects import PROJECTS
from services.jamai_client import JamAIClient


def test_acoustic_guard_config_exists() -> None:
    project = PROJECTS["acoustic_guard"]
    assert project.name == "Acoustic Guard PdM Auditor"
    assert project.action_table_name == "Pump_Diagnostics_Action"
    assert [item.key for item in project.outputs] == [
        "audit_report",
        "pdm_metrics",
        "safety_verdict",
    ]


def test_acoustic_guard_payload_and_output_mapping() -> None:
    client = JamAIClient()
    payload = client.build_action_table_payload(
        table_name="Pump_Diagnostics_Action",
        inputs={
            "pump_photo": {"name": "pump.png", "content": b"image-bytes"},
            "pump_spectrogram": {"name": "mel.png", "content": b"image-bytes"},
            "ammonia_ppm": "37",
        },
    )
    assert payload["table_name"] == "Pump_Diagnostics_Action"
    assert sorted(payload["inputs"].keys()) == ["ammonia_ppm", "pump_photo", "pump_spectrogram"]
    assert payload["inputs"]["pump_photo"]["content"] == "aW1hZ2UtYnl0ZXM="

    output = client.extract_action_table_outputs(
        data={
            "outputs": {
                "audit_report": "report text",
                "pdm_metrics": "metric text",
                "safety_verdict": "safe with caution",
            }
        },
        output_keys=["audit_report", "pdm_metrics", "safety_verdict"],
    )
    assert output["audit_report"] == "report text"
    assert output["pdm_metrics"] == "metric text"
    assert output["safety_verdict"] == "safe with caution"
