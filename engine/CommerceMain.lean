import Wse.Commerce
open Wse.Commerce

private def yn : String → Option Bool
  | "1" => some true
  | "0" => some false
  | _ => none

private def bit (v : Bool) : String := if v then "1" else "0"

private def optionalNat : String → Option (Option Nat)
  | "-" => some none
  | s => s.toNat?.map some

private def routeName : Route → String
  | .human => "human-review"
  | .reassess => "reassess"
  | .hold => "hold-proposal"
  | .seek => "seek-evidence"

private def oldRoute : String → Option (Option Route)
  | "-" => some none
  | "human-review" => some (some .human)
  | "reassess" => some (some .reassess)
  | "hold-proposal" => some (some .hold)
  | "seek-evidence" => some (some .seek)
  | _ => none

private def name : Finding → String
  | .supported => "supported"
  | .missing => "open"
  | .conflict => "conflict"
  | .block => "block"
  | .outside => "outside"

private def finding : Char → Option Finding
  | 'y' => some .supported
  | 'u' => some .missing
  | 'x' => some .conflict
  | 'b' => some .block
  | 'o' => some .outside
  | _ => none

private def currency : CurrencyOfRecord → String
  | .futureKnowledge => "later"
  | .withdrawn => "withdrawn"
  | .notEffective => "not-effective"
  | .expired => "expired"
  | .current => "current"

private def one (s : String) : Option String := do
  match s.splitOn "." with
  | ["r", hist, gain, prev, codes] =>
    let xs ← codes.toList.mapM finding
    let a := decide (← yn hist) xs (← gain.toNat?) (← oldRoute prev)
    return routeName a.instruction ++ "/" ++ bit a.approves ++ bit a.authorizes ++
      bit a.executes ++ bit a.publishes
  | ["w", e, k, f, l, observed, w] =>
    return currency (window (← e.toNat?) (← k.toNat?) (← f.toNat?) (← l.toNat?)
      (← observed.toNat?) (← optionalNat w))
  | ["v", p, n, c, d, i] =>
    return name (reconcile (← yn p) (← yn n) (← yn c) (← yn d) (← yn i))
  | ["m", cash, k, floor, a, ready] =>
    return name (reserve (← optionalNat cash) (← k.toNat?) (← floor.toNat?)
      (← a.toNat?) (← yn ready))
  | ["d", req, forbid] =>
    return name (directives (← yn req) (← yn forbid))
  | ["b", scope, basis, valid, old, fresh] =>
    let [before] := old.toList | none
    let [after] := fresh.toList | none
    return bit (unchanged (← yn scope) (← yn basis) (← yn valid)
      (← finding before) (← finding after))
  | _ => none

def main (args : List String) : IO UInt32 := do
  if args.isEmpty || args.length > 2048 then return 2
  match args.mapM one with
  | some rows =>
    for row in rows do IO.println row
    return 0
  | none =>
    IO.eprintln "unrecognized commerce primitive"
    return 2
