# BSR2 Cryptanalysis

Release: `0.5.0-alpha` (BSR2 Alpha 4)
Analysis date: 2026-12-03

This is an internal first-pass analysis by the Brisart Research Archive. It is **not** independent cryptanalysis, a proof, or a review by anyone outside the project. It records what was measured, what was found, and what is still unknown, so that later work starts from evidence instead of assumptions. Construction details are in [`DESIGN.md`](DESIGN.md) and byte layouts in [`FORMATS.md`](FORMATS.md).

This document replaces the earlier first-pass analysis, which was never part of this folder. Two of that document's statements did not match the source: an envelope `signature` field that does not exist, and a legacy KDF iteration count "recorded and validated on read" when the legacy KDF has no header (see the 0.4.0 changelog). Nothing from it is carried over here unless it was measured again.

---

## 1. Summary

| # | Subject | Result | Severity |
|---|---|---|---|
| 1 | BSR2-P1024 is not a permutation | Distinct inputs with identical 32-round outputs, constructed from the structure and verified. Two such pairs differ only in the 512-bit rate. | **High** for the primitive; no attack on any mode shown |
| 2 | Diffusion of BSR2-P1024 | Every output bit depends on every input bit after 3 rounds; 2 rounds are not enough. 32 rounds are used. | Informational |
| 3 | BSR2-S64 output statistics | Avalanche and keystream balance are consistent with random-function expectations within sampling error. These tests detected no defect. | No defect found by these tests |
| 4 | Sealed v3, BSR-STREAM-1, BSR2-MHF-1, archive | Structural review only. Each reduces to BSR2-S64 behaving as a PRF and collision-resistant MAC, which is not established. | Unanalysed |

Finding 1 changes what the rest of the project may assume. DESIGN.md calls BSR2-P1024 a permutation, and the 2^256 generic sponge bound quoted for BSR2-S64 is stated for an ideal permutation. Neither holds for this function as written.

**Security status.** BSR2 is experimental. BSR2-P1024 must not be treated as a cryptographic permutation in its current form, and no security level is claimed for BSR2-S64 or any construction that depends on it. The statistical results in §4 and §5 are diagnostic measurements, not evidence of cryptographic security. No practical attack on the higher-level constructions has been demonstrated.

---

## 2. Scope and Method

**Code analysed.** The `Official/` tree of 0.5.0-alpha. Measurements were taken on the files below:

| File | SHA-256 as measured | SHA-256 as shipped |
|---|---|---|
| `brisart_security/primitives.py` | `2cf31da17eba4f95f89b1011d74278a256ac59b4928d8d1de91e49b60857e64f` | `3322e76b3d1846968fefbd60429cb0a3453d9b3216c801c439f354a00999b428` |
| `brisart_security/sponge.py` | `02086d50b56193754b3498e924698557e0f07dc48d399cbad2e2d396026d25e6` | `ec6184066bfde96219e6997f255ebfc885c74b96d57592860801bf8824ce7f07` |
| `brisart_security/kdf.py` | `91f5d660b0e1735644db9f389c3ff6949b32152011b66445ee36d896ab3cc0cb` | unchanged |

`primitives.py` and `sponge.py` changed after measurement, in their "Known limitations" header comments only: both now state Finding 1. No executable line changed. Finding 1 and the §3.2 counts were then re-run on 2026-12-03 against the shipped files (`3322e7…`, `ec6184…`) and reproduce exactly. §4 and §5 were measured on the earlier files and were not re-run; the header-only edits do not affect them.

**Environment.** CPython 3.12, Linux. The unit suite passed in the measured tree (235 tests, `OK`) before any measurement. Nothing was run on Windows.

**Method.** Every result calls the library's own functions (`permute`, `permute_unchecked`, `_permute_loop`, `hash64`, `mac64`, `keystream64`). The only re-implementation is the 16-bit model in §3.2, which is checked against the real function in §3.3. Random inputs come from Python's `random.Random` with the seed given in each section, so every number can be reproduced.

**What a statistical pass means.** The tests in §4 and §5 can show a defect. Passing them shows only that this set of tests found none.

---

## 3. Finding 1: BSR2-P1024 Is Not a Permutation

### 3.1 Result

The round function contains a layer that is not one-to-one. Two different 1024-bit states can enter a round and leave it equal, and from then on every later round treats them identically. So the full 32-round function has collisions, and they can be written down without any search:

