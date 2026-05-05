from services.jamai_client import JamAIClient


def test_client_model_resolution() -> None:
    client = JamAIClient()
    assert client._resolve_model_name("vl")
    assert client._resolve_model_name("text")


def test_client_configuration_check() -> None:
    client = JamAIClient()
    assert isinstance(client.is_configured(), bool)


def test_event_stream_parsing_aggregates_by_output_column() -> None:
    class FakeResponse:
        def iter_lines(self, decode_unicode: bool = True):
            yield 'data: {"output_column_name":"audit_report","choices":[{"delta":{"content":"hello "}}]}'
            yield 'data: {"output_column_name":"audit_report","choices":[{"delta":{"content":"world"}}]}'
            yield 'data: {"output_column_name":"pdm_metrics","choices":[{"delta":{"content":"42%"}}]}'
            yield "data: [DONE]"

    parsed = JamAIClient._parse_action_event_stream(  # noqa: SLF001
        FakeResponse(),
        ["audit_report", "pdm_metrics", "safety_verdict"],
    )
    assert parsed["audit_report"] == "hello world"
    assert parsed["pdm_metrics"] == "42%"
    assert parsed["safety_verdict"] == ""
