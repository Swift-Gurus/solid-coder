"""Verifies collection metric derivation and audit outcomes."""

import tempfile
import textwrap
import unittest
from collections.abc import Callable
from pathlib import Path

"""
solid-name: FlowMetricAssertions
solid-category: unit-test
solid-spec: [SPEC-077]
solid-description: Verifies collection-backed metric values, reducers and persisted derivation evidence.
"""


class FlowMetricAssertions:
    def __init__(
        self,
        assertions: unittest.TestCase,
        execute: Callable[[Path, list[str]], list[dict]],
    ) -> None:
        self._assertions = assertions
        self._execute = execute

    def verify_metric(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            workflow_path = Path(temporary_directory) / "workflow.yaml"
            workflow_path.write_text(
                textwrap.dedent(
                    """
                        id: e2e-collection-metric
                        name: E2E Collection Metric
                        max_turns: 5
                        rule: {}
                        steps:
                          - id: analyze_task_sites
                            prompt: |
                              Submit exactly these four task sites in this order:
                              DETACHED non-exception, STRUCTURED non-exception,
                              DETACHED exception, DETACHED non-exception.
                            outputs:
                              - name: task_sites
                                type: data
                                schema:
                                  type: array
                                  minItems: 4
                                  maxItems: 4
                                  items:
                                    type: object
                                    additionalProperties: false
                                    required: [classification, is_exception]
                                    properties:
                                      classification:
                                        type: string
                                        enum: [DETACHED, STRUCTURED]
                                      is_exception: {type: boolean}
                          - id: detached_task_count
                            type: metric
                            metric_id: DT-1
                            depends_on: [analyze_task_sites]
                            value: {type: integer, minimum: 0}
                            scoring:
                              source: "{{steps.analyze_task_sites.outputs.task_sites}}"
                              when:
                                all:
                                  - ref: "{{item.classification}}"
                                    equals: DETACHED
                                  - ref: "{{item.is_exception}}"
                                    equals: false
                              severe: {operator: greater_than_or_equal, value: 1}
                          - id: classify_exception
                            type: exception
                            depends_on: [detached_task_count]
                            prompt: |
                              Submit is_exception false. Explain that the locked test
                              data is intentionally scored without a whole-rule exception.
                        """
                ),
                encoding="utf-8",
            )

            events = self._execute(
                workflow_path,
                prohibited_prompt_fragments=["DETACHED non-exception"],
            )

        metric_completion = next(
            event
            for event in events
            if event.get("event") == "step_completed"
            and event.get("step_id") == "detached_task_count"
        )
        self._assertions.assertEqual(metric_completion["session_id"], "engine")
        self._assertions.assertEqual(metric_completion["outputs"]["value"], 2)
        self._assertions.assertEqual(
            metric_completion["metric_derivation"]["matched_indexes"],
            [0, 3],
        )
        self._assertions.assertEqual(
            metric_completion["metric_derivation"]["excluded_indexes"],
            [1, 2],
        )
        scored = next(
            event for event in events if event.get("event") == "metric_scored"
        )
        self._assertions.assertEqual(scored["value"], 2)
        self._assertions.assertEqual(scored["severity"], "SEVERE")
        self._assertions.assertEqual(scored["raw_severity"], "SEVERE")
        self._assertions.assertEqual(
            scored["matching_band"],
            {"operator": "greater_than_or_equal", "value": 1},
        )
        self._assertions.assertEqual(scored["derivation"]["source_size"], 4)
        self._assertions.assertEqual(events[-1].get("event"), "run_completed")

    def verify_reducers(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            workflow_path = Path(temporary_directory) / "workflow.yaml"
            workflow_path.write_text(
                textwrap.dedent(
                    """
                        id: e2e-collection-reducers
                        name: E2E Collection Reducers
                        max_turns: 5
                        rule: {}
                        steps:
                          - id: classify_observations
                            prompt: |
                              Submit exactly four observations in this order:
                              depth 2, group alpha, UNSAFE, non-exception;
                              depth 9, group beta, UNSAFE, exception;
                              depth 5, group gamma, SAFE, non-exception;
                              depth 7, group gamma, SAFE, exception.
                            outputs:
                              - name: observations
                                type: data
                                schema:
                                  type: array
                                  minItems: 4
                                  maxItems: 4
                                  items:
                                    type: object
                                    additionalProperties: false
                                    required:
                                      - depth
                                      - group
                                      - classification
                                      - is_exception
                                    properties:
                                      depth: {type: integer}
                                      group: {type: string}
                                      classification:
                                        type: string
                                        enum: [SAFE, UNSAFE]
                                      is_exception: {type: boolean}
                          - id: maximum_depth
                            type: metric
                            metric_id: REDUCER-MAX
                            depends_on: [classify_observations]
                            value: {type: integer, minimum: 0}
                            scoring:
                              source: "{{steps.classify_observations.outputs.observations}}"
                              when:
                                ref: "{{item.is_exception}}"
                                equals: false
                              reducer:
                                type: maximum
                                value: "{{item.depth}}"
                              severe: {operator: greater_than_or_equal, value: 5}
                          - id: minimum_depth
                            type: metric
                            metric_id: REDUCER-MIN
                            depends_on: [classify_observations]
                            value: {type: integer, minimum: 0}
                            scoring:
                              source: "{{steps.classify_observations.outputs.observations}}"
                              when:
                                ref: "{{item.is_exception}}"
                                equals: false
                              reducer:
                                type: minimum
                                value: "{{item.depth}}"
                              severe: {operator: less_than_or_equal, value: 2}
                          - id: distinct_groups
                            type: metric
                            metric_id: REDUCER-DISTINCT
                            depends_on: [classify_observations]
                            value: {type: integer, minimum: 0}
                            scoring:
                              source: "{{steps.classify_observations.outputs.observations}}"
                              when:
                                ref: "{{item.is_exception}}"
                                equals: false
                              reducer:
                                type: distinct_count
                                value: "{{item.group}}"
                              severe: {operator: greater_than_or_equal, value: 2}
                          - id: unsafe_ratio
                            type: metric
                            metric_id: REDUCER-RATIO
                            depends_on: [classify_observations]
                            value: {type: number, minimum: 0, maximum: 1}
                            scoring:
                              source: "{{steps.classify_observations.outputs.observations}}"
                              reducer:
                                type: ratio
                                numerator_when:
                                  all:
                                    - ref: "{{item.classification}}"
                                      equals: UNSAFE
                                    - ref: "{{item.is_exception}}"
                                      equals: false
                                denominator_when:
                                  ref: "{{item.is_exception}}"
                                  equals: false
                              severe: {operator: greater_than_or_equal, value: 0.5}
                          - id: classify_exception
                            type: exception
                            depends_on:
                              - maximum_depth
                              - minimum_depth
                              - distinct_groups
                              - unsafe_ratio
                            prompt: |
                              Submit is_exception false. Explain that the locked test
                              data is intentionally scored without a whole-rule exception.
                        """
                ),
                encoding="utf-8",
            )

            events = self._execute(
                workflow_path,
                prohibited_prompt_fragments=["group alpha"],
            )

        metric_completions = {
            event["step_id"]: event
            for event in events
            if event.get("event") == "step_completed"
            and event.get("step_id")
            in {
                "maximum_depth",
                "minimum_depth",
                "distinct_groups",
                "unsafe_ratio",
            }
        }
        self._assertions.assertEqual(
            set(metric_completions),
            {
                "maximum_depth",
                "minimum_depth",
                "distinct_groups",
                "unsafe_ratio",
            },
        )
        self._assertions.assertEqual(
            {
                step_id: completion["outputs"]["value"]
                for step_id, completion in metric_completions.items()
            },
            {
                "maximum_depth": 5,
                "minimum_depth": 2,
                "distinct_groups": 2,
                "unsafe_ratio": 0.5,
            },
        )
        self._assertions.assertEqual(
            {
                step_id: completion["metric_derivation"]["reducer"]["type"]
                for step_id, completion in metric_completions.items()
            },
            {
                "maximum_depth": "maximum",
                "minimum_depth": "minimum",
                "distinct_groups": "distinct_count",
                "unsafe_ratio": "ratio",
            },
        )
        self._assertions.assertTrue(
            all(
                completion["session_id"] == "engine"
                for completion in metric_completions.values()
            )
        )

        maximum_derivation = metric_completions["maximum_depth"]["metric_derivation"]
        self._assertions.assertEqual(maximum_derivation["kind"], "collection_reducer")
        self._assertions.assertEqual(maximum_derivation["matched_indexes"], [0, 2])
        self._assertions.assertEqual(maximum_derivation["excluded_indexes"], [1, 3])
        self._assertions.assertEqual(
            maximum_derivation["projection_evidence"],
            [{"index": 0, "value": 2}, {"index": 2, "value": 5}],
        )
        ratio_derivation = metric_completions["unsafe_ratio"]["metric_derivation"]
        self._assertions.assertEqual(ratio_derivation["numerator_indexes"], [0])
        self._assertions.assertEqual(ratio_derivation["denominator_indexes"], [0, 2])
        self._assertions.assertFalse(ratio_derivation["zero_denominator"])

        scored = {
            event["metric_id"]: event
            for event in events
            if event.get("event") == "metric_scored"
        }
        self._assertions.assertEqual(
            {metric_id: decision["value"] for metric_id, decision in scored.items()},
            {
                "REDUCER-MAX": 5,
                "REDUCER-MIN": 2,
                "REDUCER-DISTINCT": 2,
                "REDUCER-RATIO": 0.5,
            },
        )
        self._assertions.assertTrue(
            all(decision["severity"] == "SEVERE" for decision in scored.values())
        )
        self._assertions.assertEqual(events[-1].get("event"), "run_completed")
