namespace Wse.Treasury

-- treasury-handoff/1. The caller supplies the dated assessment's flags.
-- A handoff identifies the next review step. There is no grant of authority.
def handoff (historical blocked incomplete : Bool) : String :=
  if historical then "reassess"
  else if blocked then "hold-proposal"
  else if incomplete then "seek-evidence"
  else "human-review"

end Wse.Treasury
