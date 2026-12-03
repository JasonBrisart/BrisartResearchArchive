# BSR2 Cryptanalysis

Release: `0.5.0-alpha` (BSR2 Alpha 4)
Analysis date: 2026-12-03

This is an internal first-pass analysis by the Brisart Research Archive. It is **not** independent cryptanalysis, a proof, or a review by anyone outside the project. It records what was measured, what was found, and what is still unknown, so that later work starts from evidence instead of assumptions. Construction details are in [`DESIGN.md`](DESIGN.md) and byte layouts in [`FORMATS.md`](FORMATS.md).

This document replaces the earlier first-pass analysis, which was never part of this folder. Two of that document's statements did not match the source (an envelope `signature` field that does not exist, and a legacy KDF iteration count "recorded and validated on read" when the legacy KDF has no header; see the 0.4.0 changelog). Nothing from it is carried over here unless it was measured again.

---

## 1. Summary

| # | Subject | Result | Severity |
|---|---|---|---|
| 1 | BSR2-P1024 is not a permutation | Distinct inputs with identical 32-round outputs, found by hand and verified. Two such pairs differ only in the 512-bit rate. | **High** for the primitive; no attack on any mode shown |
| 2 | Diffusion of BSR2-P1024 | Every output bit depends on every input bit after 3 rounds; 2 rounds are not enough. 32 rounds are used. | Informational |
| 3 | BSR2-S64 output statistics | Avalanche and keystream balance match what a random function would give, within sampling error. | No defect found |
| 4 | Sealed v3, BSR-STREAM-1, BSR2-MHF-1, archive | Structural review only. Each reduces to BSR2-S64 behaving as a PRF and collision-resistant MAC, which is not established. | Unanalysed |

Finding 1 changes what the rest of the project may assume: DESIGN.md calls BSR2-P1024 a permutation, and the 2^256 generic sponge bound quoted for BSR2-S64 is stated for an ideal permutation. Neither holds for this function as written.

---

## 2. Scope and Method

**Code analysed.** The `Official/` tree of 0.5.0-alpha. The key files and their SHA-256 hashes:

| File | SHA-256 |
|---|---|
| `brisart_security/primitives.py` | `2cf31da17eba4f95f89b1011d74278a256ac59b4928d8d1de91e49b60857e64f` |
| `brisart_security/sponge.py` | `02086d50b56193754b3498e924698557e0f07dc48d399cbad2e2d396026d25e6` |
| `brisart_security/kdf.py` | `91f5d660b0e1735644db9f389c3ff6949b32152011b66445ee36d896ab3cc0cb` |

**Environment.** CPython 3.12, Linux. The unit suite passed in the same tree (235 tests, `OK`) before any measurement, so the code measured is the code that ships. Nothing was run on Windows.

**Method.** Every result calls the library's own functions (`permute`, `permute_unchecked`, `_permute_loop`, `hash64`, `mac64`, `keystream64`); nothing is a re-implementation except the 16-bit model in §3.2, which is checked against the real function in §3.3. Random inputs come from Python's `random.Random` with the seed given in each section, so every number can be reproduced.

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

