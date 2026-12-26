import Mathlib.RingTheory.RootsOfUnity.Complex
import Mathlib.Tactic.Ring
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



-- Notes/1 §§1–2: ordered factorizations, including both trivial pairs.
noncomputable def defect (n : ℕ) : ℝ :=
  ∑ p ∈ n.divisorsAntidiagonal, Real.log p.1 * Real.log p.2

theorem defect_zero {n : ℕ} (hn : 2 ≤ n) : defect n = 0 ↔ n.Prime := by
  unfold defect
  rw [Finset.sum_eq_zero_iff_of_nonneg (fun p _ =>
    mul_nonneg (Real.log_natCast_nonneg p.1) (Real.log_natCast_nonneg p.2))]
  constructor
  · intro h
    refine Nat.prime_def.mpr ⟨hn, ?_⟩
    rintro a ⟨b, hab⟩
    have hz : a * b ≠ 0 := by omega
    obtain ⟨ha, hb⟩ := mul_ne_zero_iff.mp hz
    have z : Real.log a * Real.log b = 0 :=
      h (a,b) (Nat.mem_divisorsAntidiagonal.mpr ⟨hab.symm, by omega⟩)
    rcases mul_eq_zero.mp z with za | zb
    · left
      exact_mod_cast Real.eq_one_of_pos_of_log_eq_zero
        (by exact_mod_cast Nat.pos_of_ne_zero ha) za
    · have e : b = 1 := by
        exact_mod_cast Real.eq_one_of_pos_of_log_eq_zero
          (by exact_mod_cast Nat.pos_of_ne_zero hb) zb
      right
      simpa [e] using hab.symm
  · intro hp p h
    have e := (Nat.mem_divisorsAntidiagonal.mp h).1
    rcases hp.eq_one_or_self_of_dvd p.1 ⟨p.2, e.symm⟩ with ha | ha
    · simp [ha]
    · have hb : p.2 = 1 := Nat.eq_of_mul_eq_mul_left hp.pos (by rw [mul_one, ← ha]; exact e.trans ha.symm)
      simp [hb]

theorem defect_wilson {n : ℕ} (h : 2 ≤ n) :
    defect n = 0 ↔ wilson n = 1 := by
  simp [defect_zero h, indicator]

def total (N : ℕ) : ℕ := ∑ n ∈ Finset.range (N + 1), wilson n

theorem count_before (N : ℕ) :
    ∑ n ∈ Finset.range N, wilson n = Nat.primeCounting' N := by
  unfold Nat.primeCounting'
  induction N with
  | zero => simp
  | succ n ih => rw [Finset.sum_range_succ, ih, Nat.count_succ, indicator]

theorem total_eq (N : ℕ) : total N = Nat.primeCounting N :=
  count_before (N + 1)