```text
a = [RC0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, RIC]
b = [RC0, M, 0, M, 0, M, 0, M, 0, 0, 0, 0, 0, 0, 0, RIC]

RC0 = ROUND_CONSTANTS[0] = 0xBA81F15F03820BA8
RIC = ROUND_INDEX_CONSTANT = 0x891D739BBC157BB0
M   = 0xFFFFFFFFFFFFFFFF

permute(a) == permute(b)       (every round count from 1 to 32)
```

`a` and `b` differ in words 1, 3, 5, and 7 only. Those words are inside the BSR2-S64 rate (words 0–7), so the capacity words are identical. Appendix A reproduces this in a few lines, and both the compiled form and `_permute_loop` give the same result.

### 3.2 Why it happens

Round 0 XORs `RC0` into word 0 and `RIC` into word 15, so `a` becomes the all-zero state and `b` becomes zero with words 1, 3, 5, and 7 all ones. The three ARX layers turn `b` into the all-ones state and leave `a` at zero. The word permutation keeps both states as they are. The nonlinear layer then computes, for each word,

```text
m_i = (t[i+1] & t[i+2]) ^ (~t[i+3] & t[i+5])
s_i = (t[i] ^ rotl(m_i, k_i)) + lane_constant_i
```

For all zeros, every `m_i` is 0 and `t[i] ^ m_i` is 0. For all ones, every `m_i` is all ones and `t[i] ^ m_i` is again 0. Both states leave the layer equal.

The layer looks like Keccak's χ, but it is a different Boolean map: 16 words with taps at offsets 1, 2, 3, and 5. Its looking like χ says nothing about whether it is invertible, and the enumeration below shows it is not. When every word is either all zeros or all ones, the rotations have no effect and the layer reduces to the same map on a 16-bit value, with bit `i` standing for word `i`. Enumerating all 65,536 inputs of that map gives:

| Measure | Value |
|---|---|
| Inputs | 65,536 |
| Distinct outputs | 45,664 (69.7%) |
| Colliding input pairs (unordered pairs sharing an output, the sum of C(k,2) over output groups) | 23,139 |
| Inputs beyond the first in each output group | 19,872 |
| Largest set of inputs sharing one output | 5 |

Every one of those 23,139 pairs lifts to a pair of distinct full 1024-bit inputs. The lift runs round 0's word permutation, ARX layers, and constant step backwards, which works because each of them is invertible. The two lifted inputs leave round 0 equal, and because every later round is deterministic, they stay equal through round 32. Two of the 23,139 lifted pairs have identical capacity words: `a` / `b` above (from `0x0000` / `0xffff`), and the pair from `0x15f6` / `0x46ac`.

### 3.3 Verification

- **Full-state collision.** `a` / `b` collides with both `permute` and `_permute_loop` at every round count from 1 to 32. It was first measured on the files listed as "measured" in §2 and re-run on the shipped files.
- **Reduced model.** The counts in §3.2 were reproduced by a second, separately written enumeration. The collision `0x0073` / `0x082a` maps to `0x186a` in both.
- **Exhaustive lifting.** All 23,139 reduced pairs were lifted, and all 23,139 gave distinct inputs that collide after 1 round of the real `permute`. A sample of 20 was also checked at 32 rounds with both implementations. Because a collision at round 1 persists through every later round, this confirms the 32-round claim for all 23,139 pairs.
- **Control.** 0 of 1,000 random input pairs and 0 of 300 pairs differing in one bit collided at 32 rounds, so the equality check is not trivially true.
- **Independence.** All checks were made inside the project. The second enumeration and the reference round used for tracing took parts of the round definition (ARX formula, rotation schedule, lane constants) from `primitives.py`, because DESIGN.md §2 does not fully specify them. The reference round is therefore not fully independent of the code it checks.

### 3.4 What it means

**For the primitive.** BSR2-P1024 is a function, not a permutation. It has no inverse, and some outputs have several inputs. An ideal random 1024-bit function also has collisions, but finding one by generic search would take infeasible work at this size. Here they follow directly from the structure and need no search. That is a strong distinguisher from a random function as well as from a random permutation.

**For the sponge bound.** DESIGN.md §4 quotes a generic bound of about 2^256 for an ideal permutation. Sponge bounds also exist for an ideal random function, with similar capacity terms, but BSR2-P1024 is neither ideal object. The quoted bound does not apply, and no replacement bound has been established for BSR2-S64.

**For the modes.** No attack on BSR2-S64, Sealed v3, BSR-STREAM-1, BSR2-MHF-1, the archive, the legacy rate-32 modes, or the DRBG was found. To use a rate-only pair, an attacker needs the sponge state's capacity words to equal one specific value at the moment they control the rate:

