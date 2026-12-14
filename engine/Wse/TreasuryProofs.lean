import Wse.TreasuryTargets

namespace Wse.TreasuryProofs

theorem reassessExactly : FrozenTreasury.reassessExactly := by
  intro h b i
  cases h <;> cases b <;> cases i <;> decide

theorem holdExactly : FrozenTreasury.holdExactly := by
  intro h b i
  cases h <;> cases b <;> cases i <;> decide

theorem seekEvidenceExactly : FrozenTreasury.seekEvidenceExactly := by
  intro h b i
  cases h <;> cases b <;> cases i <;> decide

theorem humanReviewExactly : FrozenTreasury.humanReviewExactly := by
  intro h b i
  cases h <;> cases b <;> cases i <;> decide

end Wse.TreasuryProofs
