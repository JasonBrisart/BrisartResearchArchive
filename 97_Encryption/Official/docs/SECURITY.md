# Security Policy

## Experimental status

BrisartSecurityResearch is custom cryptographic research. No independent cryptanalysis, formal verification, certification, or production security review has been done on any part of it.

[`CRYPTANALYSIS.md`](CRYPTANALYSIS.md) is the project's own first-pass analysis of 0.5.0. Its main finding is that the BSR2 "permutation" is not one-to-one: distinct inputs, including two that differ only in the BSR2-S64 rate, give identical outputs after all 32 rounds. No attack on any mode has been shown, but the generic sponge bounds quoted for BSR2-S64 assume an ideal permutation and do not apply. The constructions added in `0.4.0-alpha` (BSR2-S64, sealed message v3, BSR-STREAM-1, BSR2-MHF-1, and the Brisart Secure Archive) have had a statistical and structural review only.

Passing the included tests does not establish cryptographic security.

## Supported use

The project is meant for:

- Controlled research
- Source inspection
- Synthetic or disposable data
- Offline and air-gapped workflow prototypes
- Educational analysis

Do not use it as the only protection for credentials, identity records, recovery secrets, personal information, valuable research, authorization decisions, regulated data, or safety-critical systems.

## What 0.4.0 defends against (behaviourally tested)

- Keystream reuse after a DRBG restart, including the case where OS entropy is replayed too (v3 SIV)
- Tampering, truncation, reordering, and extension of sealed messages, streams, and archives
- Wrong-key confusion (explicit key commitment)
- Header-driven resource exhaustion: KDF memory, chunk size, directory size, entry count, unpacked size, compression bombs
- Path traversal, reserved device names, symlink redirection, and silent overwrites during extraction
- Accidental corruption (recovery records, repaired without the key and re-authenticated afterwards)
- DRBG state duplication through `fork`, `copy`, or `pickle`

## Out of scope

- Timing, cache, power, and other side channels. CPython integer arithmetic is not constant-time, and BSR2-MHF-1 uses data-dependent addressing.
- An attacker who can roll back the complete machine state, including OS randomness
- Public-key authenticity for sealed messages, streams, and archives (they are shared-key only; Ed25519 signatures are a separate module that those formats do not use)
- Memory disclosure: Python cannot reliably erase keys
- Confidentiality of compressed sizes and file counts beyond the optional padding

## Security claims

The project does not claim any of the following:

- Equivalence to AES, ChaCha20, SHA-2, SHA-3, HMAC, PBKDF2, scrypt, Argon2, or any standardized construction
- Collision or preimage resistance
- Indistinguishability
- Forgery resistance
- Differential, linear, rotational, algebraic, or related-key resistance
- Memory-hardness
- Entropy-source validation
- Side-channel resistance
- Production suitability

Ed25519 (`brisart_security/signature.py`, added in 0.4.1) is different in kind. It is the standard RFC 8032 algorithm, not a custom construction, and the list above concerns the custom BSR2 constructions. The project claims only that this implementation reproduces the RFC 8032 test vectors and agrees with an independent implementation on random inputs. It has not been independently reviewed, and it is not constant-time (see Out of scope).

## Reporting implementation issues

Please say which kind of issue you are reporting:

- Implementation defect
- Documentation error
- Test-suite defect
- Reproducibility failure
- Suspected cryptographic weakness

A useful report includes:

- The affected file and function
- The exact release (`python run.py info`) and revision
- Minimal reproduction steps
- Expected and observed behaviour
- Relevant test output
- Whether either known-answer vector file changed

Never include real credentials, personal information, private keys, valuable plaintext, or real key files in a report.

## Disclosure status

This repository does not represent any independent security review or certification. Test reports document only the behaviour measured by their test code and configuration.
