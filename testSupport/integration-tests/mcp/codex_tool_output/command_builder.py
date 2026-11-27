"""Adds local provider settings to a production-built client command."""

from collections.abc import Callable
from pathlib import Path
from urllib.parse import urlparse

from serialization.json_serializer import JsonSerializing

from testSupport.harness.session.live_session_request import LiveSessionRequest

"""
solid-name: LoopbackCodexCommandBuilder
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Configures a production client command for isolated loopback transport controls.
"""


class LoopbackCodexCommandBuilder:
    def __init__(
        self,
        build: Callable[[LiveSessionRequest, Path], list[str]],
        serializer: JsonSerializing,
    ) -> None:
        self._build = build
        self._serializer = serializer

    def build(
        self,
        request: LiveSessionRequest,
        result_path: Path,
        provider_url: str,
        wrapped: bool,
        global_limit: int | None,
        hooks_enabled: bool = False,
    ) -> list[str]:
        parsed = urlparse(provider_url)
        if parsed.scheme != "http" or parsed.hostname != "127.0.0.1":
            raise ValueError("Transport probes require a loopback HTTP provider")
        command = self._build(request, result_path)
        settings = {
            "model_provider": '"loopback"',
            "model_providers.loopback.name": '"Loopback fixture"',
            "model_providers.loopback.base_url": self._serializer.serialize(
                provider_url
            ),
            "model_providers.loopback.wire_api": '"responses"',
            "model_providers.loopback.requires_openai_auth": "false",
            "model_providers.loopback.request_max_retries": "0",
            "model_providers.loopback.stream_max_retries": "0",
            "features.plugins": "false",
            "features.hooks": "true" if hooks_enabled else "false",
            "features.code_mode.enabled": "false",
            "web_search": '"disabled"',
            "analytics.enabled": "false",
            "feedback.enabled": "false",
        }
        if wrapped:
            settings["features.code_mode.direct_only_tool_namespaces"] = "[]"
        if global_limit is not None:
            settings["tool_output_token_limit"] = str(global_limit)
        for key, value in settings.items():
            command.extend(["-c", f"{key}={value}"])
        return command
