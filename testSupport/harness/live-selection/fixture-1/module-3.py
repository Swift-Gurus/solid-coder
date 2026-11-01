"""Import trap proving unrequested live categories remain unimported."""

import pytest

pytestmark = [pytest.mark.live, pytest.mark.live_protocol_debug]

raise RuntimeError("Unrequested protocol definitions were imported")
