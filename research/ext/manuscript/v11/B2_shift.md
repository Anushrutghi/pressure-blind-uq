# 6. Which change breaks which signal?

Alexandria and OpenCSP differ in chemistry, structure type, cell size and DFT settings at once. Table 6 changes fewer things at a time. This is a controlled comparison and not proof of cause.

**Table 6.** Within-bin correlation of each signal with the energy error of MACE-MP-0 medium.

| What changes | Comparison | Strain | Latent distance | Ensemble spread |
|---|---|---|---|---|
| Chemistry, within OpenCSP (E019, no missing element) | Systems present in MPtrj → absent | not computed | 0.27 → 0.13 | 0.33 → 0.32 |
| Elements missing from the reference, within OpenCSP | Covered → missing | not computed | 0.21 → undefined (all infinite) | 0.32 → −0.04 |
| Structure type and reference, same chemical systems (E021) | Alexandria → OpenCSP | 0.47 → 0.23 | 0.32 → 0.30 | 0.47 → 0.38 |
| the same, element offsets removed on both sides | Alexandria → OpenCSP | 0.28 → 0.23 | 0.21 → 0.30 | 0.34 → 0.38 |
| Structure type, training-like reference (E024) | OMat24 | −0.16 | 0.14 | 0.33 |

## 6.1 Matched chemical systems

We paired 1,439 Alexandria and OpenCSP structures with the same chemical system and pressure range (1,046 systems). Two statements were fixed in advance.

- **M1: strain ranks errors better on Alexandria than on OpenCSP.** Difference +0.24 [0.16, 0.31] (adjusted interval): **supported**.
- **M2: the same for latent distance.** Difference +0.02 [−0.06, 0.10]: **inconclusive**.

**The support for M1 depends on how energies are aligned.** The primary comparison uses raw Alexandria errors and offset-corrected OpenCSP errors. When per-element offsets are removed from Alexandria as well, the difference shrinks to +0.05 [−0.03, 0.14] and is no longer distinguishable from zero. For latent distance it becomes −0.09 [−0.17, −0.01], in favour of OpenCSP.

Two readings are possible. Part of strain's apparent skill on Alexandria may come from energy errors that depend on composition alone. But the Alexandria offsets were fitted at the same pressure, so they can also absorb real compression errors that strain should detect. The data do not separate the two. We therefore do not claim that structure type alone explains why strain failed.

## 6.2 What the comparisons show

- **Chemistry probably contributes to strain's failure.** On all external OpenCSP structures strain had no value (−0.05). On systems that also occur in Alexandria, none of which contains a missing element, it reaches 0.23 on OpenCSP. The two samples also differ in their pressure ranges, so this is an indication only.
- **Latent distance depends on chemical coverage.** Its correlation halves between systems present in and absent from MPtrj, even where every element is covered.
- **Ensemble spread is the most stable of the three.** Where no element is missing, it stays between 0.32 and 0.47 in every row of Table 6. It fails where an element is missing, because its members share the gap.
- **No signal is reliable everywhere.** The best one changes with the dataset, which is why a benchmark on one dataset cannot settle the question.
