"""
solid-name: StdioOutgoingMessageFactory
solid-category: service
solid-description: Creates message writers for the transport format.
"""

from stdio.framing.transport_format_detecting import TransportFormatDetecting
from stdio.outgoing.outgoing_message_factory import OutgoingMessageFactorying
from stdio.outgoing.outgoing_message_writing import OutgoingMessageWriting
from stdio.outgoing.stdio_outgoing_messages import StdioOutgoingMessages
from stdio.outgoing.stdout_sink import StdoutSink


class StdioOutgoingMessageFactory(OutgoingMessageFactorying):
    def create(
        self,
        stdout: StdoutSink,
        format_detector: TransportFormatDetecting,
        first_byte: bytes,
    ) -> OutgoingMessageWriting:
        writer = format_detector.detect_writer(first_byte)
        return StdioOutgoingMessages(stdout, writer)