| Pair | Required capacity (words 8–15) |
|---|---|
| `a` / `b` (from `0x0000` / `0xffff`) | `[0, 0, 0, 0, 0, 0, 0, RIC]` |
| from `0x15f6` / `0x46ac` | `[0, 0, 0, 0, M, 0, 0, ~RIC]` |

In every mode the capacity comes from a domain string, a key, or earlier output. If the function behaved randomly, the chance of hitting one specified 512-bit value would be about 2^-512 per attempt. That is a reference point only. §3.1 shows the function does not behave randomly, so it is not a security bound. Whether an attacker can steer the capacity into a colliding configuration is **not known**.

**What is not known.**

- How often collisions occur for general states. All 23,139 pairs above come from the special family where every word is all zeros or all ones. Whether random-looking states also collide, and how often, has not been measured. The 16-bit model's 69.7% image hints the loss could be large, but rotations break the model for general states, so that number must not be read as the real rate.
- Whether any colliding pair has a capacity reachable from a BSR2-S64 domain state, a keyed state, or a DRBG state.
- Whether a collision found in one round can be placed at a later round by choosing earlier inputs.

**For BSR2-MHF-1.** The block function is `P8(B) xor B` (feed-forward), which is not one-to-one by design, as with scrypt's Salsa20/8. The finding does not change its stated design.

### 3.5 What to do about it

Making the nonlinear layer invertible changes every output of the function. That means a new permutation, new known-answer vectors, and new wire formats: a new major version and a new pinned folder, not a patch to 0.5.0. The 0.5.0-alpha definition stays frozen as it is, so existing data and this analysis remain reproducible. Two standard ways to make the layer invertible:

- **A sequential (Feistel-style) update.** Update the words one at a time in place, so each `m_i` is computed from words whose final values are already known. That is invertible for any taps.
- **A known-invertible χ.** Use a layer whose invertibility is proven, such as Keccak's 5-bit χ applied to groups of five words, adjusted to the state size.

Whichever is chosen, establish that the full-state layer is invertible with an explicit inverse or a mathematical argument. In addition, keep two regression tests: the reduced enumeration of §3.2, which must give 65,536 distinct outputs, and the `a` / `b` pair of §3.1, which must no longer collide. Passing the reduced test alone does not prove the full 1024-bit layer is invertible.

---

## 4. Diffusion of BSR2-P1024

Seed `20261203` for the flip statistics, seed `7` for dependency coverage. Each statistic flips one input bit of a random state and compares outputs: 4,096 flips per round count (every one of the 1,024 input bits, 4 times each).

| Rounds | Mean output bits flipped | Fewest output bits flipped in any trial |
|---|---|---|
| 1 | 5.23% | 2 |
| 2 | 43.78% | 113 |
| 3 | 50.03% | 454 |
| 4 | 49.98% | 456 |
| 5 | 49.97% | 453 |
| 6 | 50.01% | 448 |
| 8 | 50.00% | 462 |

An ideal function flips 50% on average.

**Dependency coverage.** Each input bit was flipped in 24 random states, and an output bit counted as dependent if it changed at least once. With 24 trials, a truly dependent bit that changes half the time is missed only about once in 17 million attempts.

| Rounds | (input, output) pairs never seen to change | Input bits that reached all 1,024 outputs |
|---|---|---|
| 2 | 452 of 1,048,576 | 950 of 1,024 |
| 3 | 0 | 1,024 of 1,024 |

Full dependency is reached at round 3. The earlier analysis made the same claim for BSR2-MHF-1's 8-round block function (cited in `brisart_security/kdf.py`), and this measurement confirms it. The default 32 rounds are about ten times that point.

Full dependency and 50% flipping are necessary for a good permutation, but they are not evidence of resistance to differential, linear, or any other cryptanalysis. Finding 1 is a structural defect that both of these tests pass straight over.

---

## 5. BSR2-S64 Output Statistics

Seed `42`. Each trial flips one input bit and records the share of output bits that changed. For an ideal 256-bit output the expected standard deviation is 3.13%, and for 2,048 bits it is 1.10%.

