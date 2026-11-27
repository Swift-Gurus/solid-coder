from harness.collection.collection_ratio_input import CollectionRatioInput
from harness.expression.builtin_attribute_reader import BuiltinAttributeReader
from harness.expression.nested_component_accessor import NestedComponentAccessor
from harness.flow.flow_validation_error_factory import FlowValidationErrorFactory
from harness.interpolation.interpolation_error_factory import InterpolationErrorFactory
from harness.operation.operation_registration import OperationRegistration
from harness.operations.operation_result import OperationResult
from harness.operations.result_operation_adapter import ResultOperationAdapter
from harness.path.nested_path_resolver import NestedPathResolver
from harness.project_context import ProjectDirectoryReading
from harness.serialization.pydantic_type_adapter_decoder import (
    PydanticTypeAdapterDecoder,
)
from harness.step.step_presentation_value import StepPresentationValue
from harness.template.template_value_renderer_registration import (
    TemplateValueRendererRegistration,
)
from pydantic import TypeAdapter
from source.analysis.declarations.bind_declaration_classifications_input import (
    BindDeclarationClassificationsInput,
)
from source.analysis.declarations.bind_declaration_classifications_operation import (
    BindDeclarationClassificationsOperation,
)
from source.analysis.declarations.bound_declaration_classifications import (
    BoundDeclarationClassifications,
)
from source.analysis.declarations.select_source_declarations_input import (
    SelectSourceDeclarationsInput,
)
from source.analysis.declarations.select_source_declarations_operation import (
    SelectSourceDeclarationsOperation,
)
from source.analysis.declarations.source_declaration_inventory_renderer import (
    SourceDeclarationInventoryRenderer,
)
from source.analysis.declarations.source_declaration_selection_result import (
    SourceDeclarationSelectionResult,
)
from source.analysis.matching.source_contract_members import SourceContractMembers
from source.analysis.matching.source_declaration_members import SourceDeclarationMembers
from source.analysis.matching.source_owned_members_resolver import (
    SourceOwnedMembersResolver,
)
from source.analysis.matching.source_requirement_matcher_factory import (
    SourceRequirementMatcherFactory,
)
from source.analysis.matching.source_requirement_matches import SourceRequirementMatches
from source.analysis.matching.swift_member_signature_matcher_factory import (
    SwiftMemberSignatureMatcherFactory,
)
from source.analysis.operations.bind_member_classifications_input import (
    BindMemberClassificationsInput,
)
from source.analysis.operations.bind_member_classifications_operation import (
    BindMemberClassificationsOperation,
)
from source.analysis.operations.inspection_step_context_renderer import (
    InspectionStepContextRenderer,
)
from source.analysis.operations.labeled_source_member import LabeledSourceMember
from source.analysis.operations.match_source_requirements_input import (
    MatchSourceRequirementsInput,
)
from source.analysis.operations.resolve_source_relationships_input import (
    ResolveSourceRelationshipsInput,
)
from source.analysis.operations.review_step_context_renderer import (
    ReviewStepContextRenderer,
)
from source.analysis.operations.review_step_presentation_renderer import (
    ReviewStepPresentationRenderer,
)
from source.analysis.operations.review_step_target_renderer import (
    ReviewStepTargetRenderer,
)
from source.analysis.operations.source_contract_members_operation import (
    SourceContractMembersOperation,
)
from source.analysis.operations.source_declaration_context import (
    SourceDeclarationContext,
)
from source.analysis.operations.source_declaration_context_input import (
    SourceDeclarationContextInput,
)
from source.analysis.operations.source_declaration_context_operation import (
    SourceDeclarationContextOperation,
)
from source.analysis.operations.source_declaration_context_renderer import (
    SourceDeclarationContextRenderer,
)
from source.analysis.operations.source_declaration_members_input import (
    SourceDeclarationMembersInput,
)
from source.analysis.operations.source_declaration_members_operation import (
    SourceDeclarationMembersOperation,
)
from source.analysis.operations.source_definition_header_renderer import (
    SourceDefinitionHeaderRenderer,
)
from source.analysis.operations.source_member_facts_renderer import (
    SourceMemberFactsRenderer,
)
from source.analysis.operations.source_relationship_operation import (
    SourceRelationshipOperation,
)
from source.analysis.operations.source_relationship_operation_result import (
    SourceRelationshipOperationResult,
)
from source.analysis.operations.source_requirement_matching_operation import (
    SourceRequirementMatchingOperation,
)
from source.analysis.operations.text_source_analysis_adapter import (
    TextSourceAnalysisAdapter,
)
from source.analysis.operations.validate_requirement_coverage_input import (
    ValidateRequirementCoverageInput,
)
from source.analysis.operations.validate_requirement_coverage_operation import (
    ValidateRequirementCoverageOperation,
)
from source.analysis.provenance.source_type_inspection_provenance import (
    SourceTypeInspectionProvenance,
)
from source.analysis.provenance.type_inspection_context_renderer import (
    TypeInspectionContextRenderer,
)
from source.analysis.relationships.source_implementation_owners_resolver import (
    SourceImplementationOwnersResolver,
)
from source.analysis.relationships.source_reference_candidate_resolver import (
    SourceReferenceCandidateResolver,
)
from source.analysis.relationships.source_related_declarations_selector import (
    SourceRelatedDeclarationsSelector,
)
from source.analysis.relationships.source_relationship_resolver import (
    SourceRelationshipResolver,
)
from source.analyze_source_input import AnalyzeSourceInput
from source.source_analysis import SourceAnalysis
from source.source_analysis_operation_factory import SourceAnalysisOperationFactory
from source.text_analysis_source import TextAnalysisSource
from validation.collection_identity_coverage_validator import (
    CollectionIdentityCoverageValidator,
)

