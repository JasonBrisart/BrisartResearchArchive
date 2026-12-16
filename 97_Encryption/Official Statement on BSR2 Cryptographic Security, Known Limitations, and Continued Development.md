# Official Statement on BSR2 Cryptographic Security, Known Limitations, and Continued Development

**Issued:** December 4, 2026  
**Product:** Brisart Encryption  
**Affected release:** BSR2 0.5.0-alpha (Alpha 4)  
**Subject:** BSR2-P1024 structural weakness, continued use, compatibility preservation, and future security development  
**Status:** Official Technical and Security Statement

## 1. Our Position

Brisart Research Archive has identified and documented a structural weakness in BSR2-P1024, the 1024-bit cryptographic primitive underlying several components of Brisart Encryption.

Our investigations have not demonstrated a practical attack against the encryption modes that depend on this primitive. However, their security has not been established, and the structural weakness invalidates assumptions previously made about the primitive's mathematical properties.

We are continuing cryptanalysis and intend to publish additional findings and corrective updates as our research progresses.

Until further evidence establishes otherwise, BSR2 remains experimental and is not recommended as the sole protection for sensitive production data.

We recognize that our decision to retain the existing BSR2 primitive may appear contradictory. We have identified a fundamental weakness in its design, yet we are not immediately replacing the implementation or withdrawing it from continued development and use.

This decision warrants a detailed explanation.

Our position is not that the weakness is insignificant, that BSR2 has been proven secure, or that continued operation demonstrates resistance to attack.

Rather, we have chosen to preserve the existing cryptographic definition while investigating the consequences of the finding, maintaining compatibility with existing data, and preparing a more thoroughly evaluated successor.

We consider it important to distinguish between correcting an identified mathematical defect and establishing the security of an entire cryptographic construction. These are related objectives, but they are not equivalent.

Replacing one component without sufficiently evaluating its replacement could introduce new weaknesses while simultaneously breaking compatibility with existing encrypted information.

Our decision is therefore to preserve the current implementation as a documented, experimental construction, rather than introduce an immediate and insufficiently evaluated cryptographic redesign.

This is a decision about development continuity and compatibility. It should not be interpreted as an assurance that the current implementation is suitable for sensitive production workloads.

## 2. What Our Research Identified

On December 3, 2026, Brisart Research Archive documented a reproducible structural weakness in BSR2-P1024.

The primitive was designed and described as a cryptographic permutation. A mathematical permutation must map every distinct input state to a distinct output state.

Our analysis demonstrated that BSR2-P1024 does not satisfy this requirement.

Specifically, researchers within the project constructed distinct 1024-bit input states that produce identical outputs after both one round and the complete 32-round transformation.

The initial investigation identified 23,139 colliding input pairs within a restricted family of states. These collisions were reproduced through the actual implementation, and the analysis demonstrated that collisions occurring after the first round necessarily persist through subsequent rounds.

Two identified pairs are particularly relevant because their differences are confined to the 512-bit rate portion of the sponge state, while their capacity portions remain identical.

This property warrants further investigation because the rate portion is the component through which message data interacts with the sponge construction.

The underlying cause was traced to a nonlinear transformation that is not one-to-one.

Consequently, BSR2-P1024 cannot accurately be described as a cryptographic permutation in its present form.

This finding also invalidates the direct application of the previously quoted generic security bound based on an ideal permutation.

The defect is confirmed. Its practical consequences for the complete encryption constructions remain undetermined.

Our analysis has not demonstrated plaintext recovery, key recovery, authentication forgery, or another practical compromise of the higher-level encryption modes.

Equally, the absence of such a demonstration does not establish that these attacks are infeasible.

## 3. Why We Are Not Immediately Changing BSR2

Our decision to preserve the existing implementation rests on three considerations.

First, compatibility is a significant engineering responsibility.

