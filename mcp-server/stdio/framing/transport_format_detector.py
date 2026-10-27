"""
solid-name: TransportFormatDetector
solid-category: service
solid-description: Selects the reader/writer pair matching a transport's wire format, based on the
first byte received — '{' means newline-delimited JSON, otherwise Content-Length framing.
"""

from stdio.framing.content_length_reader import ContentLengthReader
from stdio.framing.content_length_writer import ContentLengthWriter
from stdio.framing.jsonlines_reader import JsonlinesReader
from stdio.framing.jsonlines_writer import JsonlinesWriter
from stdio.framing.transport_format_detecting import TransportFormatDetecting
from stdio.incoming.message_reading import MessageReading
from stdio.outgoing.message_writing import MessageWriting

_JSONLINES_MARKER = b"{"


class TransportFormatDetector(TransportFormatDetecting):
    def detect_reader(self, first_byte: bytes) -> MessageReading:
        return (
            JsonlinesReader()
            if first_byte == _JSONLINES_MARKER
            else ContentLengthReader()
        )

    def detect_writer(self, first_byte: bytes) -> MessageWriting:
        return (
            JsonlinesWriter()
            if first_byte == _JSONLINES_MARKER
            else ContentLengthWriter()
        )
