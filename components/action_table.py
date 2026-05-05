"""Reusable action table UI for all auditor pages."""

from __future__ import annotations

from typing import Any, Iterable

import streamlit as st

from models.schemas import ActionResult, ProjectConfig
from services.jamai_client import JamAIClient


def render_action_table(project: ProjectConfig, client: JamAIClient) -> None:
    st.subheader("Action Table")
    st.write("Provide required inputs, then run this JamAI action table.")

    inputs = _render_inputs(project)

    if not project.outputs:
        st.info("No output columns configured for this page.")
        return

    resolved_api_key = client.resolve_api_key(project.api_key_env)
    if not resolved_api_key:
        st.warning(
            "Missing API key. Set project key in `.env` "
            f"(`{project.api_key_env}`) or fallback `JAMAI_API_KEY`."
        )
        return

    run_all = st.button("Run Action Table", type="primary")
    results: list[ActionResult] = []

    if run_all:
        with st.spinner("Running JamAI actions..."):
            if project.action_table_name:
                output_keys = [column.key for column in project.outputs]
                outputs = client.run_action_table(
                    table_name=project.action_table_name,
                    inputs=_build_submit_payload(project, inputs),
                    output_keys=output_keys,
                    project_id=project.project_id or None,
                    api_key_override=resolved_api_key,
                )
                for column in project.outputs:
                    results.append(
                        ActionResult(
                            column_key=column.key,
                            model_name=client._resolve_model_name(column.model_type),
                            output_text=outputs.get(column.key, ""),
                            raw={"source": "action_table"},
                        )
                    )
            else:
                user_text = str(inputs.get("text", ""))
                file_name = inputs.get("file_name")
                file_bytes = inputs.get("file_bytes")
                for column in project.outputs:
                    result = client.run_action(
                        project_id=project.id,
                        output_column=column,
                        user_input_text=user_text,
                        uploaded_file_name=file_name,
                        uploaded_file_bytes=file_bytes,
                    )
                    results.append(result)

    _render_results(project.outputs, results)


def _render_inputs(project: ProjectConfig) -> dict[str, Any]:
    collected: dict[str, Any] = {}

    if project.inputs:
        for field in project.inputs:
            if field.input_type == "text":
                collected[field.key] = st.text_input(
                    field.label,
                    placeholder=field.placeholder or "",
                )
            elif field.input_type in {"image", "audio", "file"}:
                uploaded = st.file_uploader(
                    field.label,
                    type=field.accepted_types or None,
                    key=f"{project.id}_{field.key}",
                )
                if uploaded:
                    if field.input_type == "audio":
                        st.audio(uploaded.getvalue(), format="audio/wav")
                    elif field.input_type == "image":
                        st.image(uploaded, caption=field.label, width="stretch")

                    collected[field.key] = {
                        "name": uploaded.name,
                        "content": uploaded.getvalue(),
                        "mime_type": uploaded.type or "application/octet-stream",
                        "playback_only": field.playback_only,
                    }
        return collected

    # Backward-compatible generic fallback for projects without structured input fields.
    allowed = ",".join(project.accepted_file_types) if project.accepted_file_types else None
    uploaded_file = st.file_uploader(
        "Input file",
        type=project.accepted_file_types if project.accepted_file_types else None,
        help=f"Accepted types: {allowed}" if allowed else None,
        key=f"{project.id}_generic_file",
    )
    collected["text"] = st.text_area(
        "Optional input text",
        placeholder="Add extra context for the model.",
        key=f"{project.id}_generic_text",
    )
    if uploaded_file:
        collected["file_name"] = uploaded_file.name
        collected["file_bytes"] = uploaded_file.getvalue()
    return collected


def _build_submit_payload(project: ProjectConfig, collected_inputs: dict[str, Any]) -> dict[str, Any]:
    payload: dict[str, Any] = {}
    configured_input_keys = {field.key for field in project.inputs}
    for key, value in collected_inputs.items():
        if key not in configured_input_keys:
            continue
        if isinstance(value, dict):
            if value.get("playback_only"):
                continue
            payload[key] = value
        elif value not in (None, ""):
            payload[key] = value
    return payload


def _render_results(columns: Iterable, results: list[ActionResult]) -> None:
    st.divider()
    st.subheader("Outputs")

    if not results:
        st.caption("Run the action table to see output text here.")
        return

    result_by_key = {item.column_key: item for item in results}
    for column in columns:
        result = result_by_key.get(column.key)
        st.markdown(f"**{column.label}**")
        st.caption(f"Model: `{result.model_name if result else 'N/A'}`")
        st.text_area(
            f"{column.label} output",
            value=result.output_text if result else "",
            height=160,
            key=f"output_{column.key}",
        )
