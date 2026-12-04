import tempfile
import unittest
from pathlib import Path

from findings.review_unit_kind import ReviewUnitKind
from source.analysis.operations.swift_contract_project import SwiftContractProject


class TestSwiftContractCoverage(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.project = SwiftContractProject(Path(temporary.name).resolve())

    def test_synthesized_codable_has_no_missing_source_members(self) -> None:
        cases = [
            ("struct Order: Codable { let id: String }", "Order"),
            (
                "enum OrderStatus: String, Codable { case new, cancelled }",
                "OrderStatus",
            ),
            ("struct Order { let id: String }\nextension Order: Codable {}", "Order"),
        ]
        for source, owner in cases:
            with self.subTest(source=source):
                discovery, members = self.project.inspect(source, owner)

                self.assertEqual(discovery.limitations, [])
                self.assertEqual(members.limitations, [])
                self.assertEqual(members.members, [])

    def test_unrelated_files_do_not_consume_swift_contract_discovery_limits(
        self,
    ) -> None:
        dependency = self.project.root / ".venv/lib/site-packages"
        dependency.mkdir(parents=True)
        for index in range(3):
            (dependency / f"Noise{index}.py").write_text(
                f"OrderStatus = Codable = {' ' * 100!r}",
                encoding="utf-8",
            )
            (self.project.root / f"Noise{index}.swift").write_text(
                'let value: String = "OrderStatus Codable"',
                encoding="utf-8",
            )

        discovery, members = self.project.inspect(
            "enum OrderStatus: String, Codable { case new }",
            "OrderStatus",
            max_candidates=3,
            max_bytes_per_candidate=75,
        )

        self.assertEqual(discovery.limitations, [])
        self.assertEqual(members.limitations, [])

    def test_bounded_source_coverage_for_other_synthesized_standard_contracts(
        self,
    ) -> None:
        cases = [
            "struct Order<T: Encodable>: Swift.Encodable { let id: T }",
            "struct Order: Sendable, Codable { let id: String }",
            "final class Order: @unchecked Sendable, Codable { let id: String }",
            "struct Order: Decodable { let id: String }",
            "struct Order: Equatable, Hashable { let id: String }",
            "enum OrderStatus: Swift.Int, Codable { case new }",
        ]
        for source in cases:
            owner = "OrderStatus" if source.startswith("enum") else "Order"
            with self.subTest(source=source):
                discovery, members = self.project.inspect(source, owner)

                self.assertEqual(discovery.limitations, [])
                self.assertEqual(members.limitations, [])
                self.assertEqual(members.members, [])

    def test_explicit_members_and_fatal_calls_remain_in_coverage(self) -> None:
        source = """
        struct Order: Codable, Hashable {
            init(from decoder: any Swift.Decoder) throws { fatalError("decoder missing") }
            func encode(to encoder: Swift.Encoder) {}
            func encode(to encoder: String) {}
            static func == (lhs: Order, rhs: Order) -> Bool { true }
            func hash(into hasher: inout Swift.Hasher) {}
            func helper() { Swift.fatalError("unexpected") }
        }
        """

        discovery, contract = self.project.inspect(source, "Order")

        self.assertEqual(discovery.limitations, [])
        self.assertEqual(contract.limitations, [])
        self.assertEqual(
            [item.name for item in contract.members], ["init", "encode", "==", "hash"]
        )
        self.assertEqual(
            [call.callee for call in contract.calls], ["fatalError", "Swift.fatalError"]
        )

    def test_same_file_extension_uses_nominal_conformance_in_either_direction(
        self,
    ) -> None:
        for conformance_on_extension in (False, True):
            nominal_inheritance = "" if conformance_on_extension else ": Codable"
            extension_inheritance = ": Codable" if conformance_on_extension else ""
            source = f"""
            struct Order{nominal_inheritance} {{
                func encode(to encoder: Encoder) {{}}
            }}
            extension Order{extension_inheritance} {{
                init(from decoder: Decoder) throws {{ fatalError("decoder missing") }}
            }}
            """
            for kind, expected in (
                (ReviewUnitKind.STRUCT, "encode"),
                (ReviewUnitKind.EXTENSION, "init"),
            ):
                with self.subTest(
                    conformance_on_extension=conformance_on_extension, kind=kind
                ):
                    discovery, contract = self.project.inspect(
                        source, "Order", kind=kind
                    )

                    self.assertEqual(discovery.limitations, [])
                    self.assertEqual(contract.limitations, [])
                    self.assertEqual(
                        [item.name for item in contract.members], [expected]
                    )

    def test_local_contract_with_standard_name_retains_project_requirements(
        self,
    ) -> None:
        (self.project.root / "Custom.swift").write_text(
            "protocol Codable { func pack() }",
            encoding="utf-8",
        )

        discovery, contract = self.project.inspect(
            "struct Order: Codable { func pack() {} }", "Order"
        )

        self.assertEqual(discovery.limitations, [])
        self.assertEqual(contract.limitations, [])
        self.assertEqual([item.name for item in contract.members], ["pack"])

    def test_missing_project_requirements_and_ambiguous_names_stay_unresolved(
        self,
    ) -> None:
        (self.project.root / "Custom.swift").write_text(
            "protocol Codable { func pack() }",
            encoding="utf-8",
        )
        _, contract = self.project.inspect(
            "struct Order: Codable { func helper() {} }", "Order"
        )

        self.assertTrue(contract.limitations)
        self.assertEqual(contract.members, [])

        (self.project.root / "Other.swift").write_text(
            "protocol Codable { func load() }",
            encoding="utf-8",
        )
        _, contract = self.project.inspect(
            "struct Order: Codable { func pack() {} }", "Order"
        )

        self.assertTrue(contract.limitations)
        self.assertEqual(contract.members, [])

    def test_typealias_shadow_and_unavailable_swift_contract_stay_unresolved(
        self,
    ) -> None:
        (self.project.root / "Alias.swift").write_text(
            "typealias Codable = Custom", encoding="utf-8"
        )
        for contract_name in ("Codable", "Missing"):
            with self.subTest(contract=contract_name):
                _, contract = self.project.inspect(
                    f"struct Order: {contract_name} {{}}", "Order"
                )

                self.assertTrue(contract.limitations)
                self.assertEqual(contract.members, [])

    def test_relevant_files_still_consume_swift_contract_discovery_limits(self) -> None:
        for index in range(3):
            (self.project.root / f"Extension{index}.swift").write_text(
                f"extension Order {{ func helper{index}() {{}} }}",
                encoding="utf-8",
            )

        discovery, _ = self.project.inspect(
            "struct Order: Codable {}", "Order", max_candidates=3
        )

        self.assertTrue(
            any("candidate limit" in item for item in discovery.limitations)
        )

    def test_class_with_superclass_does_not_assume_synthesized_codable(self) -> None:
        _, contract = self.project.inspect(
            "class Base {}\nclass Order: Base, Codable {}", "Order"
        )

        self.assertTrue(contract.limitations)
