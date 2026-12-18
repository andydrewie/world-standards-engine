import Lean.Replay
import Lean.Util.CollectAxioms
import Lean.Data.Json

/- Separate executable audit. Like the project's CapitalAudit, this loads the local
   .olean declarations as data, not as trusted imports. It has its own goal list. -/
open Lean

private def names : List Name :=
  [`jointBound, `residualExact, `edge, `replace, `release, `noRestoration,
   `conservation, `closed, `batchExactly, `once, `staleSnapshots, `actualFork]

private def target (n : Name) := `LineTargets ++ n
private def result (n : Name) := `LineProofs ++ n

/- Lean automatically emits these untrusted executable workers and unused
   constructor equality shortcuts. Exclude them from the *environment* prior
   to replay, so a proof depending on one cannot pass this audit. -/
private def excludedModel : List Name :=
  [`Line.load._unsafe_rec, `Line.Fresh._unsafe_rec, `Line.finish._unsafe_rec,
   `Line.seen._unsafe_rec, `Line.tight._unsafe_rec, `Line.serial._unsafe_rec,
   `Line.Amount.mk.injEq, `Line.Caps.mk.injEq, `Line.Flow.mk.injEq,
   `Line.Change.mk.injEq, `Line.Posting.mk.injEq]

private def equations : List Name :=
  [`Line.finish.eq_1, `Line.finish.eq_2, `Line.seen.eq_1, `Line.seen.eq_2,
   `Line.serial.eq_1, `Line.serial.eq_2]

private def splitters : List String :=
  ["_private.LineProofs.0.Line.finish.match_3.splitter", "_private.LineProofs.0.Line.load.match_1.splitter"]

private abbrev Group := Std.HashMap Name ConstantInfo
private def refuse (s : String) : IO α := throw (IO.userError s)

private def recheck (env : Environment) (mod : Name) (deps : List Name) :
    IO (Environment × Group) := do
  let (blob, _) ← readModuleData (← findOLean mod)
  unless blob.imports.toList.map (·.module) == deps do refuse s!"unexpected import {mod}"
  if mod == `LineModel then
    for n in excludedModel do
      let some auto := blob.constants.find? (fun info => info.name == n)
        | refuse s!"expected generated declaration {n}"
      if n.toString.endsWith "._unsafe_rec" then
        unless auto.isUnsafe || auto.isPartial do refuse s!"not an execution worker {n}"
      else
        unless auto matches .thmInfo _ do refuse s!"not an unused equality lemma {n}"
  let mut items : Group := {}
  for info in blob.constants do
    let n := info.name
    if mod == `LineModel && excludedModel.contains n then continue
    if items.contains n || env.contains n then refuse s!"duplicate {n}"
    if info.isUnsafe || info.isPartial then refuse s!"non-total {n}"
    if info matches .axiomInfo _ then refuse s!"axiom {n}"
    if mod == `LineProofs then
      unless (info matches .thmInfo _) || splitters.contains n.toString do refuse s!"theorem expected {n}"
      unless isPrivateName n || equations.contains n || (names.map result).contains n do refuse s!"extraneous {n}"
    items := items.insert n info
  let fresh ← env.replay items
  for (n,_) in items do
    unless fresh.contains n do refuse s!"skipped {n}"
    let (_,acc) := ((CollectAxioms.collect n).run fresh).run {}
    unless acc.axioms.isEmpty do refuse s!"dependency {n}: {acc.axioms}"
  return (fresh,items)

private def audit : IO Json := do
  initSearchPath (← findSysroot)
  let base ← importModules #[{module := `Init}] {} (trustLevel := 0)
  let (mathEnv,defs) ← recheck base `LineModel [`Init]
  let (fixed,goals) ← recheck mathEnv `LineTargets [`Init,`LineModel]
  unless goals.size == names.length do refuse "target count changed"
  let (checked,pfs) ← recheck fixed `LineProofs [`Init,`LineTargets]
  for n in names do
    let some (.defnInfo p) := goals[target n]? | refuse s!"no target {n}"
    unless p.levelParams.isEmpty && p.type == mkSort .zero do refuse s!"not a proposition {n}"
    let some (.thmInfo th) := checked.find? (result n) | refuse s!"missing theorem {n}"
    unless pfs.contains (result n) && th.levelParams.isEmpty && th.type == mkConst (target n)
      do refuse s!"wrong theorem type {n}"
  return Json.mkObj [
    ("targets",toJson (names.map toString)),
    ("modelReplayed",toJson defs.size),
    ("generatedModelExclusions",toJson (excludedModel.map toString)),
    ("targetDeclarations",toJson goals.size),
    ("proofDeclarations",toJson pfs.size),
    ("privateHelpers",toJson (pfs.keys.filter (fun n => isPrivateName n && !splitters.contains n.toString)).length),
    ("generatedSplitters",toJson (pfs.keys.filter (fun n => splitters.contains n.toString)).length),
    ("generatedEquationTheorems",toJson ((equations.filter pfs.contains).map toString)),
    ("transitiveAxioms",Json.arr #[])]

def main : IO UInt32 := do
  try
    IO.println (← audit).compress
    return 0
  catch err =>
    IO.eprintln s!"audit: {err}"
    return 2
