def IsPrime (p : Nat) : Prop := 2 ≤ p ∧ ∀ d, d ∣ p → d = 1 ∨ d = p

-- Round 1: "every natural number greater than 1 has a prime factor"
def r1_faithful : Prop := ∀ n, 1 < n → ∃ p, IsPrime p ∧ p ∣ n
def r1_too_strong : Prop := ∀ n, ∃ p, IsPrime p ∧ p ∣ n
def r1_vacuous : Prop := ∀ n, 1 < n → ∃ p, p ∣ n ∧ ∀ d, d ∣ p → d = 1 ∨ d = p

-- The faulty version is proved in two lines: 1 divides everything, and 1 has no divisors but itself
theorem r1_vacuous_holds : r1_vacuous := by
  intro n _
  exact ⟨1, Nat.one_dvd n, fun d h => Or.inl (Nat.dvd_one.mp h)⟩

-- The too-strong version is false: 1 has no prime factor
theorem r1_too_strong_false : ¬ r1_too_strong := by
  intro h
  obtain ⟨p, ⟨hp2, _⟩, hdvd⟩ := h 1
  have := Nat.le_of_dvd (by decide) hdvd
  omega

-- Round 2: "if n squared is even then n is even"
def r2_faithful : Prop := ∀ n : Nat, 2 ∣ n * n → 2 ∣ n
def r2_converse : Prop := ∀ n : Nat, 2 ∣ n → 2 ∣ n * n
def r2_exists : Prop := ∃ n : Nat, 2 ∣ n * n → 2 ∣ n

theorem r2_converse_holds : r2_converse := fun n ⟨k, hk⟩ => ⟨k * n, by rw [hk, Nat.mul_assoc]⟩
theorem r2_exists_holds : r2_exists := ⟨0, fun _ => ⟨0, rfl⟩⟩
theorem r2_faithful_holds : r2_faithful := by
  intro n h
  rcases Nat.mod_two_eq_zero_or_one n with h0 | h1
  · exact Nat.dvd_of_mod_eq_zero h0
  · exfalso
    have : n * n % 2 = 1 := by rw [Nat.mul_mod, h1]
    have := Nat.mod_eq_zero_of_dvd h
    omega

-- Round 3: "a positive whole number divided by itself is 1"
def r3_faithful : Prop := ∀ n : Nat, 0 < n → n / n = 1
def r3_no_guard : Prop := ∀ n : Nat, n / n = 1
def r3_weaker : Prop := ∀ n : Nat, n / n ≤ 1

theorem r3_no_guard_false : ¬ r3_no_guard := fun h => absurd (h 0) (by decide)
theorem r3_faithful_holds : r3_faithful := fun _ h => Nat.div_self h
theorem r3_weaker_holds : r3_weaker := by
  intro n
  rcases Nat.eq_zero_or_pos n with h | h
  · simp [h]
  · rw [Nat.div_self h]; exact Nat.le_refl 1

#eval (0 : Nat) / 0   -- Lean defines division by zero to be 0
