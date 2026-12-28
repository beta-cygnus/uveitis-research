# Why leave the initial gap hypothetical?

The initial gap in the [sensitivity check](README.md) is between two eyes of one animal at week 0. It cannot be estimated from the change dots alone.

If both eyes contribute equally, subtracting each eye's baseline and then averaging gives the same mouse mean as subtracting their shared baseline mean from each later value. This identity also preserves the SEM of those mouse means. It holds for complete pairs with unchanged weights. A statement about averaging by mouse cannot select one convention for the eye markers.

The [Shayan methods and Figure 4](../../shayan/Methods.md) use 24.1 cd·s/m² for the dark-adapted comparison. We found no justified transfer of a numerical baseline difference from the following sources.

- [The related 2021 chronic model, Figure 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC7931616/) reports the week-12 comparison. [The later report, Figure 5](https://doi.org/10.1096/fj.202202164R) includes summary changes. [Zhu et al., Figure 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC12060075/) follows animals over time. No labelled bilateral week-0 amplitudes that resolve this reference were verified.
- [Ahmed et al., Figure 7](https://doi.org/10.1371/journal.pone.0227524) and [the Harvard file listings](../../repositories/README.md) do not supply this information. An averaging convention for OCT cell counts would not identify the ERG subtraction.
- The [Liber control workbooks](../../../profiles/mouse/Source.md) reach log strength +0.3 in the dark, approximately 2 cd·s/m². This is about a twelfth of the target stimulus and uses a different recording system. Within-eye normalization also removes the voltage scale. We did not use those controls to estimate a 100 µV threshold.

**Decision.** Keep 100 µV as an illustration. The most informative additional record would be the two original week-0 amplitudes with their exact reference and the eye identifiers. The [fixed-marker feasibility ranges](Sharp.md) show why.
