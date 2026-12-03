/-! Post's theorem as an algorithm: if a set S is listed by `f` and its
    complement by `g`, membership of `n` is decided by running the two lists
    side by side until `n` turns up in one of them. -/

/-- Look at the first `k` entries of both lists. `some true`: found in `f`;
    `some false`: found in `g`; `none`: not seen yet. -/
def race (f g : Nat → Nat) (n : Nat) : Nat → Option Bool
  | 0 => none
  | k + 1 =>
    match race f g n k with
    | some b => some b
    | none => if f k = n then some true else if g k = n then some false else none

/-- A `true` answer is always backed by an entry of `f`. -/
theorem race_true {f g : Nat → Nat} {n : Nat} :
    ∀ k, race f g n k = some true → ∃ i, f i = n := by
  intro k
  induction k with
  | zero => simp [race]
  | succ k ih =>
    intro h
    simp only [race] at h
    split at h
    · next b hb => cases b with
      | true => exact ih hb
      | false => simp at h
    · split at h
      · next hk => exact ⟨k, hk⟩
      · split at h <;> simp at h

/-- A `false` answer is always backed by an entry of `g`. -/
theorem race_false {f g : Nat → Nat} {n : Nat} :
    ∀ k, race f g n k = some false → ∃ j, g j = n := by
  intro k
  induction k with
  | zero => simp [race]
  | succ k ih =>
    intro h
    simp only [race] at h
    split at h
    · next b hb => cases b with
      | true => simp at h
      | false => exact ih hb
    · split at h
      · simp at h
      · split at h
        · next hk => exact ⟨k, hk⟩
        · simp at h

/-- Once an answer appears it stays. -/
theorem race_mono {f g : Nat → Nat} {n : Nat} {b : Bool} :
    ∀ k, race f g n k = some b → race f g n (k + 1) = some b := by
  intro k h; simp [race, h]

/-- The race finishes by the time the index of `n` in either list is reached. -/
theorem race_halts {f g : Nat → Nat} {n : Nat} (i : Nat) (hi : f i = n ∨ g i = n) :
    race f g n (i + 1) ≠ none := by
  simp only [race]
  split
  · simp
  · rcases hi with h | h
    · simp [h]
    · by_cases h' : f i = n <;> simp [h, h']

/-- If the two lists never share an entry (S and its complement), the answer
    is right: `true` exactly when `n` is in the list for S. -/
theorem race_correct {f g : Nat → Nat} (disj : ∀ i j, f i ≠ g j) {n k : Nat}
    (h : race f g n k = some b) : (b = true ↔ ∃ i, f i = n) := by
  cases b with
  | true => exact ⟨fun _ => race_true k h, fun _ => rfl⟩
  | false =>
    constructor
    · intro h'; cases h'
    · rintro ⟨i, hi⟩
      obtain ⟨j, hj⟩ := race_false k h
      exact absurd (hi.trans hj.symm) (disj i j)

-- An example: even numbers and odd numbers, each listed by a formula.
#eval race (fun k => 2 * k) (fun k => 2 * k + 1) 7 10   -- some false: 7 is odd
#eval race (fun k => 2 * k) (fun k => 2 * k + 1) 8 10   -- some true: 8 is even
