"""Parses gateway command-line arguments."""

from cli.arguments.gateway_argument_parsing import GatewayArgumentParsing
from cli.arguments.gateway_arguments import GatewayArguments
from pydantic import TypeAdapter
from spec.spec_root_arguments import SpecRootArgumentsExtracting

"""
solid-name: GatewayArgumentParser
solid-category: boundary-adapter
solid-description: Parses a gateway tool name and its command-line argument values.
"""


class GatewayArgumentParser(GatewayArgumentParsing):
    def __init__(
        self, arguments_adapter: TypeAdapter, spec_roots: SpecRootArgumentsExtracting
    ) -> None:
        self._arguments_adapter = arguments_adapter
        self._spec_roots = spec_roots

    def parse(self, arguments: list[str]) -> GatewayArguments:
        tool_name = arguments[1] if len(arguments) >= 2 else None
        values: dict = {}
        arguments = arguments[2:]
        if tool_name in ("load_spec_context", "query_specs"):
            root, arguments = self._spec_roots.extract(arguments)
            if root is not None:
                values["specs_root"] = root
        index = 0
        while index < len(arguments):
            argument = arguments[index]
            if argument.startswith("--"):
                key = argument[2:].replace("-", "_")
                if index + 1 < len(arguments) and not arguments[index + 1].startswith(
                    "--"
                ):
                    value = arguments[index + 1]
                    values[key] = (
                        [item.strip() for item in value.split(",")]
                        if "," in value
                        else value
                    )
                    index += 2
                else:
                    values[key] = True
                    index += 1
                continue
            values.setdefault("args", []).append(argument)
            index += 1
        return self._arguments_adapter.validate_python(
            {"tool_name": tool_name, "values": values}
        )
