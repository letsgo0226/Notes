# PUTM ST–Omega reference and compression result

| Capability | PUTM_ST_Omega.sh | PUTM_ST_Omega_compact.sh |
| --- | --- | --- |
| Finite universal TM transition simulation | yes | yes |
| Binary add/subtract/multiply/divide/remainder | finite magnitude tables, signed I/O adapter | not included |
| Reversible integer/byte encoding | yes, two codecs | yes, sentinel image |
| s-m-n and constructive Kleene fixed point | yes | yes |
| Blank-tape machine-image self-reconstruction | yes | yes |
| Byte-exact no-argument shell self-reconstruction | yes | yes |
| One physical line / bytes including terminal LF | 5,568 | 2,039 |

Both are POSIX shell launchers for isolated Python 3, using only its standard
library, no network or installer. Sizes count every byte of the respective
launcher; the Python runtime is not counted. The reference has no separate
runtime project files; only regenerating it needs the adjacent sources.
Division rounds toward zero; the remainder has the dividend's sign (or is
zero). The signed adapter chooses operations based on input signs and writes
the sign on output; all magnitude arithmetic is finite table replay. The
compact artifact omits arithmetic rather than importing a hidden module or
claiming its bytes do not count. Its input contract is canonical program
indices and well-formed, trusted local model data. Neither variant is an
untrusted-code sandbox. Full integration under 2 KiB is not demonstrated,
and no lower bound is claimed.

The language interpreter and tape interpreter are distinct. The former
establishes the explicit indexing and constructive fixed point; the latter
executes arbitrary deterministic finite tables with variable state numbers.
Any ordinary deterministic single-tape machine is represented directly by
choosing k=1 and consistent blank, symbols and moves. The finite-budget
runner supplies prefixes of the same ideal computation, not a halting oracle.

From this directory:
```sh
sha256sum -c SHA256-PUTM-ST08-B.txt
sha256sum -c SHA256-PUTM-ST08-C.txt
sha256sum -c SHA256-PUTM-ST09.txt
sha256sum -c SHA256-PUTM-ST10.txt
sha256sum -c SHA256-PUTM-ST-Omega.txt
env -i PATH=/usr/bin:/bin LC_ALL=C timeout -k 2s 25s sh verify_putm_omega_all.sh
sh PUTM_ST_Omega.sh calc div -101 10
sh PUTM_ST_Omega.sh | cmp - PUTM_ST_Omega.sh
```

SHA-256 is an integrity check, not provenance or correctness by itself.
Verifier source, negative cases, seed and console evidence are provided.
Two historical checks from the ST08 baseline were replayed without edits.

## Scheduler audit: deliberately not integrated

A real scheduled main-branch [cosmic-love-tm run 48646698899](https://github.com/letsgo0226/Notes/actions/runs/48646698899)
succeeded, but its job list contains the legacy steps, not a PUTM or GAI
task. Main checked at 69aeca13d0e448f9eca348f5103aaea073ce605c. Draft #55
at 10c568306b359d4bf784416347cf57bd9c468178 contains GAI–UMMS verifier and
canonical research workflow candidates; the candidate is not the production
default-branch scheduler, nor a generic task intake. Safe activation and
cross-run state persistence for PUTM are not established. Nothing in
workflows, schedulers, permissions or the default branch is changed.
