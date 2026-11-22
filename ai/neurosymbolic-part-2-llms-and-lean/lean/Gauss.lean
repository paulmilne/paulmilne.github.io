-- The sum 0 + 1 + ... + n, defined by recursion
def sumTo : Nat → Nat
  | 0     => 0
  | n + 1 => sumTo n + (n + 1)

-- Gauss's formula, written without division
theorem gauss (n : Nat) : 2 * sumTo n = n * (n + 1) := by
  induction n with
  | zero => rfl
  | succ k ih =>
    simp only [sumTo, Nat.mul_add, Nat.add_mul, ih]
    omega

#eval sumTo 100
#print axioms gauss
