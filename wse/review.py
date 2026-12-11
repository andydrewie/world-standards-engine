"""Select versioned catalog review records for the evaluator's knowledge window."""

from .records import canonical, digest, validate

REVIEW_DEPENDENCY = "interpretation-review"
RESEARCH_STATUSES = frozenset({"research", "research-modeled", "research-only", "machine-reviewed"})


def _wire_state(review):
    status = review.get("status")
    if isinstance(status, str) and status in RESEARCH_STATUSES:
        return "research"
    reviewer = review.get("practitionerReviewer")
    if (
        status == "practitioner-reviewed"
        and review.get("practitionerStatus") == "reviewed"
        and isinstance(reviewer, str)
        and reviewer.strip()
    ):
        return "practitioner-reviewed"
    return "unresolved"


def select_review(interpretation, *, action_date, knowledge_date):
    """Project the latest recorded review effective for the proposed action."""
    version = interpretation["version"]
    review = interpretation.get("review", {})
    revisions = interpretation.get("reviewRevisions", [])
    if not isinstance(revisions, list):
        raise ValueError("Interpretation review revisions must be an array")
    versions = {version}
    recording_dates = set()
    latest = ""
    for revision in revisions:
        if not isinstance(revision, dict) or not isinstance(revision.get("status"), str):
            raise ValueError("Interpretation review revisions require a status")
        revision_version = revision["version"]
        recorded_at = revision["recordedAt"]
        effective_from = revision.get("effectiveFrom", "0001-01-01")
        validate("version", revision_version)
        validate("date", recorded_at)
        validate("date", effective_from)
        if revision_version in versions or recorded_at in recording_dates:
            raise ValueError(f"Ambiguous review history for {interpretation['id']}")
        versions.add(revision_version)
        recording_dates.add(recorded_at)
        if latest < recorded_at <= knowledge_date and effective_from <= action_date:
            latest = recorded_at
            version = revision_version
            review = revision
    return {
        **review,
        "version": version,
        "evaluatorState": _wire_state(review),
        "sha256": digest(canonical(review)),
    }


def bind_rule_reviews(rules, interpretations, *, action_date, knowledge_date):
    """Pin the catalog's selected records to the actual Lean input rules."""
    identities = {rule["interpretationId"] for rule in rules}
    reviews = {
        identifier: select_review(
            interpretations[identifier], action_date=action_date, knowledge_date=knowledge_date,
        )
        for identifier in sorted(identities)
    }
    bound = []
    for rule in rules:
        identifier = rule["interpretationId"]
        review = reviews[identifier]
        bound.append({
            **rule,
            "interpretationVersion": interpretations[identifier]["version"],
            "interpretationReview": review["evaluatorState"],
            "interpretationReviewVersion": review["version"],
            "interpretationReviewSha256": review["sha256"],
        })
    return bound, reviews


def relevant_reviews(result, reviews):
    """Track the reviews of applicable and potentially applicable findings."""
    identities = {
        finding["interpretationId"]
        for alternative in result["alternatives"]
        for finding in alternative["findings"]
        if finding["applicability"] != "not-applicable"
    }
    return {identifier: reviews[identifier] for identifier in sorted(identities)}
