/-! BlooP, FlooP and the diagonal argument (GEB chapter XIII), in Lean. -/

/-- Hofstadter's diagonal: given any list of functions `f 0, f 1, f 2, ...`,
    `bluediag n = f n n + 1` differs from every function on the list. -/
def bluediag (f : Nat → Nat → Nat) (n : Nat) : Nat := f n n + 1

theorem bluediag_new (f : Nat → Nat → Nat) (i : Nat) : bluediag f ≠ f i := by
  intro h
  have := congrFun h i
  simp [bluediag] at this

/-- Cantor's version: no list of yes/no functions contains them all. -/
theorem cantor (f : Nat → Nat → Bool) : ∃ g : Nat → Bool, ∀ i, g ≠ f i :=
  ⟨fun n => !f n n, fun i h => by
    have := congrFun h i
    cases hfi : f i i <;> simp [hfi] at this⟩

/-- A BlooP-style function: one loop, bounded in advance by n. -/
def factorial : Nat → Nat
  | 0 => 1
  | n + 1 => (n + 1) * factorial n

/-- Ackermann's function. Lean accepts it, because each call decreases the pair
    (m, n) in the lexicographic order, but it is not primitive recursive: no
    BlooP program computes it. -/
def ack : Nat → Nat → Nat
  | 0, n => n + 1
  | m + 1, 0 => ack m 1
  | m + 1, n + 1 => ack m (ack (m + 1) n)
termination_by m n => (m, n)

#eval [ack 1 3, ack 2 3, ack 3 3]   -- [5, 9, 61]

/-- A FlooP-style function: an unbounded loop. Lean will run it, but only as a
    `partial def`, about which it proves nothing: nobody knows whether it stops
    for every starting value. -/
partial def wondrousSteps (n : Nat) (steps : Nat := 0) : Nat :=
  if n ≤ 1 then steps
  else if n % 2 = 0 then wondrousSteps (n / 2) (steps + 1)
  else wondrousSteps (3 * n + 1) (steps + 1)

#eval wondrousSteps 27   -- 111
