"""Selects live case data and an explicit model before collecting live tests."""

from pathlib import Path

import pytest

from testSupport.harness.live_selection.catalog import LiveCaseCatalog, category_of
from testSupport.harness.live_selection.category import PRODUCTION_STOP_CASE_ID

_STATE = pytest.StashKey[dict]()
_MEASUREMENTS = pytest.StashKey[object]()
_ENTRY = Path("tests/integration-tests/test_live_cases.py")


def pytest_addoption(parser):
    group = parser.getgroup("live case selection")
    group.addoption(
        "--live", action="store_true", help="Run selected live gate cases by default."
    )
    group.addoption(
        "--model",
        help="Required named profile from testSupport/harness/models for live execution.",
    )
    group.addoption(
        "--workflow",
        help="Debug one workflow or comma-separated workflows using the shared aggregate runner.",
    )
    group.addoption(
        "--execution",
        choices=["aggregate"],
        help="Selected flow-engine reviews use aggregate execution.",
    )
    group.addoption(
        "--fixture",
        help="Select a fixture stem or an explicit primary source file/directory.",
    )
    group.addoption(
        "--expectation",
        action="append",
        help="Fixture-owned expectation path; repeat for multiple selected workflows.",
    )
    group.addoption(
        "--mode",
        choices=["legacy", "workflow"],
        help="Select the write-gate implementation.",
    )
    group.addoption("--case", help="Select an existing case ID or test-method name.")
    group.addoption(
        "--protocol", action="store_true", help="Opt into live protocol cases."
    )
    group.addoption(
        "--benchmarks", action="store_true", help="Opt into benchmark cases."
    )


def pytest_configure(config):
    live = config.getoption("live")
    benchmarks = config.getoption("benchmarks")
    active = live or benchmarks
    options = {
        name: config.getoption(name)
        for name in [
            "model",
            "workflow",
            "execution",
            "fixture",
            "expectation",
            "mode",
            "case",
            "protocol",
        ]
    }
    if not active:
        if any(options.values()):
            raise pytest.UsageError("Live selectors require --live or --benchmarks.")
        config.stash[_STATE] = {}
        return
    if not options["model"]:
        raise pytest.UsageError(
            "Live cases require an explicit --model profile; no project/environment fallback is used."
        )
    if live and benchmarks:
        raise pytest.UsageError("Select --live or --benchmarks, not both.")
    if benchmarks and options["protocol"]:
        raise pytest.UsageError("Select protocol debugging or benchmarks.")
    if options["protocol"] and options["workflow"]:
        raise pytest.UsageError("Select a protocol case or a rule workflow.")
    if options["execution"] and not options["workflow"]:
        raise pytest.UsageError(
            "--execution requires --workflow; the production gate retains its configured aggregate mode."
        )
    if options["workflow"] and not options["fixture"]:
        raise pytest.UsageError(
            "--workflow requires --fixture; rule debugging never starts an implicit fixture sweep."
        )
    if options["workflow"] and options["mode"] == "legacy":
        raise pytest.UsageError(
            "Selected workflows use aggregate flow-engine execution; the legacy gate reviews its full configured rule set."
        )
    if options["expectation"] and (
        not options["fixture"] or not (options["workflow"] or options["mode"])
    ):
        raise pytest.UsageError(
            "--expectation requires --fixture and either --workflow or --mode."
        )
    if options["protocol"] and (options["expectation"] or options["mode"]):
        raise pytest.UsageError("Protocol cases retain their own boundary contract.")
    if benchmarks and (
        options["workflow"] or options["expectation"] or options["mode"]
    ):
        raise pytest.UsageError(
            "Benchmark selection is separate from live review debugging."
        )
    from testSupport.harness.principle.harness_factory import HookUtilsTomlLoader
    from testSupport.harness.profiles.model_profile_loader import ModelProfileLoader

    loader = ModelProfileLoader(Path(config.rootpath), HookUtilsTomlLoader())
    try:
        profile = loader.load(options["model"])
    except (RuntimeError, ValueError) as error:
        raise pytest.UsageError(str(error)) from error
    if not profile.llm["model"]:
        raise pytest.UsageError(
            "The selected profile must specify an explicit llm.model."
        )
    category = (
        "live_benchmark"
        if benchmarks
        else "live_protocol_debug"
        if options["protocol"] or (options["case"] or "").startswith("gate:parallel-")
        else "live_rule_debug"
        if options["workflow"]
        or (
            options["case"]
            and not options["case"].startswith("gate:")
            and options["case"] != PRODUCTION_STOP_CASE_ID
        )
        else "live_gate"
    )
    state = {"profile": profile, "loader": loader, "category": category, **options}
    try:
        state["cases"] = _selected_cases(Path(config.rootpath), state)
    except (ValueError, KeyError, OSError, RuntimeError) as error:
        raise pytest.UsageError(str(error)) from error
    config.stash[_STATE] = state
    config.args[:] = [str(Path(config.rootpath) / _ENTRY)]


