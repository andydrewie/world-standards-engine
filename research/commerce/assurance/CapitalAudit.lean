import Lean.Replay
import Lean.Util.CollectAxioms
import Lean.Data.Json

/- Recheck frozen definitions, then frozen propositions, then theorem bodies.
   Follows the repository's CommerceAudit approach. The candidate declarations
   enter the kernel as data. None of these modules is imported by this file. -/
open Lean

private def goals : List Name := [
  `deficitExactly, `infeasibleExactly, `requestExactly, `constructiveMaximum,
  `sharedRecovery, `residualExactly, `residualAbsent, `residualMaximum,
  `substitutionBound, `pairedErrors, `triageFloor]

private def modelNames : List Name := [
  `Wse.Capital.Limits, `Wse.Capital.Fits, `Wse.Capital.ceiling, `Wse.Capital.maximum,
  `Wse.Capital.otherAfterWarehouse, `Wse.Capital.splitAt,
  `Wse.Observation.wrong, `Wse.Observation.errors, `Wse.Observation.Handoff, `Wse.Observation.penalty]

private def goal (n : Name) := `Wse.CapitalTargets ++ n
private def result (n : Name) := `Wse.CapitalProofs ++ n
private def failAudit (message : String) : IO α := throw (IO.userError message)

private def loadData (base : Environment) (mod : Name) (imports : Array Name) :
    IO (Std.HashMap Name ConstantInfo) := do
  let (data, _) ← readModuleData (← findOLean mod)
  unless data.imports.map (·.module) == imports do
    failAudit s!"unexpected imports for {mod}"
  let mut constants := {}
  for ci in data.constants do
    let n := ci.name
    if constants.contains n || base.contains n then failAudit s!"repeated declaration {n}"
    if ci.isUnsafe || ci.isPartial then failAudit s!"unsafe or partial declaration {n}"
    if let .axiomInfo _ := ci then failAudit s!"declared axiom {n}"
    if mod == `CapitalProofs then
      unless isPrivateName n || (goals.map result).contains n do
        failAudit s!"extra public declaration {n}"
      unless ci matches .thmInfo _ do failAudit s!"unexpected declaration kind {n}"
    constants := constants.insert n ci
  return constants

private def check (base : Environment) (constants : Std.HashMap Name ConstantInfo) :
    IO Environment := do
  let checked ← try base.replay constants catch e =>
    failAudit s!"kernel replay failed: {e}"
  for (n, _) in constants do
    unless checked.contains n do failAudit s!"skipped declaration {n}"
  return checked

private def exactType (ci : Option ConstantInfo) (t : Name) : IO Unit := do
  let some (.thmInfo p) := ci | failAudit s!"missing theorem {result t}"
  unless p.levelParams.isEmpty && p.type == mkConst (goal t) do
    failAudit s!"altered proposition {result t}"

private def collect (env : Environment) (name : Name) : IO CollectAxioms.State := do
  let (_, state) := ((CollectAxioms.collect name).run env).run {}
  unless state.axioms.isEmpty do failAudit s!"transitive axioms at {name}: {state.axioms}"
  return state

private def report (env : Environment) (n : Name) (helpers : List Name) :
    IO Json := do
  let info ← collect env n
  let uses := fun (xs : List Name) => (xs.filter (fun q =>
    q != n && info.visited.contains q)).map toString
  return Json.mkObj [
    ("name", toJson n.toString),
    ("axioms", toJson (info.axioms.map toString)),
    ("usesTheorems", toJson (uses (goals.map result))),
    ("usesFrozenTargets", toJson (uses (goals.map goal))),
    ("usesModel", toJson (uses modelNames)),
    ("usesHelpers", toJson (uses helpers))]

private def audit : IO Json := do
  initSearchPath (← findSysroot)
  let initial ← importModules #[{ module := `Init }] {} (trustLevel := 0)
  let model ← loadData initial `CapitalModel #[`Init]
  let definitions ← check initial model
  for n in modelNames do
    unless model.contains n do failAudit s!"missing model declaration {n}"
    discard (collect definitions n)
  let targets ← loadData definitions `CapitalTargets #[`Init, `CapitalModel]
  unless targets.size == goals.length do failAudit "unexpected target count"
  for t in goals do
    let some (.defnInfo p) := targets[goal t]? | failAudit s!"missing proposition {t}"
    unless p.levelParams.isEmpty && p.type == mkSort .zero do failAudit s!"wrong proposition sort {t}"
  let trusted ← check definitions targets
  for t in goals do discard (collect trusted (goal t))
  let proofs ← loadData trusted `CapitalProofs #[`Init, `CapitalTargets]
  for t in goals do exactType proofs[result t]? t
  let checked ← check trusted proofs
  let helpers := (proofs.keys.filter isPrivateName).mergeSort (fun x y => x.toString ≤ y.toString)
  let mut named := #[]
  for t in goals do
    exactType (checked.find? (result t)) t
    named := named.push (← report checked (result t) helpers)
  -- Unreferenced private theorems are checked too.
  let other ← helpers.mapM fun n => report checked n helpers
  return Json.mkObj [
    ("modelDeclarations", toJson model.size), ("targetDeclarations", toJson targets.size),
    ("proofDeclarations", toJson proofs.size), ("named", Json.arr named), ("helpers", toJson other)]

def main : IO UInt32 := do
  try
    IO.println (← audit).compress
    return 0
  catch e =>
    IO.eprintln s!"audit error: {e}"
    return 2
