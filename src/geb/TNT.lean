/-! Hofstadter's Typographical Number Theory (GEB chapter VIII) rests on five
    axioms about zero, successor, addition and multiplication. Here are the same
    definitions as a Lean type, and the difference between proving each
    instance of 0 + n = n and proving the general statement. -/

/-- Numbers built from 0 and S, as in TNT: 0, S0, SS0, ... -/
inductive N
  | zero : N
  | S : N → N
  deriving DecidableEq, Repr

open N

/-- Addition, defined by TNT's axioms 2 and 3:
    (a + 0) = a,   (a + Sb) = S(a + b). -/
def add : N → N → N
  | a, zero => a
  | a, S b => S (add a b)

/-- Multiplication, by axioms 4 and 5:
    (a · 0) = 0,   (a · Sb) = ((a · b) + a). -/
def mul : N → N → N
  | _, zero => zero
  | a, S b => add (mul a b) a

instance : Add N := ⟨add⟩
instance : Mul N := ⟨mul⟩

/-- Axiom 1: zero is not a successor. Lean gets this from the shape of the type. -/
theorem axiom1 (a : N) : S a ≠ zero := by intro h; cases h

/-- 1 + 1 = 2, i.e. (S0 + S0) = SS0: true by computation, like the five-line TNT derivation. -/
example : S zero + S zero = S (S zero) := rfl

/-- 2 · 2 = 4. -/
example : S (S zero) * S (S zero) = S (S (S (S zero))) := rfl

/-- a + 0 = a holds for every a by the definition alone: axiom 2 is the definition. -/
theorem add_zero (a : N) : a + zero = a := rfl

/-- Each instance of 0 + n = n is also true by computation ... -/
example : zero + zero = zero := rfl
example : zero + S zero = S zero := rfl
example : zero + S (S (S zero)) = S (S (S zero)) := rfl

/-- ... but the general statement is not: `rfl` fails, because addition
    recurses on its second argument and `n` is unknown. It needs induction. -/
theorem zero_add (n : N) : zero + n = n := by
  induction n with
  | zero => rfl
  | S n ih => show S (zero + n) = S n; rw [ih]

-- Uncommenting this line gives an error: the instances do not add up to the theorem.
-- theorem zero_add' (n : N) : zero + n = n := rfl