-- Notes/1 §§8–9. Rank k+1 corresponds to index k in mathlib.
theorem rank (k : ℕ) : total (Nat.nth Nat.Prime k) = k + 1 := by
  rw [total_eq, Nat.primeCounting, Nat.primeCounting', Nat.count_succ,
      if_pos (Nat.prime_nth_prime k)]
  exact congrArg (· + 1) (Nat.primeCounting'_nth_eq k)

theorem first_at_rank (k : ℕ) :
    IsLeast {N : ℕ | 2 ≤ N ∧ total N = k + 1} (Nat.nth Nat.Prime k) := by
  refine ⟨⟨(Nat.prime_nth_prime k).two_le, rank k⟩, ?_⟩
  intro N h
  have eq := h.2
  rw [total_eq] at eq
  by_contra! hlt
  have le := Nat.monotone_primeCounting' (Nat.succ_le_of_lt hlt)
  rw [Nat.primeCounting'_nth_eq] at le
  change Nat.primeCounting' N.succ = k + 1 at eq
  rw [eq] at le
  exact Nat.not_succ_le_self k le

-- Notes/3 T1. A decoder on the image gives injectivity, not reverse dynamics.
theorem code_injective {A B : Type} {E : A → B} {D : B → A}
    (h : Function.LeftInverse D E) : Function.Injective E := h.injective

-- Notes/4. A model of all specified literals agrees at every bit.
theorem unique_bits {N : ℕ} (b : Fin N → Bool) :
    ∃! v : Fin N → Bool, ∀ i, v i = b i :=
  ⟨b, fun _ => rfl, fun _ h => funext h⟩

theorem bit_bound {bytes : ℕ} (h : bytes < 2048) : 8 * bytes ≤ 16376 := by omega

-- Notes/5 B. Explicit halted state is none. Run starts active.
def tick : Option Config → Option Config := Option.map step

theorem always_active (t : ℕ) (c : Config) :
    tick^[t] (some c) = some (step^[t] c) := by
  induction t generalizing c with
  | zero => rfl
  | succ t ih =>
    rw [Function.iterate_succ_apply, Function.iterate_succ_apply]
    exact ih (step c)

theorem never_halts (t : ℕ) (c : Config) : tick^[t] (some c) ≠ none := by
  rw [always_active]
  simp

theorem even_return (n : ℕ) (c : Config) : step^[2 * n] c = c := by
  induction n with
  | zero => rfl
  | succ n ih =>
    rw [Nat.mul_succ, Function.iterate_add_apply]
    change step^[2 * n] (step (step c)) = c
    rw [two_steps, ih]


-- Notes/1 §§4,15. The literal complex exponential projector.
noncomputable def projector (n m : ℕ) : ℂ :=
  (1 / (n : ℂ)) * ∑ j ∈ Finset.range n,
    Complex.exp (2 * Real.pi * Complex.I * j * m / n)

theorem projector_eq (n m : ℕ) (hn : n ≠ 0) :
    projector n m = if n ∣ m then 1 else 0 := by
  let z := Complex.exp (2 * Real.pi * Complex.I / n)
  have hz : IsPrimitiveRoot z n := Complex.isPrimitiveRoot_exp n hn
  have e : projector n m =
      (1 / (n : ℂ)) * ∑ j ∈ Finset.range n, (z ^ m) ^ j := by
    unfold projector
    congr 1
    refine Finset.sum_congr rfl ?_
    intro j _
    unfold z
    rw [← Complex.exp_nat_mul, ← Complex.exp_nat_mul]
    congr 1
    ring
  rw [e]
  split_ifs with h
  · have nz : (n : ℂ) ≠ 0 := by exact_mod_cast hn
    rw [(hz.pow_eq_one_iff_dvd m).mpr h]
    simp [nz]
  · have ne : z ^ m ≠ 1 := mt (hz.pow_eq_one_iff_dvd m).mp h
    have pow : (z ^ m) ^ n = 1 := by
      rw [← pow_mul, Nat.mul_comm, pow_mul, hz.pow_eq_one, one_pow]
    have s : ∑ j ∈ Finset.range n, (z ^ m) ^ j = 0 := by
      refine eq_zero_of_ne_zero_of_mul_left_eq_zero (sub_ne_zero_of_ne ne.symm) ?_
      rw [mul_neg_geom_sum, pow, sub_self]
    rw [s, mul_zero]

theorem exponential_prime (n : ℕ) (hn : 2 ≤ n) :
    projector n ((n - 1).factorial + 1) = if n.Prime then 1 else 0 := by
  rw [projector_eq n _ (by omega)]
  have w := wilson_iff n
  rw [and_iff_right hn] at w
  simp only [w]

noncomputable def exponentialCount (N : ℕ) : ℂ :=
  ∑ n ∈ Finset.range (N + 1),
    if 2 ≤ n then projector n ((n - 1).factorial + 1) else 0

theorem exponential_count (N : ℕ) :
    exponentialCount N = (Nat.primeCounting N : ℂ) := by
  rw [← total_eq, total, Nat.cast_sum]
  refine Finset.sum_congr rfl ?_
  intro n _
  by_cases h : 2 ≤ n
  · by_cases hp : n.Prime <;> simp [h, exponential_prime n h, indicator, hp]
  · simp [h, wilson]

theorem exponential_first (k : ℕ) :
    IsLeast {N : ℕ | 2 ≤ N ∧ exponentialCount N = ((k + 1 : ℕ) : ℂ)}
      (Nat.nth Nat.Prime k) := by
  simpa only [exponential_count, Nat.cast_inj, total_eq] using first_at_rank k


-- Notes/1 §1. Quantify over logs of positive naturals.
theorem log_atom {n : ℕ} (hn : 2 ≤ n) :
    n.Prime ↔ ∀ a b : ℕ, 0 < a → 0 < b →
      Real.log a + Real.log b = Real.log n → Real.log a * Real.log b = 0 := by
  rw [← defect_zero hn]
  unfold defect
  rw [Finset.sum_eq_zero_iff_of_nonneg (fun p _ =>
    mul_nonneg (Real.log_natCast_nonneg p.1) (Real.log_natCast_nonneg p.2))]
  constructor
  · intro h a b ha hb e
    have A : (0 : ℝ) < a := by exact_mod_cast ha
    have B : (0 : ℝ) < b := by exact_mod_cast hb
    have N : (0 : ℝ) < n := by exact_mod_cast (show 0 < n by omega)
    rw [← Real.log_mul A.ne' B.ne'] at e
    have ab : a * b = n := by exact_mod_cast Real.log_injOn_pos (mul_pos A B) N e
    exact h (a,b) (Nat.mem_divisorsAntidiagonal.mpr ⟨ab, by omega⟩)
  · intro h p hp
    obtain ⟨ha, hb⟩ := Nat.ne_zero_of_mem_divisorsAntidiagonal hp
    apply h p.1 p.2 (Nat.pos_of_ne_zero ha) (Nat.pos_of_ne_zero hb)
    have A : (p.1 : ℝ) ≠ 0 := by exact_mod_cast ha
    have B : (p.2 : ℝ) ≠ 0 := by exact_mod_cast hb
    rw [← Real.log_mul A B,
      ← Nat.cast_mul, (Nat.mem_divisorsAntidiagonal.mp hp).1]

end Notes

#print axioms Notes.wilson_iff
#print axioms Notes.indicator
#print axioms Notes.unique_extension
#print axioms Notes.two_steps
#print axioms Notes.defect_zero
#print axioms Notes.defect_wilson
#print axioms Notes.count_before
#print axioms Notes.total_eq
#print axioms Notes.rank
#print axioms Notes.first_at_rank
#print axioms Notes.code_injective
#print axioms Notes.unique_bits
#print axioms Notes.bit_bound
#print axioms Notes.always_active
#print axioms Notes.never_halts
#print axioms Notes.even_return
#print axioms Notes.projector_eq
#print axioms Notes.exponential_prime
#print axioms Notes.exponential_count
#print axioms Notes.exponential_first
#print axioms Notes.log_atom
