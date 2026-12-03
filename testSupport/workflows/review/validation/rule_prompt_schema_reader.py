"""Reads property descriptions from the response schema shown to the model."""

from __future__ import annotations

import json


class RulePromptSchemaReader:
    def read(self, prompt: str) -> tuple[str, dict[str, str]]:
        instructions, schema_prompt = prompt.split(
            "Return only one JSON object matching this schema.", 1
        )
        schema, _ = json.JSONDecoder().raw_decode(
            schema_prompt[schema_prompt.index("{") :]
        )
        descriptions = {}
        pending = [("", schema)]
        while pending:
            prefix, node = pending.pop()
            if not isinstance(node, dict):
                continue
            properties = node.get("properties", {})
            for name, field in properties.items():
                path = f"{prefix}.{name}" if prefix else name
                description = (
                    field.get("description") if isinstance(field, dict) else None
                )
                descriptions[path] = description if isinstance(description, str) else ""
                pending.append((path, field))
            if "items" in node:
                pending.append((prefix, node["items"]))
            for index, item in enumerate(node.get("prefixItems", [])):
                pending.append((f"{prefix}[{index}]", item))
            for keyword in ("allOf", "anyOf", "oneOf"):
                for index, branch in enumerate(node.get(keyword, [])):
                    pending.append((f"{prefix}[{keyword}:{index}]", branch))
            for keyword in ("then", "else"):
                if keyword in node:
                    pending.append((f"{prefix}[{keyword}]", node[keyword]))
        return instructions, descriptions
