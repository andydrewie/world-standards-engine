import Wse.BoardEvidence

namespace Wse.FrozenBoard
open Board

-- Specification over the original unsorted stream, independently of latest.
def current (cutoff : String) (g : Group) (r : Event) : Prop :=
  r ∈ g.records ∧ r.recorded ≤ cutoff ∧
  ∀ s ∈ g.records, s.recorded ≤ cutoff → s.recorded ≤ r.recorded

-- No vacuous clearance and no admission of mismatched contemporaneous records.
-- The reverse direction requires the evaluator to accept sufficient evidence.
def exactSupport : Prop :=
  ∀ (cutoff : String) (g : Group),
    (assess cutoff g).state = .yes ↔
      (∃ r, current cutoff g r) ∧
      ∀ r, current cutoff g r → r.subject = g.expected ∧ r.claim = some .yes

-- Even if an earlier edition was positive and another current observation is
-- affirmative, a withdrawal takes away support. No older fallback is allowed.
def withdrawalRemovesSupport : Prop :=
  ∀ (cutoff : String) (g : Group) (r : Event),
    current cutoff g r → r.claim = none → (assess cutoff g).state = .unknown

-- When the current batch is bound to the right scope and has no withdrawal,
-- opposite answers must be reported as a conflict, even alongside unknowns.
def opposingClaimsConflict : Prop :=
  ∀ (cutoff : String) (g : Group) (a b : Event),
    current cutoff g a → current cutoff g b →
    a.claim = some .yes → b.claim = some .no →
    (∀ r, current cutoff g r → r.subject = g.expected ∧ r.claim ≠ none) →
    (assess cutoff g).state = .conflict

-- Adding later observations cannot change the old answer or its explanation.
def futureDoesNotRewriteHistory : Prop :=
  ∀ (cutoff : String) (g : Group) (extra : List Event),
    (∀ r ∈ extra, cutoff < r.recorded) →
    assess cutoff { g with records := g.records ++ extra } = assess cutoff g

-- Conditional votes cannot authorize even under a counterfactual external grant.
-- The public and local simulator receive no such grant, for any vote.
def scopedPermission : Prop :=
  (∀ authority, permission .conditional authority = false) ∧
  (∀ vote, simulatedPermission vote = false)

end Wse.FrozenBoard
