import Hilbert
open Hilbert.Models

def showLine (l : Fin 6) : String :=
  let (a, b) := lineEnds l
  s!"line {l}: points {a}, {b}"

def main : IO Unit := do
  IO.println "Hilbert's Foundations of Geometry — Lean 4 mini project"
  IO.println "(all axioms/theorems are checked at compile time: run `lake build`)"
  IO.println ""
  IO.println "Model AG(2,2): 4 points, 6 lines, Playfair holds, no betweenness"
  for l in List.finRange 6 do
    IO.println ("  " ++ showLine l)
  IO.println ""
  IO.println "Parallel classes: {0-1 | 2-3}, {0-2 | 1-3}, {0-3 | 1-2}"
