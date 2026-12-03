"""Verifies each parent native collect has recorded delegation progress."""

from datetime import datetime

"""
solid-name: ParallelReviewNativeProgress
solid-category: unit-test
solid-spec: [SPEC-081]
solid-description: Correlates native parent advances with actual worker settlements and newly issued offers.
"""


class ParallelReviewNativeProgress:
    def verify(
        self,
        advances: list[tuple[dict, datetime, datetime, dict]],
        events: list[dict],
        initial: dict,
        completions: dict[str, datetime],
    ) -> None:
        issued = {
            event["delegation_id"]: datetime.fromisoformat(event["ts"])
            for event in events
            if event["event"] == "delegation_offered"
        }
        accepted = {
            event["delegation_id"]: datetime.fromisoformat(event["ts"])
            for event in events
            if event["event"] == "delegation_accepted"
        }
        offer_ids = [
            {
                offer["arguments"]["delegation_id"]
                for offer in response.get("delegations", [])
                if offer.get("tool") == "flow_start"
            }
            for response in [initial, *(advance[3] for advance in advances)]
        ]
        seen_offers = offer_ids[0]
        consumed = set()
        for (_, requested, returned, _), offered_ids in zip(advances, offer_ids[1:]):
            new_offers = offered_ids - seen_offers
            assert all(
                delegation_id in issued and issued[delegation_id] <= returned
                for delegation_id in new_offers
            ), "Parent response showed an offer without a durable issuance"
            collected = {
                delegation_id
                for delegation_id in completions.keys() - consumed
                if requested <= accepted[delegation_id] <= returned
                and completions[delegation_id] <= accepted[delegation_id]
            }
            assert collected or new_offers, (
                f"Parent polled without a new completion or launch at {requested}"
            )
            consumed.update(collected)
            seen_offers.update(new_offers)
