import Lean.Data.Json.Parser

namespace Wse.StrictJson
open Lean Std.Internal.Parsec Std.Internal.Parsec.String

private def consume (expected : Char) : Parser Unit := do
  let actual ← any
  if actual != expected then fail s!"expected '{expected}'"
  ws

mutual
  private partial def value (depth : Nat) : Parser Json := do
    if depth == 0 then fail "JSON nesting depth exceeds 256"
    match ← peek! with
    | '{' =>
      consume '{'
      if (← peek!) == '}' then
        consume '}'
        pure (Json.mkObj [])
      else
        Json.obj <$> members (depth - 1) ∅
    | '[' =>
      consume '['
      if (← peek!) == ']' then
        consume ']'
        pure (.arr #[])
      else
        Json.arr <$> elements (depth - 1) #[]
    | _ => Json.Parser.anyCore

  private partial def members (depth : Nat) (object : Std.TreeMap.Raw String Json compare) :
      Parser (Std.TreeMap.Raw String Json compare) := do
    skipChar '"'
    let key ← Json.Parser.str
    if object.contains key then fail s!"duplicate JSON object key '{key}'"
    ws
    consume ':'
    let next := object.insert key (← value depth)
    if (← peek!) == '}' then
      consume '}'
      pure next
    else
      consume ','
      members depth next

  private partial def elements (depth : Nat) (array : Array Json) : Parser (Array Json) := do
    let next := array.push (← value depth)
    if (← peek!) == ']' then
      consume ']'
      pure next
    else
      consume ','
      elements depth next
end

def parse (input : String) : Except String Json :=
  Parser.run (do
    ws
    let result ← value 256
    eof
    pure result) input

end Wse.StrictJson
