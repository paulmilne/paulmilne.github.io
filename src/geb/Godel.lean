/-! Gödel numbering for TNT strings, in the style of *Gödel, Escher, Bach*:
    every symbol gets a three-digit "codon", and a string's number is its codons
    written one after another, so `0=0` becomes 666,111,666. We prove that the
    coding loses nothing: decoding the number of any string gives the string back. -/

inductive Sym
  | zero | S | eq | plus | times | lp | rp | lt | gt | lb | rb
  | a | prime | and | or | imp | not | ex | all | colon
  deriving DecidableEq, Repr

open Sym

/-- The codons. `0` is 666 and `=` is 111, as in GEB; the others are our own choice. -/
def code : Sym → Nat
  | .zero => 666 | .S => 123 | .eq => 111 | .plus => 112 | .times => 236
  | .lp => 362 | .rp => 323 | .lt => 212 | .gt => 213 | .lb => 312 | .rb => 313
  | .a => 262 | .prime => 163 | .and => 161 | .or => 616 | .imp => 633
  | .not => 223 | .ex => 333 | .all => 626 | .colon => 636

def decodeSym : Nat → Option Sym
  | 666 => some .zero | 123 => some .S | 111 => some .eq | 112 => some .plus | 236 => some .times
  | 362 => some .lp | 323 => some .rp | 212 => some .lt | 213 => some .gt | 312 => some .lb | 313 => some .rb
  | 262 => some .a | 163 => some .prime | 161 => some .and | 616 => some .or | 633 => some .imp
  | 223 => some .not | 333 => some .ex | 626 => some .all | 636 => some .colon
  | _ => none

theorem decodeSym_code (s : Sym) : decodeSym (code s) = some s := by cases s <;> rfl

theorem code_range (s : Sym) : 100 ≤ code s ∧ code s < 1000 := by cases s <;> simp [code]

/-- Encode with the last symbol in the lowest three digits. -/
def encRev : List Sym → Nat
  | [] => 0
  | s :: r => encRev r * 1000 + code s

/-- Peel off three digits at a time. Terminates because n / 1000 < n when n > 0. -/
def decodeRev (n : Nat) : Option (List Sym) :=
  if n = 0 then some [] else
    match decodeSym (n % 1000), decodeRev (n / 1000) with
    | some s, some r => some (s :: r)
    | _, _ => none
termination_by n
decreasing_by omega

theorem decodeRev_encRev (l : List Sym) : decodeRev (encRev l) = some l := by
  induction l with
  | nil => simp [encRev, decodeRev]
  | cons s r ih =>
    have hc := code_range s
    have h1 : (encRev r * 1000 + code s) % 1000 = code s := by omega
    have h2 : (encRev r * 1000 + code s) / 1000 = encRev r := by omega
    rw [decodeRev, if_neg (by simp [encRev]; omega)]
    simp only [encRev, h1, h2, decodeSym_code, ih]

/-- The Gödel number of a string: its codons in reading order. -/
def godel (l : List Sym) : Nat := encRev l.reverse

def ungodel (n : Nat) : Option (List Sym) := (decodeRev n).map List.reverse

theorem ungodel_godel (l : List Sym) : ungodel (godel l) = some l := by
  simp [ungodel, godel, decodeRev_encRev]

#eval godel [zero, eq, zero]                 -- 666111666
#eval godel [.not, .ex, .a, .colon, .lp, .a, .times, .a, .rp, .eq, .S, .S, .zero]   -- ~∃a:(a·a)=SS0
#eval ungodel 123666111123666                -- S0=S0
