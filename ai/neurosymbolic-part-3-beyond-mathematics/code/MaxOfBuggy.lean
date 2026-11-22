-- A plausible-looking version with a bug: it skips the second element
def maxOf : List Nat → Nat
  | []          => 0
  | [x]         => x
  | x :: _ :: xs => max x (maxOf xs)

#eval maxOf [9, 1, 4]                  -- 9, looks right
#eval maxOf [1, 9, 2]                  -- 2, wrong

example : ∀ y ∈ [1, 9, 2], y ≤ maxOf [1, 9, 2] := by decide
