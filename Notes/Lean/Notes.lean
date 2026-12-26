import Mathlib.NumberTheory.Wilson
import Mathlib.NumberTheory.PrimeCounting
import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Analysis.Analytic.IsolatedZeros
import Mathlib.NumberTheory.Divisors
import Mathlib.Tactic.NormNum

namespace Notes

-- Notes/1 §§5,7. The indicator is zero also at 0 and 1.
def wilson (n : ℕ) : ℕ :=
  if 2 ≤ n ∧ n ∣ (n - 1).factorial + 1 then 1 else 0

theorem wilson_iff (n : ℕ) :
    (2 ≤ n ∧ n ∣ (n - 1).factorial + 1) ↔ n.Prime := by
  by_cases h : 2 ≤ n
  · rw [and_iff_right h, Nat.prime_iff_fac_equiv_neg_one (by omega : n ≠ 1),
        ← ZMod.natCast_zmod_eq_zero_iff_dvd, Nat.cast_add, Nat.cast_one,
        eq_neg_iff_add_eq_zero]
  · exact iff_of_false (fun a => h a.1) (fun a => h a.two_le)

theorem indicator (n : ℕ) : wilson n = if n.Prime then 1 else 0 := by
  simp only [wilson, wilson_iff]

-- Notes/2. Identity theorem on a common preconnected domain.
open Set in
theorem unique_extension {U : Set ℂ} {f g : ℂ → ℂ} {z : ℂ}
    (hf : AnalyticOnNhd ℂ f U) (hg : AnalyticOnNhd ℂ g U)
    (hU : IsPreconnected U) (hz : z ∈ U)
    (h : z ∈ closure ({w | f w = g w} \ {z})) : EqOn f g U :=
  hf.eqOn_of_preconnected_of_mem_closure hg hU hz h

-- Notes/5. Active states only. Writing the symbol read preserves the tape.
structure Config where
  q : Bool
  head : ℤ
  tape : ℤ → Bool

def step (c : Config) : Config :=
  ⟨!c.q, if c.q then c.head - 1 else c.head + 1, c.tape⟩

theorem two_steps (c : Config) : step (step c) = c := by
  obtain ⟨q, h, t⟩ := c
  cases q <;> simp [step]

end Notes
