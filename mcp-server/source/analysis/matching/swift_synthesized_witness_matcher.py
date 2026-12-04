from source.members.source_member import SourceMember
from source.members.source_member_kind import SourceMemberKind

"""
solid-name: SwiftSynthesizedWitnessMatcher
solid-category: service
solid-spec: [SPEC-067]
solid-description: Identifies authored Swift standard-library witnesses for contracts that may otherwise be supplied by the compiler.
"""


class SwiftSynthesizedWitnessMatcher:
    def matches(self, contract: str, nominal_name: str, member: SourceMember) -> bool:
        signature = member.signature
        if contract == "Hashable" and member.name == "hashValue":
            return (
                member.kind is SourceMemberKind.PROPERTY
                and signature.kind == "value"
                and self._nominal_type(signature.value_type) == ["Int"]
                and not {"static", "class"}.intersection(signature.modifiers)
            )
        if (
            signature.kind != "callable"
            or signature.generic_parameters
            or signature.constraints
            or "async" in signature.modifiers
        ):
            return False
        if contract in {"Equatable", "Hashable"} and member.name == "==":
            return (
                member.kind is SourceMemberKind.METHOD
                and "static" in signature.modifiers
                and self._nominal_type(signature.return_type) == ["Bool"]
                and len(signature.parameters) == 2
                and all(
                    parameter.type_tokens in (["Self"], [nominal_name])
                    for parameter in signature.parameters
                )
            )
        if len(signature.parameters) != 1 or {"static", "class"}.intersection(
            signature.modifiers
        ):
            return False
        parameter = signature.parameters[0]
        parameter_type = self._nominal_type(parameter.type_tokens)
        if (
            contract in {"Codable", "Decodable"}
            and member.kind is SourceMemberKind.INITIALIZER
        ):
            return parameter.external_label == "from" and parameter_type == ["Decoder"]
        if member.kind is not SourceMemberKind.METHOD or self._nominal_type(
            signature.return_type
        ) not in ([], ["Void"], ["(", ")"]):
            return False
        if contract in {"Codable", "Encodable"}:
            return (
                member.name == "encode"
                and parameter.external_label == "to"
                and parameter_type == ["Encoder"]
            )
        return (
            contract == "Hashable"
            and member.name == "hash"
            and parameter.external_label == "into"
            and parameter_type == ["inout", "Hasher"]
        )

    def _nominal_type(self, tokens: list[str]) -> list[str]:
        if tokens[:1] == ["any"]:
            tokens = tokens[1:]
        if tokens[:3] == ["inout", "Swift", "."]:
            return ["inout", *tokens[3:]]
        if tokens[:2] == ["Swift", "."]:
            return tokens[2:]
        return tokens
