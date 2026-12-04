from pathlib import Path

from findings.review_unit_kind import ReviewUnitKind
from harness.project_context import ProjectDirectory
from source.analysis.operations.discover_source_declaration_input import (
    DiscoverSourceDeclarationInput,
)
from source.analysis.operations.source_contract_members_operation_factory import (
    SourceContractMembersOperationFactory,
)
from source.analysis.operations.source_declaration_discovery_operation_factory import (
    SourceDeclarationDiscoveryOperationFactory,
)
from source.analysis.operations.source_declaration_members_input import (
    SourceDeclarationMembersInput,
)
from source.file_analysis_source import FileAnalysisSource
from source.prepare_search_targets_input import PrepareSearchTargetsInput
from source.prepare_search_targets_operation_factory import (
    PrepareSearchTargetsOperationFactory,
)
from source.search_target_granularity import SearchTargetGranularity
from source.source_search_context import SourceSearchContext

from testSupport.shared.git_fixture.git_working_tree_fixture import (
    GitWorkingTreeFixture,
)


class SwiftContractProject:
    def __init__(self, root: Path) -> None:
        GitWorkingTreeFixture(root).initialize()
        self.root = root
        project = ProjectDirectory(path=root)
        self._target_preparation = PrepareSearchTargetsOperationFactory().make(project)
        self._discovery = SourceDeclarationDiscoveryOperationFactory(project).make()
        self._members = SourceContractMembersOperationFactory().make()

    def inspect(
        self,
        source: str,
        owner: str,
        *,
        kind: ReviewUnitKind | None = None,
        **discovery_options,
    ):
        target_path = self.root / f"{owner}.swift"
        target_path.write_text(source, encoding="utf-8")
        prepared = self._target_preparation.execute(
            PrepareSearchTargetsInput(
                source=FileAnalysisSource(path=target_path),
                granularity=SearchTargetGranularity.UNIT,
            )
        )
        discovery = self._discovery.execute(
            DiscoverSourceDeclarationInput(
                target=next(
                    target
                    for target in prepared.targets
                    if target.name == owner and (kind is None or target.kind is kind)
                ),
                context=SourceSearchContext(sources=[prepared.snapshot]),
                follow_related_declarations=False,
                follow_inherited_declarations=True,
                **discovery_options,
            )
        )
        members = self._members.execute(
            SourceDeclarationMembersInput(
                inventory=discovery.inventory,
                declaration=discovery.declaration,
            )
        )
        return discovery, members