permute(a) == permute(b)       (32 rounds; also 1 round, and every count in between)
```

`a` and `b` differ in words 1, 3, 5, and 7 only. Those are inside the BSR2-S64 rate (words 0–7), so the capacity words are identical. Appendix A reproduces this in a few lines; both the compiled form and `_permute_loop` give the same result.

### 3.2 Why it happens

Round 0 XORs `RC0` into word 0 and `RIC` into word 15, so `a` becomes the all-zero state and `b` becomes zero with words 1, 3, 5, 7 all ones. The three ARX layers turn `b` into the all-ones state and leave `a` at zero. The nonlinear layer then computes, for each word,

```text
m_i = (t[i+1] & t[i+2]) ^ (~t[i+3] & t[i+5])
s_i = (t[i] ^ rotl(m_i, k_i)) + lane_constant_i
```

For all zeros, every `m_i` is 0 and `t[i] ^ m_i` is 0. For all ones, every `m_i` is all ones and `t[i] ^ m_i` is again 0. Both states leave the layer equal.

The general cause is that this layer is a parallel, Keccak-χ-like map over 16 words with taps at offsets 1, 2, 3, and 5, and that map is not invertible. Keccak's χ is invertible only because of its particular row width and taps; this one is not. When every word is either all zeros or all ones, the rotations have no effect and the layer reduces to the same map on a 16-bit value. Enumerating that 16-bit map gives:

| Measure | Value |
|---|---|
| Inputs | 65,536 |
| Distinct outputs | 45,664 (69.7%) |
| Colliding input pairs | 23,139 |
| Largest set of inputs sharing one output | 5 |

Every one of those 23,139 pairs lifts to a pair of full 1024-bit inputs with identical 32-round outputs, by running round 0's constant step and ARX layers backwards (they are invertible). Two of the 23,139 lifted pairs have identical capacity words; the pair above is one.

### 3.3 Verification

- The lifted pair from the 16-bit collision `0x0073` / `0x082a`, and both rate-only pairs, were checked with `permute` for 1 and 32 rounds and with `_permute_loop` for 1 and 32 rounds. All agree.
- The 16-bit model was checked against the real layer through those lifted pairs, which only collide in the real function if the model is right.

### 3.4 What it means

**For the primitive.** BSR2-P1024 is a function, not a permutation. It has no inverse, and some outputs have several inputs. A random 1024-bit function would also have collisions, but nobody could find one; here they are simple and found with no computation. That is a strong distinguisher from a random function, as well as from a random permutation.

**For the sponge bound.** DESIGN.md §4 quotes a generic bound of about 2^256 for an ideal permutation. Sponge bounds also exist for an ideal random function, with similar capacity terms, but BSR2-P1024 is neither ideal object. The quoted bound does not apply as stated.

**For the modes.** No attack on BSR2-S64, Sealed v3, BSR-STREAM-1, BSR2-MHF-1, the archive, the legacy rate-32 modes, or the DRBG was found. To use the rate-only pair above, an attacker needs the sponge state's capacity words to equal `[0, 0, 0, 0, 0, 0, 0, RIC]` at the moment they control the rate. In every mode the capacity comes from a domain string, a key, or earlier output. Reaching one particular 512-bit value would take about 2^512 tries if the function behaved randomly, but §3.1 shows it does not, so that figure is not a guarantee. Whether an attacker can steer the capacity into a colliding configuration is **not known**.

**What is not known.**

- How often collisions occur for general states. The 23,139 pairs above all come from the special family where every word is all zeros or all ones. Whether random-looking states also collide, and how often, has not been measured. The 16-bit model's 69.7% image suggests the loss could be large, but rotations break the model for general states, so that number must not be read as the real rate.
- Whether any colliding pair has a capacity reachable from a BSR2-S64 domain state, a keyed state, or a DRBG state.
- Whether a collision found in one round can be placed at a later round by choosing earlier inputs.

**For BSR2-MHF-1.** The block function is `P8(B) xor B` (feed-forward), which is not one-to-one by design, as with scrypt's Salsa20/8. The finding does not change its stated design.

### 3.5 What to do about it

Making the nonlinear layer invertible changes every output of the permutation. That is a new permutation, new known-answer vectors, and new wire formats: a new major version and a new pinned folder, not a patch to 0.5.0. Two standard ways to make it invertible:

- **A sequential (Feistel-style) update.** Update the words one at a time in place, so each `m_i` is computed from words whose final values are already known. That is invertible for any taps.
- **A known-invertible χ.** Use a layer whose invertibility is proven, such as Keccak's 5-bit χ applied to groups of five words, adjusted to the state size.

Whichever is chosen, test it the way §3.2 tested this one: enumerate the reduced map and require all 65,536 outputs to be distinct.

---

## 4. Diffusion of BSR2-P1024

Seed `20261203` for the flip statistics, seed `7` for dependency coverage. Each statistic flips one input bit of a random state and compares outputs; 4,096 flips per round count (every one of the 1,024 input bits, 4 times each).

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

**Dependency coverage.** Each input bit was flipped in 24 random states, and an output bit counted as dependent if it changed at least once. With 24 trials a truly dependent bit is missed only about once in 17 million attempts if it changes half the time.

| Rounds | (input, output) pairs never seen to change | Input bits that reached all 1,024 outputs |
|---|---|---|
| 2 | 452 of 1,048,576 | 950 of 1,024 |
| 3 | 0 | 1,024 of 1,024 |

Full dependency is reached at round 3. The earlier analysis made the same claim for BSR2-MHF-1's 8-round block function (cited in `brisart_security/kdf.py`); this measurement confirms it. The default 32 rounds are about ten times that point.

Full dependency and 50% flipping are necessary for a good permutation, but they are not evidence of resistance to differential, linear, or any other cryptanalysis. Finding 1 shows a structural defect that both of these tests pass straight over.

---

## 5. BSR2-S64 Output Statistics

Seed `42`. Single-bit flips in the input; the share of output bits that changed. For an ideal 256-bit output the expected standard deviation is 3.13%, and for 2,048 bits it is 1.10%.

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

A χ² of 303.4 sits at about the 2% tail; the other two samples are near the expected 255, so it reads as chance. No result here departs from random behaviour beyond sampling error.

These tests are blind to Finding 1. They check outputs of states reached through the sponge, and none of those states were in the colliding family.

---

## 6. Constructions: Structural Review

Each construction was read against its source. No construction has been analysed beyond this.

**Sealed message v3 (`BSR2-S64-SIV`).** Standard SIV shape: keys from `derive_keys64(key, header[:8], randomizer)`, the SIV is a `mac64` over the header, commitment, context, associated data, and padded payload, and the SIV is the keystream nonce. The header flags are in the key derivation and every header byte is under the SIV. The SIV and commitment are checked before any plaintext is returned. Security reduces to `mac64` being a PRF and collision-resistant, and `keystream64` being a PRF. Neither is established, and Finding 1 removes the generic argument for either.

**BSR-STREAM-1.** Per-chunk SIV with `u64(i) | final` bound into both the tag and the keystream nonce, and a header tag over chunk size, randomizer, commitment, context, and associated data folded into every chunk tag. This is the standard STREAM pattern, and its ordering and truncation protection rests on the same `mac64` assumptions.

**BSR2-MHF-1.** scrypt-ROMix pattern with an 8-round feed-forward block function. Diffusion of 8 rounds is above the 3-round full-dependency point (§4). Memory-hardness and time-memory trade-offs are not analysed. Data-dependent addressing (`j = X[0] mod m`) leaks access patterns to a co-resident attacker, as scrypt does.

**Brisart Secure Archive and recovery records.** Built from the stream and sealed formats with per-entry contexts. The recovery records are XOR parity with CRC-32 and Adler-32. They protect against accidents only, and repaired data is re-authenticated, so they add no cryptographic assumption.

**Legacy envelope v2 and DRBG.** Built on the rate-32 sponge over the same function. Finding 1 applies to them as it does to BSR2-S64.

**Ed25519 (`brisart_security/signature.py`).** Out of scope. It is the standard RFC 8032 algorithm, not BSR2, and it does not use the BSR2 function. Its tests check it against the RFC vectors and an independent implementation.

---

## 7. Not Done

- Differential and linear characteristics, rotational and algebraic analysis, and related-key or related-domain analysis of BSR2-P1024.
- Any search for collisions of BSR2-P1024 outside the all-zeros-or-all-ones family (§3.4).
- Analysis of the sponge, SIV, STREAM, and MHF compositions beyond §6.
- Memory-hardness or trade-off analysis of BSR2-MHF-1.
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
