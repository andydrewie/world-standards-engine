import Lean.Replay
import Lean.Util.CollectAxioms
import Wse.Targets
import Wse.CapTargets
import Wse.ChangeTargets

open Lean

private def decisionTargets : List String := [
  "positiveRequiresSatisfiedExpression",
  "missingRequiredEvidenceCannotSatisfy",
  "satisfiedIsWithinScopeAndDate",
  "materialGapPreventsReadiness",
  "eligibilityRequiresReadiness",
  "witnessIsEligible",
  "noWitnessInEnumeratedDomain",
  "syntheticCompatibleWitness",
  "syntheticBinaryIncompatibility"]

private def capTargets : List String := [
  "ceilingAtLeastEachLeg",
  "ceilingNeedsAllModeledInputs",
  "knownNonQualificationProducesNoCeiling"]

private def changeTargets : List String := [
  "eligibleRequiresCompleteAssessment",
  "unsettledRequirementExcludesOption",
  "rankingRequiresReadyId"]

private def boardTargets : List String := [
  "exactSupport",
  "withdrawalRemovesSupport",
  "opposingClaimsConflict",
  "futureDoesNotRewriteHistory",
  "scopedPermission"]

private def treasuryTargets : List String := [
  "reassessExactly",
  "holdExactly",
  "seekEvidenceExactly",
  "humanReviewExactly"]

private def permittedAxioms : List Name :=
  [`propext, `Quot.sound, `Classical.choice]

private def audit (moduleName trustedModule : Name) (targets : List String)
    (family : String) (allowed : List Name := permittedAxioms) : IO Unit := do
  initSearchPath (← findSysroot)
  let proofPrefix := s!"Wse.{family}Proofs."
  let targetPrefix := s!"Wse.Frozen{family}."
  let trusted ← importModules #[{ module := trustedModule }] {} (trustLevel := 0)
  let submitted ← importModules #[{ module := moduleName }] {} (trustLevel := 0)
  let mut extra : Std.HashMap Name ConstantInfo := {}
  for (name, declaration) in submitted.constants.toList do
    if (trusted.find? name).isNone then
      extra := extra.insert name declaration
  for target in targets do
    let proofName := (proofPrefix ++ target).toName
    let targetName := (targetPrefix ++ target).toName
    let some (.thmInfo proof) := extra[proofName]? |
      throw (IO.userError s!"missing proof theorem {proofName}")
    if proof.type != mkConst targetName then
      throw (IO.userError s!"changed theorem target for {proofName}")
    if !proof.levelParams.isEmpty then
      throw (IO.userError s!"unexpected universe parameters for {proofName}")
    let (_, used) := ((CollectAxioms.collect proofName).run submitted).run {}
    let disallowed := used.axioms.filter (fun name => !allowed.contains name)
    if !disallowed.isEmpty then
      throw (IO.userError s!"disallowed transitive axiom dependencies for {proofName}: {disallowed.toList}")
  let checked ← trusted.replay extra
  for target in targets do
    let name := (proofPrefix ++ target).toName
    if (checked.find? name).isNone then
      throw (IO.userError s!"kernel replay did not add {name}")
    let (_, used) := ((CollectAxioms.collect name).run checked).run {}
    let axioms := used.axioms.toList.map toString |>.mergeSort (· ≤ ·)
    let axiomList := if axioms.isEmpty then "none" else String.intercalate ", " axioms
    IO.println s!"CHECKED {name} | axioms: {axiomList}"

def main (args : List String) : IO UInt32 := do
  try
    match args with
    | "--treasury" :: rest =>
      audit ((rest.headD "Wse.TreasuryProofs").toName) `Wse.TreasuryTargets treasuryTargets "Treasury" []
    | "--board" :: rest =>
      audit ((rest.headD "Wse.BoardProofs").toName) `Wse.BoardTargets boardTargets "Board"
    | ["--cap"] => audit `Wse.CapProofs `Wse.CapTargets capTargets "Cap"
    | ["--change"] => audit `Wse.ChangeProofs `Wse.ChangeTargets changeTargets "Change"
    | _ => audit ((args.headD "Wse.Proofs").toName) `Wse.Targets decisionTargets ""
    pure 0
  catch error =>
    IO.eprintln s!"error: {error}"
    pure 2