"""
solid-name: SourceAnalysisOperationRegistrationsFactory
solid-category: service
solid-spec: [SPEC-057]
solid-description: Provides typed workflow operations for source inspection, bounded declaration relationships, member contributions, and requirement implementation candidates.
"""


class SourceAnalysisOperationRegistrationsFactory:
    def make(
        self, project_directory: ProjectDirectoryReading | None = None
    ) -> list[OperationRegistration]:
        members = SourceDeclarationMembersOperation(
            members=SourceOwnedMembersResolver(),
            signatures=SwiftMemberSignatureMatcherFactory().make(),
        )
        analysis = SourceAnalysisOperationFactory().make(project_directory)
        coverage = CollectionIdentityCoverageValidator(FlowValidationErrorFactory())
        headers = SourceDefinitionHeaderRenderer()
        member_facts = SourceMemberFactsRenderer()
        return [
            OperationRegistration(
                name="source.contract_members",
                input_model=SourceDeclarationMembersInput,
                output_model=SourceContractMembers,
                handler=SourceContractMembersOperation(
                    SourceRequirementMatcherFactory().make()
                ),
            ),
            OperationRegistration(
                name="source.bind_member_classifications",
                input_model=BindMemberClassificationsInput,
                output_model=BindMemberClassificationsInput,
                handler=BindMemberClassificationsOperation(
                    coverage,
                ),
            ),
            OperationRegistration(
                name="source.analyze",
                input_model=AnalyzeSourceInput,
                output_model=OperationResult[SourceAnalysis],
                handler=ResultOperationAdapter(
                    operation=analysis,
                    result_type=OperationResult[SourceAnalysis],
                ),
            ),
            OperationRegistration(
                name="source.analyze_text",
                template_renderers=[
                    TemplateValueRendererRegistration(
                        value_type=StepPresentationValue,
                        renderer=ReviewStepPresentationRenderer(
                            targets=ReviewStepTargetRenderer(
                                NestedPathResolver(
                                    NestedComponentAccessor(BuiltinAttributeReader()),
                                    InterpolationErrorFactory(),
                                )
                            ),
                            contexts=InspectionStepContextRenderer(
                                PydanticTypeAdapterDecoder(
                                    TypeAdapter(SourceTypeInspectionProvenance)
                                ),
                                TypeInspectionContextRenderer(),
                                ReviewStepContextRenderer(
                                    PydanticTypeAdapterDecoder(
                                        TypeAdapter(LabeledSourceMember)
                                    ),
                                    PydanticTypeAdapterDecoder(
                                        TypeAdapter(SourceDeclarationContext)
                                    ),
                                    member_facts,
                                ),
                            ),
                        ),
                    )
                ],
                input_model=TextAnalysisSource,
                output_model=OperationResult[SourceAnalysis],
                handler=ResultOperationAdapter(
                    operation=TextSourceAnalysisAdapter(analysis),
                    result_type=OperationResult[SourceAnalysis],
                ),
            ),
            OperationRegistration(
                name="source.select_declarations",
                input_model=SelectSourceDeclarationsInput,
                output_model=SourceDeclarationSelectionResult,
                handler=SelectSourceDeclarationsOperation(
                    SourceDeclarationInventoryRenderer()
                ),
            ),
            OperationRegistration(
                name="source.bind_declaration_classifications",
                input_model=BindDeclarationClassificationsInput,
                output_model=BoundDeclarationClassifications,
                handler=BindDeclarationClassificationsOperation(
                    coverage=coverage,
                    relationships=SourceRelationshipResolver(
                        SourceReferenceCandidateResolver()
                    ),
                    owners=SourceImplementationOwnersResolver(
                        SourceRelatedDeclarationsSelector()
                    ),
                ),
            ),
            OperationRegistration(
                name="source.resolve_relationships",
                input_model=ResolveSourceRelationshipsInput,
                output_model=SourceRelationshipOperationResult,
                handler=SourceRelationshipOperation(
                    resolver=SourceRelationshipResolver(
                        references=SourceReferenceCandidateResolver()
                    ),
                ),
            ),
            OperationRegistration(
                name="source.match_requirements",
                input_model=MatchSourceRequirementsInput,
                output_model=SourceRequirementMatches,
                handler=SourceRequirementMatchingOperation(
                    matcher=SourceRequirementMatcherFactory().make()
                ),
            ),
            OperationRegistration(
                name="source.validate_requirement_coverage",
                input_model=ValidateRequirementCoverageInput,
                output_model=CollectionRatioInput,
                handler=ValidateRequirementCoverageOperation(
                    coverage_validator=coverage,
                ),
            ),
            OperationRegistration(
                name="source.declaration_members",
                input_model=SourceDeclarationMembersInput,
                output_model=SourceDeclarationMembers,
                handler=members,
            ),
            OperationRegistration(
                name="source.declaration_context",
                input_model=SourceDeclarationContextInput,
                output_model=SourceDeclarationContext,
                handler=SourceDeclarationContextOperation(
                    members=members,
                    renderer=SourceDeclarationContextRenderer(headers, member_facts),
                    headers=headers,
                ),
            ),
        ]
