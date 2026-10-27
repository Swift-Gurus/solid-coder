"""
solid-name: OutgoingMessageFactorying
solid-category: abstraction
solid-description: Contract for creating OutgoingMessageWriting instances for the transport format.
"""

from typing import Protocol

from stdio.framing.transport_format_detecting import TransportFormatDetecting
from stdio.outgoing.outgoing_message_writing import OutgoingMessageWriting
from stdio.outgoing.stdout_sink import StdoutSink


class OutgoingMessageFactorying(Protocol):
    def create(
        self,
        stdout: StdoutSink,
        format_detector: TransportFormatDetecting,
        first_byte: bytes,
    ) -> OutgoingMessageWriting: ...
