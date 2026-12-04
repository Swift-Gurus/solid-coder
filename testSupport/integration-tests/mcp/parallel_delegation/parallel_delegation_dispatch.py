"""Submits prepared inputs for a parallel review owner."""

"""
solid-name: ParallelDelegationDispatch
solid-category: unit-test
solid-spec: [SPEC-080]
solid-description: Admits delegated work by submitting the owner's prepared review inputs.
"""


class ParallelDelegationDispatch:
    def submit(self, parent, prepared, project):
        return parent.next(
            prepared["run_id"], {prepared["steps"][0]["instance_id"]: project.prepared}
        )
