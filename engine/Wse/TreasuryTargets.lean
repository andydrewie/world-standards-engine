import Wse.Treasury

namespace Wse.FrozenTreasury
open Treasury

-- Historical findings remain in the record. They cannot route a current action.
def reassessExactly : Prop :=
  ∀ historical blocked incomplete,
    handoff historical blocked incomplete = "reassess" ↔ historical = true

-- A known restriction holds a current proposal even with open questions.
def holdExactly : Prop :=
  ∀ historical blocked incomplete,
    handoff historical blocked incomplete = "hold-proposal" ↔
      historical = false ∧ blocked = true

def seekEvidenceExactly : Prop :=
  ∀ historical blocked incomplete,
    handoff historical blocked incomplete = "seek-evidence" ↔
      historical = false ∧ blocked = false ∧ incomplete = true

-- Referral to a person is possible only for a complete, current, unblocked review.
def humanReviewExactly : Prop :=
  ∀ historical blocked incomplete,
    handoff historical blocked incomplete = "human-review" ↔
      historical = false ∧ blocked = false ∧ incomplete = false

end Wse.FrozenTreasury
