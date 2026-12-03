/-! Lawvere's fixed-point theorem (1969): one diagonal argument behind Cantor, Russell,
    Gödel, Turing and Tarski. If every map A → B can be named by some a : A, then every
    map B → B has a fixed point. -/

theorem lawvere {A B : Type} (f : A → A → B) (hf : Function.Surjective f) (g : B → B) :
    ∃ b, g b = b := by
  -- the diagonal: what g does to "a applied to itself"
  obtain ⟨a, ha⟩ := hf (fun x => g (f x x))
  -- a names the diagonal map, so feed a to itself
  exact ⟨f a a, by
    have := congrFun ha a
    simp only at this
    exact this.symm⟩

/-- Read backwards: if some g : B → B has no fixed point, no A can name all maps A → B.
    For B = Bool and g = not, that is Cantor's theorem. -/
theorem cantor' {A : Type} (f : A → A → Bool) : ¬ Function.Surjective f := by
  intro hf
  obtain ⟨b, hb⟩ := lawvere f hf not
  cases b <;> simp at hb

/-- The same with Prop: no type of "names" can list every predicate on itself. -/
theorem no_universal_predicate {A : Type} (f : A → A → Prop) : ¬ Function.Surjective f := by
  intro hf
  obtain ⟨p, hp⟩ := lawvere f hf Not
  have h : p ↔ ¬ p := by rw [hp]
  by_cases hq : p
  · exact (h.mp hq) hq
  · exact hq (h.mpr hq)
