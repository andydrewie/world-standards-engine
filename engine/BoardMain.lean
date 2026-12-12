import Wse.BoardEvidence
import Wse.StrictJson
import Wse.Wire

open Lean Wse
namespace Wse.Board

private def fields (v : Json) (keys : List String) : Except String Unit := do
  if (← v.getObj?).size != keys.length then throw "Unexpected evidence fields"
  for key in keys do
    let _ ← v.getObjVal? key

private def readBinding (v : Json) : Except String Binding := do
  pure ⟨← Wire.textField v "entity", ← Wire.textField v "site",
        ← Wire.textField v "period", ← Wire.textField v "scope"⟩

private def readEvent (v : Json) : Except String Event := do
  fields v ["entity", "site", "period", "scope", "recorded", "state"]
  let subject ← readBinding v
  let recorded ← Wire.validateDate (← Wire.textField v "recorded")
  let state ← Wire.textField v "state"
  let claim ← if state == "withdrawn" then pure none else some <$> Wire.parseTruth state
  pure { subject, recorded, claim }

private def readGroup (v : Json) : Except String Group := do
  fields v ["id", "entity", "site", "period", "scope", "records"]
  let id ← Wire.textField v "id"
  let expected ← readBinding v
  let records ← (← Wire.listField v "records").mapM readEvent
  pure { id, expected, records }

private def readVote : String → Except String Vote
  | "none" => pure .none
  | "conditional" => pure .conditional
  | "approved" => pure .approved
  | "declined" => pure .declined
  | "deferred" => pure .deferred
  | _ => throw "Unknown decision state"

private def stateText : Truth → String
  | .yes => "yes"
  | .no => "no"
  | .unknown => "unknown"
  | .conflict => "conflict"

private def writeGroup (cutoff : String) (g : Group) : Json :=
  let f := assess cutoff g
  Json.mkObj [("id", .str g.id), ("state", .str (stateText f.state)), ("fit", .str f.fit)]

def run (v : Json) : Except String Json := do
  fields v ["cutoff", "groups", "decision"]
  let cutoff ← Wire.validateDate (← Wire.textField v "cutoff")
  let groups ← (← Wire.listField v "groups").mapM readGroup
  let _ ← Wire.unique "Evidence group IDs" (groups.map (·.id))
  let vote ← readVote (← Wire.textField v "decision")
  pure <| Json.mkObj [("groups", .arr (groups.map (writeGroup cutoff)).toArray),
                      ("executionAuthorized", .bool (simulatedPermission vote))]

end Wse.Board

def main : IO UInt32 := do
  let text ← (← IO.getStdin).readToEnd
  match StrictJson.parse text >>= Board.run with
  | .ok output => IO.println output.compress; pure 0
  | .error message => IO.eprintln s!"error: {message}"; pure 2
