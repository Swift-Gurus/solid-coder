from dataclasses import dataclass

from harness.delegation.delegation_admission_storing import DelegationAdmissionStoring
from harness.delegation.delegation_expansions_reading import DelegationExpansionsReading
from harness.delegation.delegation_history_reading import DelegationHistoryReading
from harness.delegation.delegation_owner_closing import DelegationOwnerClosing
from harness.delegation.delegation_publication_writing import (
    DelegationPublicationWriting,
)
from harness.delegation.delegation_reading import DelegationReading
from harness.delegation.delegation_retry_writing import DelegationRetryWriting
from harness.delegation.persistence.delegation_failure_writer import (
    DelegationFailureWriting,
)
from harness.delegation.persistence.delegation_start_writer import (
    DelegationStartWriting,
)
from harness.delegation.session.session_work_reading import SessionWorkReading
from harness.delegation.subagent.subagent_offer_storing import SubagentOfferStoring

"""
solid-name: DelegationJournal
solid-category: model
solid-spec: [SPEC-080]
solid-description: Groups project-local delegation admission, ownership, attempt, publication, and worker roles.
"""


@dataclass(frozen=True)
class DelegationJournal:
    admission: DelegationAdmissionStoring
    records: DelegationReading
    histories: DelegationHistoryReading
    owner_state: DelegationExpansionsReading
    closures: DelegationOwnerClosing
    publication: DelegationPublicationWriting
    starts: DelegationStartWriting
    failures: DelegationFailureWriting
    retries: DelegationRetryWriting
    session_work: SessionWorkReading
    offers: SubagentOfferStoring