| Mode | Input flipped | Output | Trials | Mean | Std. dev. | Min | Max |
|---|---|---|---|---|---|---|---|
| `hash64` | message (40 bytes, one block) | 32 bytes | 2,000 | 50.02% | 3.05% | 38.7% | 62.1% |
| `hash64` | message (130 bytes, three blocks) | 32 bytes | 1,000 | 49.93% | 3.08% | 40.2% | 61.7% |
| `mac64` | message | 32 bytes | 2,000 | 49.97% | 3.19% | 38.7% | 61.7% |
| `mac64` | key (32 bytes) | 32 bytes | 2,000 | 49.89% | 3.21% | 38.7% | 59.8% |
| `keystream64` | nonce (24 bytes) | 256 bytes | 1,000 | 50.00% | 1.08% | 46.3% | 53.4% |

**Keystream balance.** One MiB of `keystream64` output per nonce, with a fixed 32-byte key:

| Nonce | Monobit z-score | Byte χ² (255 degrees of freedom) |
|---|---|---|
| `"n" × 24` | 0.94 | 303.4 |
| `"a" × 24` | −1.05 | 242.3 |
| `"b" × 24` | 0.28 | 267.9 |

A χ² of 303.4 sits at about the 2% tail. The other two samples are near the expected 255, so it reads as chance. No result here departs from random behaviour beyond sampling error.

These tests are blind to Finding 1. They check outputs of states reached through the sponge, and none of those states were in the colliding family.

---

## 6. Constructions: Structural Review

Each construction was read against its source. No construction has been analysed beyond this.

**Sealed message v3 (`BSR2-S64-SIV`).** Standard SIV shape. Keys come from `derive_keys64(key, header[:8], randomizer)`. The SIV is a `mac64` over the header, commitment, context, associated data, and padded payload, and the SIV is the keystream nonce. The header flags are in the key derivation, and every header byte is under the SIV. The SIV and commitment are checked before any plaintext is returned. Security reduces to `mac64` being a PRF and collision-resistant, and to `keystream64` being a PRF. Neither is established, and Finding 1 removes the generic argument for either.

**BSR-STREAM-1.** Per-chunk SIV, with `u64(i) | final` bound into both the tag and the keystream nonce. A header tag over the chunk size, randomizer, commitment, context, and associated data is folded into every chunk tag. This is the standard STREAM pattern, and its ordering and truncation protection rests on the same `mac64` assumptions.

**BSR2-MHF-1.** scrypt-ROMix pattern with an 8-round feed-forward block function. 8 rounds is above the 3-round full-dependency point (§4). Memory-hardness and time-memory trade-offs are not analysed. Data-dependent addressing (`j = X[0] mod m`) leaks access patterns to a co-resident attacker, as scrypt does.

**Brisart Secure Archive and recovery records.** Built from the stream and sealed formats with per-entry contexts. The recovery records are XOR parity with CRC-32 and Adler-32. They protect against accidents only, and repaired data is authenticated again, so they add no cryptographic assumption.

**Legacy envelope v2 and DRBG.** Built on the rate-32 sponge over the same function. Finding 1 applies to them as it does to BSR2-S64.

**Ed25519 (`brisart_security/signature.py`).** Out of scope. It is the standard RFC 8032 algorithm, not BSR2, and it does not use the BSR2 function. Its tests check it against the RFC vectors and an independent implementation.

---

## 7. Not Done

- Differential and linear characteristics, rotational and algebraic analysis, and related-key or related-domain analysis of BSR2-P1024.
- Any search for collisions of BSR2-P1024 outside the all-zeros-or-all-ones family (§3.4).
- Analysis of the sponge, SIV, STREAM, and MHF compositions beyond §6.
- Memory-hardness or trade-off analysis of BSR2-MHF-1.
- Re-running §4 and §5 on the shipped files (§2).
- A complete round specification in DESIGN.md that would allow a fully independent reimplementation (§3.3).
- Side-channel analysis. CPython integer arithmetic is not constant-time.
- Review by anyone outside the project.

---

## Appendix A: Reproducing Finding 1

Run from the `Official/` folder:

```python
from brisart_security.primitives import MASK64, ROUND_CONSTANTS, ROUND_INDEX_CONSTANT, _permute_loop, permute

a = [ROUND_CONSTANTS[0]] + [0] * 14 + [ROUND_INDEX_CONSTANT]
b = list(a)
b[1] = b[3] = b[5] = b[7] = MASK64

for rounds in (1, 32):
    x, y = list(a), list(b)
    permute(x, rounds)
    permute(y, rounds)
    print(rounds, "rounds, compiled:", x == y)
    x, y = list(a), list(b)
    _permute_loop(x, rounds)
    _permute_loop(y, rounds)
    print(rounds, "rounds, loop form:", x == y)

print("inputs differ:", a != b, "| same capacity words:", a[8:] == b[8:])
```

Expected output: every comparison prints `True`.
