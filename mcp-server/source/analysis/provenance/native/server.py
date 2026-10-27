"""Private entry point for isolated native semantic requests."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))

from harness.serialization.pydantic_model_decoder import PydanticModelDecoder
from rpc.json_rpc_response_builder import JsonRpcResponseBuilder
from source.analysis.provenance.native.native_sourcekit_dispatcher import (
    NativeSourceKitDispatcher,
)
from source.analysis.provenance.native.native_sourcekit_library import (
    NativeSourceKitLibrary,
)
from source.analysis.provenance.native.native_sourcekit_request import (
    NativeSourceKitRequest,
)
from stdio.framing.transport_format_detector import TransportFormatDetector
from stdio.incoming.raw_stdin_source import RawStdinSource
from stdio.incoming.stdio_incoming_messages import StdioIncomingMessages
from stdio.outgoing.raw_stdout_sink import RawStdoutSink
from stdio.outgoing.stdio_outgoing_message_factory import StdioOutgoingMessageFactory
from stdio.stdio_message_transport_runner import StdioMessageTransportRunner

if __name__ == "__main__":
    library = NativeSourceKitLibrary(Path(sys.argv[1]))
    try:
        formats = TransportFormatDetector()
        StdioMessageTransportRunner(
            incoming=StdioIncomingMessages(RawStdinSource(), formats),
            stdout=RawStdoutSink(),
            format_detector=formats,
            dispatcher=NativeSourceKitDispatcher(
                decoder=PydanticModelDecoder(NativeSourceKitRequest),
                requests=library,
                responses=JsonRpcResponseBuilder(),
            ),
            outgoing_factory=StdioOutgoingMessageFactory(),
        ).run()
    finally:
        library.close()
