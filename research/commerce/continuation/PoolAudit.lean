import Lean.Replay
import Lean.Util.CollectAxioms
import Lean.Data.Json

/- Inspect declarations as data, then run kernel replay in a fresh Init.
   No extension under test is imported into this validator. -/
open Lean
private def goals : List Name :=
  [`occurrence,`confirms,`adverse,`residual,`decoupled,`between,`continuation,`incompatible]
private def target (n : Name) := `PoolTargets ++ n
private def result (n : Name) := `PoolProofs ++ n
private def skip : List Name := [`Pool.served._unsafe_rec,`Pool.Statement.mk.injEq]

private def refuse (reason : String) : IO α := throw (IO.userError reason)

private abbrev Group := Std.HashMap Name ConstantInfo

private def recheck (env : Environment) (mod : Name) (deps : List Name) :
    IO (Environment × Group) := do
  let (blob,_) ← readModuleData (← findOLean mod)
  unless blob.imports.toList.map (·.module) == deps do refuse s!"unexpected imports in {mod}"
  let mut items : Group := {}
  let mut skipped := []
  for info in blob.constants do
    let n := info.name
    if mod == `PoolModel && skip.contains n then
      skipped := n :: skipped
      if n.toString.endsWith "._unsafe_rec" then
        unless info.isUnsafe || info.isPartial do refuse s!"unexpected worker {n}"
      else
        unless info matches .thmInfo _ do refuse s!"unexpected equality {n}"
      continue
    if items.contains n || env.contains n then refuse s!"duplicate {n}"
    if info.isUnsafe || info.isPartial then refuse s!"non-total {n}"
    if info matches .axiomInfo _ then refuse s!"axiom {n}"
    items := items.insert n info
  if mod == `PoolModel && !(skipped.all skip.contains && skipped.length == skip.length) then
    refuse "unexpected generated declarations"
  let fresh ← env.replay items
  for (n,_) in items do
    unless fresh.contains n do refuse s!"skipped {n}"
  return (fresh,items)

private def audit : IO Json := do
  initSearchPath (← findSysroot)
  let base ← importModules #[{module := `Init}] {} (trustLevel := 0)
  let (model,defs) ← recheck base `PoolModel [`Init]
  let (fixed,targets) ← recheck model `PoolTargets [`Init,`PoolModel]
  unless targets.size == goals.length do refuse "unexpected target count"
  let (checked,proofs) ← recheck fixed `PoolProofs [`Init,`PoolTargets]
  let mut rows : Array Json := #[]
  for n in goals do
    let some (.defnInfo p) := targets[target n]? | refuse s!"missing target {n}"
    unless p.levelParams.isEmpty && p.type == mkSort .zero do refuse s!"not a proposition {n}"
    let some (.thmInfo th) := checked.find? (result n) | refuse s!"missing theorem {n}"
    unless proofs.contains (result n) && th.levelParams.isEmpty && th.type == mkConst (target n)
      do refuse s!"wrong theorem type {n}"
    let (_,acc) := ((CollectAxioms.collect (result n)).run checked).run {}
    unless acc.axioms.all (· == `propext) do refuse s!"unexpected axioms {n}: {acc.axioms}"
    rows := rows.push (Json.mkObj [("name",toJson n.toString),
                    ("axioms",toJson (acc.axioms.map toString))])
  return Json.mkObj [("targets",Json.arr rows),("replayedModel",toJson defs.size),
      ("replayedProofs",toJson proofs.size),("generatedExclusions",toJson (skip.map toString))]

def main : IO UInt32 := do
  try
    IO.println (← audit).compress
    return 0
  catch err =>
    IO.eprintln s!"audit: {err}"
    return 2