def pytest_ignore_collect(collection_path, config):
    if collection_path == Path(config.rootpath) / _ENTRY:
        return not bool(config.stash.get(_STATE, {}))
    if collection_path.is_file() and category_of(collection_path):
        return True
    return None


def pytest_sessionstart(session):
    if session.config.stash.get(_STATE, {}):
        return
    for argument in session.config.args:
        path = Path(str(argument).split("::", 1)[0])
        if path.is_file() and category_of(path):
            raise pytest.UsageError(
                "Direct live-suite collection is disabled. Use --live --model PROFILE with case/workflow selectors."
            )


def pytest_generate_tests(metafunc):
    if "live_case" not in metafunc.fixturenames:
        return
    state = metafunc.config.stash.get(_STATE, {})
    if not state:
        metafunc.parametrize("live_case", [])
        return
    metafunc.parametrize(
        "live_case",
        [
            pytest.param(
                case,
                id=case.id,
                marks=[pytest.mark.live, getattr(pytest.mark, case.category)],
            )
            for case in state["cases"]
        ],
    )


def _selected_cases(root, state):
    catalog = LiveCaseCatalog(root, state["loader"])
    workflows = tuple(
        item.strip() for item in (state["workflow"] or "").split(",") if item.strip()
    )
    paths = tuple(Path(path) for path in state["expectation"] or ())
    if paths:
        if workflows:
            if len(paths) == 1:
                paths = paths * len(workflows)
            cases = [
                catalog.review_factory.create(workflows, Path(state["fixture"]), paths)
            ]
        else:
            if len(paths) != 1:
                raise ValueError("A write-gate invocation accepts one expectation file")
            cases = [
                catalog.review_factory.gate(
                    state["mode"], Path(state["fixture"]), paths[0]
                )
            ]
    else:
        if len(workflows) > 1:
            raise ValueError(
                "Combined workflow debugging requires explicit --expectation paths"
            )
        if (
            state["category"] == "live_gate"
            and not state["fixture"]
            and not state["mode"]
            and state["case"] in {None, PRODUCTION_STOP_CASE_ID}
        ):
            cases = catalog.default_cases(state["profile"].llm["backend"])
        else:
            cases = catalog.cases(
                state["category"], state["profile"].llm["backend"], state["workflow"]
            )
        if state["fixture"]:
            selected = (root / state["fixture"]).resolve()
            cases = [
                case
                for case in cases
                if case.fixture is not None
                and (
                    case.fixture.stem == state["fixture"]
                    or case.fixture.resolve() == selected
                    or case.fixture.parent.resolve() == selected
                )
            ]
    if state["mode"]:
        cases = [
            case
            for case in cases
            if case.configuration.get("HEALTH_CHECK_MODE", "workflow") == state["mode"]
        ]
    if state["case"]:
        cases = [
            case
            for case in cases
            if state["case"]
            in {case.id, case.method, case.method.removeprefix("test_")}
        ]
    if not cases:
        raise pytest.UsageError(
            "No configured live case matches this profile and selection; no fallback suite will run."
        )
    return cases


@pytest.fixture
def live_model_profile(pytestconfig):
    return pytestconfig.stash[_STATE]["profile"]


@pytest.fixture
def live_execution(pytestconfig):
    return pytestconfig.stash[_STATE]["execution"]


@pytest.fixture
def live_measurements(request, live_case, live_model_profile):
    from testSupport.harness.live_selection.metrics import LiveCaseMeasurements

    root = Path(request.config.rootpath) / ".solid-coder/.artifacts/test/live-cases"
    measurements = LiveCaseMeasurements(live_case.id, live_model_profile, root)
    request.node.stash[_MEASUREMENTS] = measurements
    with measurements:
        yield measurements


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    measurements = item.stash.get(_MEASUREMENTS, None)
    if measurements is None:
        return
    if report.failed:
        measurements.status = "failed"
    elif report.skipped and measurements.status != "failed":
        measurements.status = "skipped"
    elif report.when == "call" and measurements.status == "running":
        measurements.status = "passed"
    if report.when == "teardown" and measurements.data:
        measurements.save()
        report.user_properties.append(("live_metrics", str(measurements.path)))
        reporter = item.config.pluginmanager.get_plugin("terminalreporter")
        if reporter is not None:
            reporter.write_line(measurements.summary())
