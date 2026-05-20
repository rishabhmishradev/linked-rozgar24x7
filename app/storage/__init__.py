"""AWS-backed storage helpers for ATS and enhancement submissions."""

from .ats_submission_store import AtsSubmissionStore, StoredSubmission
from .enhancement_submission_store import (
    EnhancementSubmissionStore,
    StoredEnhancementSubmission,
)
from .iiitb_candidate_details_store import (
    IiitbCandidateDetailsStore,
    StoredIiitbCandidateDetails,
)
from .krutanic_candidate_details_store import (
    KrutanicCandidateDetailsStore,
    StoredKrutanicCandidateDetails,
)

__all__ = [
    "AtsSubmissionStore",
    "EnhancementSubmissionStore",
    "IiitbCandidateDetailsStore",
    "KrutanicCandidateDetailsStore",
    "StoredEnhancementSubmission",
    "StoredIiitbCandidateDetails",
    "StoredKrutanicCandidateDetails",
    "StoredSubmission",
]
