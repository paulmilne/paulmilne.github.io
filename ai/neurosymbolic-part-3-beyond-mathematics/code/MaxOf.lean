-- The program: the largest element of a list (0 for the empty list)
def maxOf : List Nat → Nat
  | []      => 0
  | x :: xs => max x (maxOf xs)

-- The specification, part 1: nothing in the list is bigger than the answer
theorem maxOf_ge (xs : List Nat) : ∀ y ∈ xs, y ≤ maxOf xs := by
  induction xs with
  | nil => intro y h; cases h
  | cons x xs ih =>
    intro y h
    simp only [maxOf]
    cases h with
    | head => exact Nat.le_max_left _ _
    | tail _ h' => exact Nat.le_trans (ih y h') (Nat.le_max_right x (maxOf xs))

-- The specification, part 2: for a non-empty list the answer is one of its elements
theorem maxOf_mem (xs : List Nat) (h : xs ≠ []) : maxOf xs ∈ xs := by
  induction xs with
  | nil => contradiction
  | cons x xs ih =>
    simp only [maxOf]
    cases xs with
    | nil => simp [maxOf]
    | cons y ys =>
      have ih' := ih (by simp)
      by_cases hx : x ≤ maxOf (y :: ys)
      · rw [Nat.max_eq_right hx]; exact List.mem_cons_of_mem x ih'
      · rw [Nat.max_eq_left (by omega)]; exact List.mem_cons_self

#eval maxOf [3, 1, 4, 1, 5, 9, 2, 6]
