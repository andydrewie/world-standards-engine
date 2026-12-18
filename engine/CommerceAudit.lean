import Lean.Replay
import Lean.Util.CollectAxioms
import Lean.Data.Json

open Lean

private def targets : List Name := [
  `mandatoryDominates, `humanOnlyWhenComplete, `adviceNeverExecutes, `noInheritedAuthority,
  `supportedExactly, `adverseDisagreement, `currentExactly, `noExpiredPermission,
  `noFutureKnowledge, `reserveExactly, `knownBreachSurvivesGaps, `reserveMonotonic,
  `conflictingObligations, `changeReopens]

private def frozen (t : Name) := `Wse.FrozenCommerce ++ t
private def proofName (t : Name) := `Wse.CommerceProofs ++ t

private def functions : List Name :=
  [`decide, `route, `stop, `reconcile, `directives, `reserve, `window, `unchanged].map
    (fun n => `Wse.Commerce ++ n)

private def reject (message : String) : IO α := throw (IO.userError message)

-- Read declaration data only. No candidate imports or module initializers are
-- installed in the checking environment. The driver builds every module afresh.
private def declarations (env : Environment) (mod : Name) (imports : Array Name)
    (candidate : Option System.FilePath := none) : IO (Std.HashMap Name ConstantInfo) := do
  let path ← match candidate with
    | some path => pure path
    | none => findOLean mod
  let (data, _) ← readModuleData path
  unless data.imports.map (·.module) == imports do reject s!"unexpected imports for {mod}"
  let mut extra := {}
  for ci in data.constants do
    let name := ci.name
    if env.contains name || extra.contains name then reject s!"duplicate declaration {name}"
    if ci.isUnsafe || ci.isPartial then reject s!"unsafe or partial declaration {name}"
    if let .axiomInfo _ := ci then reject s!"declared axiom {name}"
    if mod == `Wse.CommerceProofs then
      unless isPrivateName name || (targets.map proofName).contains name do
        reject s!"unexpected public declaration {name}"
      match ci with
      | .thmInfo _ | .defnInfo _ => pure ()
      | _ => reject s!"unsupported proof declaration {name}"
    extra := extra.insert name ci
  return extra

private def recheck (base : Environment) (extra : Std.HashMap Name ConstantInfo) :
    IO Environment := do
  let checked ← try base.replay extra catch e => reject s!"kernel replay rejected declarations: {e}"
  for (name, _) in extra do
    unless checked.contains name do reject s!"kernel skipped {name}"
  return checked

private def checkType (declaration : Option ConstantInfo) (t : Name) : IO Unit := do
  let some (.thmInfo proof) := declaration | reject s!"missing theorem {proofName t}"
  unless proof.type == mkConst (frozen t) && proof.levelParams.isEmpty do
    reject s!"changed theorem target {proofName t}"

private def dependencies (env : Environment) (name : Name) : IO CollectAxioms.State := do
  let (_, state) := ((CollectAxioms.collect name).run env).run {}
  unless state.axioms.isEmpty do reject s!"transitive axiom at {name}: {state.axioms}"
  return state

private def audit (candidate : Option System.FilePath) : IO Json := do
  initSearchPath (← findSysroot)
  let base ← importModules #[{ module := `Init }] {} (trustLevel := 0)
  let model ← declarations base `Wse.Commerce #[`Init]
  let rules ← recheck base model
  let goals ← declarations rules `Wse.CommerceTargets #[`Init, `Wse.Commerce]
  unless goals.size == targets.length && targets.all (fun t => goals.contains (frozen t)) do
    reject "wrong set of frozen targets"
  let trusted ← recheck rules goals
  let submitted ← declarations trusted `Wse.CommerceProofs #[`Init, `Wse.CommerceTargets] candidate
  for t in targets do checkType submitted[proofName t]? t
  let checked ← recheck trusted submitted
  let mut reports := #[]
  for t in targets do
    let name := proofName t
    checkType (checked.find? name) t
    let used ← dependencies checked name
    let references := (targets.map proofName).filter (fun n => n != name && used.visited.contains n)
    reports := reports.push <| Json.mkObj [
      ("theorem", toJson (toString name)),
      ("target", toJson (toString (frozen t))),
      ("axioms", toJson (used.axioms.map toString)),
      ("usesTheorems", toJson (references.map toString)),
      ("usesFunctions", toJson ((functions.filter used.visited.contains).map toString))]
  -- Reject even a placeholder in an unused private helper.
  for (name, _) in submitted do
    if isPrivateName name then discard (dependencies checked name)
  return Json.mkObj [
    ("modelDeclarations", toJson model.size), ("targetDeclarations", toJson goals.size),
    ("proofModuleDeclarations", toJson submitted.size), ("theorems", Json.arr reports)]

def main (args : List String) : IO UInt32 := do
  try
    if args.length > 1 then reject "expected zero or one compiled proof module"
    IO.println (← audit (args.head?.map System.FilePath.mk)).compress
    return 0
  catch e =>
    IO.eprintln s!"error: {e}"
    return 2
