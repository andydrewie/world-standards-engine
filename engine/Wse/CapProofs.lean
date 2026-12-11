import Wse.CapTargets

namespace Wse.CapProofs
open Wse.StatutoryCap

theorem ceilingAtLeastEachLeg : FrozenCap.ceilingAtLeastEachLeg := by
  intro turnover
  exact ⟨Nat.le_max_left _ _, Nat.le_max_right _ _⟩

theorem ceilingNeedsAllModeledInputs : FrozenCap.ceilingNeedsAllModeledInputs := by
  intro request amount ceilings
  unfold evaluate at ceilings
  split at ceilings
  · contradiction
  · split at ceilings
    · contradiction
    · split at ceilings
      · assumption
      · contradiction

theorem knownNonQualificationProducesNoCeiling :
    FrozenCap.knownNonQualificationProducesNoCeiling := by
  intro request outside
  simp [evaluate, outside]

end Wse.CapProofs
