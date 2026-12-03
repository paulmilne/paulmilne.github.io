/-! Hofstadter's G sequence, G(n) = n − G(G(n − 1)), from *Gödel, Escher, Bach*
    chapter V. The definition calls G on one of its own values, so Lean will
    only accept it with a proof that the inner value is smaller than n. We make
    G return its value together with the bound G(n) ≤ n, and use that bound to
    show the recursion terminates. -/

def G : (n : Nat) → {m : Nat // m ≤ n}
  | 0 => ⟨0, Nat.le_refl 0⟩
  | n + 1 =>
    match G n with
    | ⟨a, ha⟩ =>
      have inner := G a          -- allowed because a ≤ n < n + 1
      ⟨n + 1 - inner.1, Nat.sub_le _ _⟩
termination_by n => n
decreasing_by all_goals omega

/-- The value, forgetting the proof. -/
def g (n : Nat) : Nat := (G n).1

theorem g_le (n : Nat) : g n ≤ n := (G n).2

theorem g_succ (n : Nat) : g (n + 1) = n + 1 - g (g n) := by
  unfold g; rw [G]

#eval (List.range 21).map g   -- [0, 1, 1, 2, 3, 3, 4, 4, 5, 6, 6, 7, 8, 8, 9, 9, 10, 11, 11, 12, 12]

/-- Hofstadter's Q sequence, Q(n) = Q(n − Q(n − 1)) + Q(n − Q(n − 2)), has no
    such bound: nobody has proved that n − Q(n − 1) stays positive. So we can only
    define it with a fuel argument, returning `none` if a lookup would fall
    off the start. -/
def qList : Nat → Option (Array Nat)
  | 0 => some #[0, 1, 1]          -- index 0 unused; Q(1) = Q(2) = 1
  | k + 1 => do
    let a ← qList k
    let n := a.size
    let x := a[n - 1]!
    let y := a[n - 2]!
    if x < n ∧ y < n ∧ 0 < n - x ∧ 0 < n - y then
      some (a.push (a[n - x]! + a[n - y]!))
    else none

#eval (qList 18).map (·.toList.drop 1)   -- Q(1..20)
