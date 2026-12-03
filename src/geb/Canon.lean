/-! Canon transformations from Bach's *Musical Offering* (GEB, Introduction and
    "Crab Canon"), on a melody written as one pitch per beat, in semitones. -/

/-- Retrograde: play the melody backwards (the crab). -/
def retro (m : List Int) : List Int := m.reverse

/-- Inversion about a pivot pitch p: every interval up becomes the same interval down. -/
def inv (p : Int) (m : List Int) : List Int := m.map (fun x => 2 * p - x)

/-- Transposition by k semitones. -/
def transp (k : Int) (m : List Int) : List Int := m.map (· + k)

theorem retro_retro (m : List Int) : retro (retro m) = m := by simp [retro]

theorem inv_inv (p : Int) (m : List Int) : inv p (inv p m) = m := by
  simp [inv, List.map_map, Function.comp_def]; induction m <;> simp_all; omega

theorem retro_inv (p : Int) (m : List Int) : retro (inv p m) = inv p (retro m) := by
  simp [retro, inv, List.map_reverse]

/-- Transposing up a whole tone six times is transposing up an octave:
    the Endlessly Rising Canon comes back to its start, twelve semitones higher. -/
theorem six_tones (m : List Int) :
    (transp 2 ∘ transp 2 ∘ transp 2 ∘ transp 2 ∘ transp 2 ∘ transp 2) m = transp 12 m := by
  simp [transp, List.map_map, Function.comp_def]; induction m <;> simp_all; omega

/-- The opening of Frederick the Great's theme, as semitones above middle C. -/
def royal : List Int := [0, 3, 7, 8, -1, 7, 6, 5, 4, 3, 2, 1, 0, -1, -5, 0, 5, 3, 2, 0]

#eval retro royal              -- what the second voice of the Crab Canon plays
#eval inv 0 royal