BSR2 is not an isolated mathematical experiment. Its primitives support encryption formats, authentication mechanisms, streaming operations, password-based key derivation, and other components within the Brisart ecosystem.

Changing the underlying transformation would change the outputs of constructions that depend on it.

Existing encrypted files could become unreadable if the new implementation silently replaced the old algorithm without retaining the ability to identify and process previous formats.

We do not consider that an acceptable migration strategy.

Second, correcting invertibility does not automatically establish cryptographic security.

An invertible replacement would resolve the specific defect identified in BSR2-P1024.

It would not, by itself, demonstrate resistance to differential cryptanalysis, linear cryptanalysis, algebraic attacks, or weaknesses arising from the interaction between the primitive and its higher-level constructions.

A replacement must therefore be evaluated as a new cryptographic design, not treated as secure merely because it corrects the original mathematical error.

Third, preserving the existing implementation supports reproducible research.

The documented collisions, known-answer vectors, test results, and cryptanalytic observations refer to a specific implementation.

Preserving that implementation allows future researchers to reproduce the findings and compare subsequent designs against a stable baseline.

It also provides a consistent reference for maintaining access to data encrypted using the existing formats.

For these reasons, Brisart Research Archive has elected not to silently modify the BSR2 0.5.0-alpha cryptographic definition.

We acknowledge that compatibility and research continuity do not eliminate the security concern.

Preserving an algorithm for compatibility is not the same as endorsing it for new security-sensitive deployments.

Where BSR2 is used in production, its continued use represents an unresolved security risk that must be evaluated according to the sensitivity of the protected information.

## 4. What Our Testing Does and Does Not Establish

Our existing analysis includes diffusion measurements, avalanche testing, keystream balance measurements, and structural examinations of the higher-level constructions.

Several results are encouraging from a functional and statistical perspective.

For example, measured output-bit changes approached 50% after sufficient rounds, and the sampled keystream outputs exhibited statistical behavior consistent with random-function expectations.

These observations demonstrate that the implementation exhibits certain desirable statistical characteristics.

However, they do not establish cryptographic security.

The confirmed structural collision passed through these statistical evaluations without being detected.

This illustrates an important limitation of relying on statistical testing alone.

A cryptographic function can produce apparently random outputs while retaining mathematical properties that distinguish it from its intended ideal construction.

Our internal testing also cannot substitute for independent cryptanalysis.

The documented analysis was conducted within Brisart Research Archive, and portions of the verification relied on definitions obtained from the implementation being examined.

We therefore make no claim that BSR2 has undergone independent security validation.

We also make no claim that the existing analysis establishes a particular effective security strength.

These limitations will remain explicitly documented until additional evidence justifies revising them.

## 5. Our Approach to Existing Products and Users

Brisart Research Archive intends to preserve compatibility with existing BSR2-based formats while continuing development of the broader encryption system.

We recognize that products integrating Brisart Encryption may depend on stable interfaces, reproducible cryptographic outputs, and the ability to access previously encrypted information.

Accordingly, our development approach will distinguish between three categories of changes.

Maintenance and reliability improvements may continue within the existing implementation where they preserve the defined cryptographic behavior.

These include appropriate bug fixes, performance improvements, compatibility corrections, interface improvements, documentation updates, and additional testing.

Cryptographic research improvements will focus on understanding the confirmed weakness and identifying other potential vulnerabilities.

Changes to the cryptographic definition will require explicit versioning, new test vectors, and an appropriate migration strategy.

We will not silently substitute a different cryptographic transformation while representing the resulting output as compatible with the original format.

For organizations currently relying on BSR2, we recommend reviewing where it is deployed and what information it protects.

BSR2 should not be relied upon as the sole protection for sensitive production data while its security remains unestablished.

Where stronger assurances are required, established and independently evaluated cryptographic implementations should be preferred.

Existing encrypted information should remain accessible during any eventual transition, subject to the availability of the necessary keys and compatible software.