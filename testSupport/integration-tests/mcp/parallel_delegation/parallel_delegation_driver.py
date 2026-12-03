"""Submits workflow turns for the parallel review integration cases."""

from parallel_delegation.review_script import DelegationReviewScript

"""
solid-name: ParallelDelegationDriver
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Submits prepared output and drives inline and linked review workflows to completion.
"""


class ParallelDelegationDriver:
    def __init__(self, script: DelegationReviewScript) -> None:
        self.script = script

    def submit(self, parent, run_id, ready):
        step = ready["steps"][0]
        return parent.next(run_id, {step["instance_id"]: self.script.submission(step)})
