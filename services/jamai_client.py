"""Shared JamAI API client used by all project pages."""

from __future__ import annotations

import base64
import json
import os
from typing import Any

import requests

from config.settings import settings
from models.schemas import ActionColumn, ActionResult


class JamAIClient:
    def __init__(self) -> None:
        self.api_key = settings.jamai_api_key
        self.base_url = settings.jamai_base_url.rstrip("/")
        self.timeout = settings.request_timeout_seconds

    def _resolve_model_name(self, model_type: str) -> str:
        if model_type == "vl":
            return settings.model_vl
        return settings.model_text

    def is_configured(self) -> bool:
        return bool(self.api_key)

    @staticmethod
    def resolve_api_key(api_key_env: str | None = None) -> str:
        if api_key_env:
            specific_key = os.getenv(api_key_env, "")
            if specific_key:
                return specific_key
        return settings.jamai_api_key

    @staticmethod
    def _stringify_payload_value(value: Any) -> Any:
        if isinstance(value, bytes):
            return base64.b64encode(value).decode("ascii")
        if isinstance(value, dict):
            return {key: JamAIClient._stringify_payload_value(item) for key, item in value.items()}
        if isinstance(value, list):
            return [JamAIClient._stringify_payload_value(item) for item in value]
        return value

    def build_action_table_payload(
        self,
        table_name: str,
        inputs: dict[str, Any],
    ) -> dict[str, Any]:
        cleaned_inputs = {
            key: self._stringify_payload_value(value)
            for key, value in inputs.items()
            if value not in (None, "", b"")
        }
        return {"table_name": table_name, "inputs": cleaned_inputs}

    def _upload_file_and_get_uri(
        self,
        file_info: dict[str, Any],
        project_id: str,
        api_key: str,
    ) -> str:
        name = str(file_info.get("name") or "upload.bin")
        content = file_info.get("content")
        mime_type = str(file_info.get("mime_type") or "application/octet-stream")
        if isinstance(content, str):
            # Already encoded or URI-like; return as-is.
            return content
        if not isinstance(content, (bytes, bytearray)):
            raise ValueError(f"Invalid upload content for {name}.")

        headers = {
            "Authorization": f"Bearer {api_key}",
            "X-PROJECT-ID": project_id,
        }
        files = {"file": (name, bytes(content), mime_type)}
        response = requests.post(
            f"{self.base_url}/api/owl/files/upload",
            headers=headers,
            files=files,
            timeout=self.timeout,
        )
        response.raise_for_status()
        data = response.json()
        uri = data.get("uri")
        if not isinstance(uri, str) or not uri:
            raise ValueError("Upload response missing file URI.")
        return uri

    def _prepare_action_inputs(
        self,
        inputs: dict[str, Any],
        project_id: str,
        api_key: str,
    ) -> dict[str, Any]:
        prepared: dict[str, Any] = {}
        for key, value in inputs.items():
            if isinstance(value, dict) and {"name", "content"}.issubset(value.keys()):
                prepared[key] = self._upload_file_and_get_uri(value, project_id, api_key)
            else:
                prepared[key] = value
        return prepared

    def run_action_table(
        self,
        table_name: str,
        inputs: dict[str, Any],
        output_keys: list[str],
        project_id: str | None = None,
        api_key_override: str | None = None,
    ) -> dict[str, str]:
        resolved_api_key = api_key_override or self.api_key
        if not resolved_api_key:
            return {key: "Missing JAMAI_API_KEY in environment settings." for key in output_keys}
        resolved_project_id = project_id or settings.jamai_project_id
        if not resolved_project_id:
            return {
                key: "Missing JAMAI_PROJECT_ID in environment settings."
                for key in output_keys
            }

        try:
            prepared_inputs = self._prepare_action_inputs(
                inputs,
                resolved_project_id,
                resolved_api_key,
            )
        except (requests.RequestException, ValueError) as exc:
            return {key: f"Request failed: {exc}" for key in output_keys}

        cleaned_payload = self.build_action_table_payload(
            table_name=table_name,
            inputs=prepared_inputs,
        )
        cleaned_inputs = cleaned_payload["inputs"]
        headers = {
            "Authorization": f"Bearer {resolved_api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
            "X-PROJECT-ID": resolved_project_id,
        }

        candidates = [
            (
                f"{self.base_url}/api/owl/gen_tables/action/rows/add",
                None,
                {"table_id": table_name, "data": [cleaned_inputs]},
            ),
            (
                f"{self.base_url}/api/owl/gen_tables/action/rows/add",
                None,
                {"table_id": table_name, "rows": [cleaned_inputs]},
            ),
            (
                f"{self.base_url}/v1/action-tables/run",
                None,
                cleaned_payload,
            ),
        ]

        last_error = "No valid JamAI response."
        for endpoint, params, payload in candidates:
            try:
                response = requests.post(
                    endpoint,
                    headers=headers,
                    params=params,
                    json=payload,
                    timeout=self.timeout,
                    stream=True,
                )
                if response.status_code == 404:
                    last_error = f"404 at {endpoint}"
                    continue
                response.raise_for_status()
                if "text/event-stream" in (response.headers.get("Content-Type") or "").lower():
                    return self._parse_action_event_stream(response, output_keys)
                data = response.json()
                return self.extract_action_table_outputs(data, output_keys)
            except requests.RequestException as exc:
                last_error = str(exc)
                continue
            except ValueError as exc:
                last_error = str(exc)
                continue

        return {key: f"Request failed: {last_error}" for key in output_keys}

    @staticmethod
    def _parse_action_event_stream(
        response: requests.Response,
        output_keys: list[str],
    ) -> dict[str, str]:
        aggregated: dict[str, list[str]] = {key: [] for key in output_keys}
        for raw_line in response.iter_lines(decode_unicode=True):
            if not raw_line:
                continue
            line = raw_line.strip()
            if not line.startswith("data:"):
                continue
            data_part = line.removeprefix("data:").strip()
            if data_part in {"[DONE]", ""}:
                continue
            try:
                event = json.loads(data_part)
            except json.JSONDecodeError:
                continue
            if not isinstance(event, dict):
                continue
            output_col = event.get("output_column_name")
            if output_col not in aggregated:
                continue
            choices = event.get("choices") or []
            if not choices or not isinstance(choices[0], dict):
                continue
            delta = choices[0].get("delta", {})
            if not isinstance(delta, dict):
                continue
            content = delta.get("content")
            if content:
                aggregated[output_col].append(content)

        return {key: "".join(parts).strip() for key, parts in aggregated.items()}

    @staticmethod
    def extract_action_table_outputs(data: dict[str, Any], output_keys: list[str]) -> dict[str, str]:
        row = data.get("outputs") or data.get("output") or data.get("data") or data
        if isinstance(row, list):
            row = row[0] if row else {}
        if not isinstance(row, dict):
            row = {}

        mapped: dict[str, str] = {}
        for key in output_keys:
            value = row.get(key, "")
            mapped[key] = value if isinstance(value, str) else str(value)
        return mapped

    def run_action(
        self,
        project_id: str,
        output_column: ActionColumn,
        user_input_text: str,
        uploaded_file_name: str | None = None,
        uploaded_file_bytes: bytes | None = None,
    ) -> ActionResult:
        """Execute one output-column action against JamAI API.

        Endpoint/payload can differ by JamAI deployment. This wrapper keeps request shape
        centralized so pages remain clean. Adjust `endpoint` and `payload` if your workspace
        requires a different route.
        """
        model_name = self._resolve_model_name(output_column.model_type)
        endpoint = f"{self.base_url}/v1/chat/completions"

        if not self.api_key:
            return ActionResult(
                column_key=output_column.key,
                model_name=model_name,
                output_text="Missing JAMAI_API_KEY in environment settings.",
                raw={"error": "missing_api_key"},
            )

        prompt_parts = [output_column.prompt]
        if user_input_text.strip():
            prompt_parts.append(f"UserInput: {user_input_text.strip()}")
        if uploaded_file_name:
            prompt_parts.append(f"UploadedFileName: {uploaded_file_name}")
            prompt_parts.append(
                "The attached file content should be considered in the analysis."
            )

        payload: dict[str, Any] = {
            "model": model_name,
            "messages": [{"role": "user", "content": "\n".join(prompt_parts)}],
            "temperature": 0.2,
        }

        files = None
        if uploaded_file_name and uploaded_file_bytes is not None:
            files = {
                "file": (
                    uploaded_file_name,
                    uploaded_file_bytes,
                    "application/octet-stream",
                )
            }

        headers = {"Authorization": f"Bearer {self.api_key}"}
        if files is None:
            headers["Content-Type"] = "application/json"

        try:
            if files is None:
                response = requests.post(
                    endpoint,
                    headers=headers,
                    json=payload,
                    timeout=self.timeout,
                )
            else:
                response = requests.post(
                    endpoint,
                    headers=headers,
                    data={"payload": str(payload)},
                    files=files,
                    timeout=self.timeout,
                )
            response.raise_for_status()
            data = response.json()
        except requests.RequestException as exc:
            return ActionResult(
                column_key=output_column.key,
                model_name=model_name,
                output_text=f"Request failed: {exc}",
                raw={"error": str(exc)},
            )

        output_text = self._extract_text(data)
        return ActionResult(
            column_key=output_column.key,
            model_name=model_name,
            output_text=output_text,
            raw=data,
        )

    @staticmethod
    def _extract_text(data: dict[str, Any]) -> str:
        choices = data.get("choices", [])
        if not choices:
            return "No response choices returned."
        message = choices[0].get("message", {})
        content = message.get("content", "")
        if isinstance(content, str):
            return content
        if isinstance(content, list):
            text_segments = [part.get("text", "") for part in content if isinstance(part, dict)]
            return "\n".join(segment for segment in text_segments if segment).strip() or str(content)
        return str(content)
