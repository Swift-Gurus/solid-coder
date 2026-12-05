from contextvars import ContextVar
from threading import Event, Lock, Thread

from harness.schema.json_schema_validating import JsonSchemaValidator
from rpc.initialize_handler import InitializeHandler
from rpc.json_rpc_response_builder import JsonRpcResponseBuilder
from rpc.rpc_dispatcher import RpcDispatcher
from serialization.json_serializer import JsonSerializer
from serialization.jsonschema_error_formatter import format_schema_errors
from stdio.concurrent_stdio_requests import ConcurrentStdioRequests
from stdio.framing.transport_format_detector import TransportFormatDetector
from stdio.incoming.raw_stdin_source import RawStdinSource
from stdio.incoming.stdin_source import StdinSource
from stdio.incoming.stdio_incoming_messages import StdioIncomingMessages
from stdio.outgoing.raw_stdout_sink import RawStdoutSink
from stdio.outgoing.stdio_outgoing_message_factory import StdioOutgoingMessageFactory
from stdio.outgoing.stdout_sink import StdoutSink
from stdio.request_cancellation import RequestCancellation
from stdio.stdio_message_transport_runner import StdioMessageTransportRunner
from tool.formatting.tool_argument_rejection_formatter import (
    ToolArgumentRejectionFormatter,
)
from tool.formatting.tool_result_formatter import ToolResultFormatter
from tool.handling.contextual_tools_call_handler import ContextualToolsCallHandler
from tool.handling.request_tool_metadata import RequestToolMetadata
from tool.handling.schema_validating_tools_call_handler import (
    SchemaValidatingToolsCallHandler,
)
from tool.handling.tools_call_handler import ToolsCallHandler
from tool.handling.tools_list_handler import ToolsListHandler
from tool.registration.tool_decorator import ToolDecorator
from tool.registration.tool_registrar import ToolRegistrar
from tool.store.handler_store import HandlerStore
from tool.store.handler_storing import HandlerStoring
from tool.store.tool_metadata_store import ToolMetadataStore
from tool.store.tool_metadata_storing import ToolMetadataStoring
from transport.mcp_transport import MCPServer

"""
solid-name: MCPServerFactory
solid-category: service
solid-description: Configures an MCP endpoint for tool registration and request handling.
"""


class MCPServerFactory:
    def __init__(
        self,
        metadata: ToolMetadataStoring | None = None,
        handlers: HandlerStoring | None = None,
        stdin: StdinSource | None = None,
        stdout: StdoutSink | None = None,
    ) -> None:
        self._metadata = metadata or ToolMetadataStore()
        self._handlers = handlers or HandlerStore()
        self._stdin = stdin or RawStdinSource()
        self._stdout = stdout or RawStdoutSink()

    def build(
        self,
        name: str,
        version: str = "1.0.0",
        instructions: str | None = None,
        enabled_tools: frozenset[str] | None = None,
        request_cancellation: RequestCancellation | None = None,
    ) -> MCPServer:
        format_detector = TransportFormatDetector()
        tool_metadata = RequestToolMetadata(ContextVar("mcp_call_meta", default=None))
        tools_call_handler = ContextualToolsCallHandler(
            ToolsCallHandler(self._handlers, ToolResultFormatter()), tool_metadata
        )
        validated_calls = SchemaValidatingToolsCallHandler(
            delegate=tools_call_handler,
            schemas=self._metadata,
            validator=JsonSchemaValidator(format_schema_errors),
            rejection=ToolArgumentRejectionFormatter(JsonSerializer()),
        )
        dispatcher = RpcDispatcher(
            initialize_handler=InitializeHandler(name, version, instructions),
            tools_list_handler=ToolsListHandler(self._metadata),
            tools_call_handler=validated_calls,
            response_builder=JsonRpcResponseBuilder(),
        )
        transport_runner = StdioMessageTransportRunner(
            incoming=StdioIncomingMessages(self._stdin, format_detector),
            stdout=self._stdout,
            format_detector=format_detector,
            dispatcher=dispatcher,
            outgoing_factory=StdioOutgoingMessageFactory(),
            concurrent_requests=(
                ConcurrentStdioRequests(
                    dispatcher, request_cancellation, "flow_next", Lock(), Event, Thread
                )
                if request_cancellation is not None
                else None
            ),
        )
        return MCPServer(
            name=name,
            version=version,
            tool_registering=ToolDecorator(
                ToolRegistrar(
                    self._metadata, self._handlers, enabled_tools=enabled_tools
                )
            ),
            call_meta_provider=tool_metadata,
            transport_runner=transport_runner,
        )
