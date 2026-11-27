"""
solid-description: Coordinates code analysis with violation detection.
solid-category: service
solid-tags: [hook, llm]
"""

import sys
from pathlib import Path

_HEALTH_DIR = Path(__file__).resolve().parent
_MCP_DIR = _HEALTH_DIR.parent
for _d in (
    _MCP_DIR,
    _HEALTH_DIR,
    _HEALTH_DIR / "config",
    _HEALTH_DIR / "llm",
    _HEALTH_DIR / "codex",
):
    if str(_d) not in sys.path:
        sys.path.insert(0, str(_d))

from hooks.support.hook_utils import (
    PLUGIN_ROOT as _PR,  # resolve PLUGIN_ROOT early for path setup
)

_MCP_SERVER_DIR = str(_PR / "mcp-server")
if _MCP_SERVER_DIR not in sys.path:
    sys.path.insert(0, _MCP_SERVER_DIR)

import hc_config
from hc_violation_parser import ViolationParser, ViolationParsing
from health.dry_search_service_factory import DrySearchServiceFactory
from health.gateway.gateway_command_runner import GatewayCommandRunner
from health.gateway.gateway_fix_invoker import GatewayFixInvoker
from hooks.support.hook_utils import GATEWAY, PLUGIN_ROOT, solid_coder_project_dir
from llama.agent_loop import AgentLoopExecuting, AgentLoopExecutor
from llama.builtin_range import BuiltinRange, RangeIterating  # noqa: F401
from llama.codebase_searcher import CodebaseSearcher
from llama.directory_creator import DirectoryCreating, PathDirectoryCreator  # noqa: F401
from llama.findings_submitter import (  # noqa: F401
    BatchFindingsHandling,
    FindingsSubmitting,
    GatewayFindingsSubmitter,
)
from llama.http_client import LlamaHttpChatting, LlamaHttpClient  # noqa: F401
from llama.json_deserializer import JsonDeserializer, JsonDeserializing  # noqa: F401
from llama.json_serializer import JsonSerializer, JsonSerializing  # noqa: F401
from llama.log_entry_writer import JsonlEntryWriter, LogEntryWriting  # noqa: F401
from llama.logger import LocalLLMLogger
from llama.session_observer import LLMSessionObserver, LLMSessionObserving
from llama.thinking_extractor import ThinkingExtracting, ThinkingExtractor  # noqa: F401
from llama.timer import MonotonicTimer, TimeMeasuring  # noqa: F401
from llama.tool_call_orchestrating import ToolCallOrchestrating  # noqa: F401
from llama.tool_call_orchestrator import ToolCallOrchestrator
from llama.tool_call_parser import ToolCallArgsParsing, ToolCallParser  # noqa: F401
from llama.tool_dispatcher import TOOLS, GatewayToolDispatcher, ToolDispatching  # noqa: F401
from llama.urllib_opener import HttpOpening, UrllibOpener  # noqa: F401
from llama.urllib_request_builder import HttpRequestBuilding, UrllibRequestBuilder  # noqa: F401
from llama.urllib_sender import HttpSending, UrllibSender  # noqa: F401

# Backward-compatible aliases for test imports
_te = ThinkingExtractor()
_strip_thinking = _te.strip
_extract_thinking_and_content = _te.extract

_MAX_TOOL_ROUNDS = 10


"""
solid-name: LlamaServerRunner
solid-category: service
solid-description: Runs the local health-check agent lifecycle and reports its observed result.
"""


class LlamaServerRunner:
    """Coordinates review lifecycle: start → loop → parse violations → done."""

    def __init__(
        self,
        loop: AgentLoopExecuting,
        observer: LLMSessionObserving | None = None,
        parser: ViolationParsing | None = None,
    ) -> None:
        self._loop = loop
        self._observer = observer
        self._parser = parser

    def run(self, prompt: str, timeout: int) -> str | None:
        if self._observer:
            self._observer.on_start(len(prompt))
        messages: list = [{"role": "user", "content": prompt}]
        content, usage, rounds, thinking = self._loop.execute(
            messages, timeout, self._observer
        )
        if self._observer:
            violations = (
                (self._parser.parse(content) or []) if self._parser and content else []
            )
            self._observer.on_done(rounds, usage, violations, thinking=thinking)
        return content


def make_llama_server_runner(
    host: str,
    model: str,
    gateway: Path = GATEWAY,
    session_id: str = "",
    file_path: str = "",
) -> LlamaServerRunner:
    """Wire production defaults and return a ready-to-use LlamaServerRunner.

    Factory function — constructing and wiring concrete dependencies is this
    function's sole responsibility (OCP Factory exception).
    """
    invoker = GatewayCommandRunner(
        gateway, timeout=hc_config.SolidCoderConfigLoader().load().llm.timeout
    )
    observer: LLMSessionObserving | None = None
    if session_id:
        log_dir = solid_coder_project_dir() / "llm-sessions" / session_id
        logger = LocalLLMLogger(log_dir=log_dir, file_path=file_path, model=model)
        observer = LLMSessionObserver(logger=logger)

    from harness.project_context import ProjectDirectory
    from lib.gateway_tools import GatewayHandlerFactory
    from search.codebase_searcher_factory import CodebaseSearcherFactory

    gw_handler = GatewayHandlerFactory(require_hook_context=True).make(
        PLUGIN_ROOT / "references"
    )
    search_factory = CodebaseSearcherFactory()
    file_search = search_factory.make_file_search(ProjectDirectory(path=Path.cwd()))
    dry_search_services = DrySearchServiceFactory()
    dry_search = dry_search_services.make_search(search_factory.make())
    guarded_submission = dry_search_services.make_submission(gw_handler)
    findings_submitter = GatewayFindingsSubmitter(handler=guarded_submission)
    arg_parser = ToolCallParser()
    searcher = CodebaseSearcher(
        search_fn=lambda query, output_dir: dry_search.search(
            query=query,
            output_dir=output_dir,
            min_matches=1,
        ),
        grep_fn=file_search.grep_by_name,
        glob_fn=file_search.glob_by_name,
        read_fn=lambda p: Path(p).read_text(encoding="utf-8"),
    )
    dispatcher = GatewayToolDispatcher(
        codebase_search=searcher,
        fix_invoker=GatewayFixInvoker(invoker=invoker),
        parser=arg_parser,
        findings_submitter=findings_submitter,
    )
    orchestrator = ToolCallOrchestrator(dispatcher=dispatcher, arg_parser=arg_parser)
    thinker = ThinkingExtractor()
    loop = AgentLoopExecutor(
        client=LlamaHttpClient(
            host=host,
            model=model,
            inference_params=hc_config.SolidCoderConfigLoader()
            .load()
            .inference.model_dump(),
        ),
        orchestrator=orchestrator,
        thinker=thinker,
        max_rounds=_MAX_TOOL_ROUNDS,
    )
    return LlamaServerRunner(loop=loop, observer=observer, parser=ViolationParser())
