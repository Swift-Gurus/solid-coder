"""Describes the optional owner-scoped native launch feedback on flow_next."""

DELEGATION_FAILURES_SCHEMA = {
    "type": "array",
    "description": "Native dispatch failures for offers returned to this run.",
    "items": {
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "delegation_id": {"type": "string", "minLength": 1},
            "reason": {"type": "string", "minLength": 1, "maxLength": 2000},
        },
        "required": ["delegation_id", "reason"],
    },
}
