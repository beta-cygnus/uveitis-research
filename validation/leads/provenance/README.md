# Can a complete integer score come from an unreadable visit?

**Yes. Check whether the source recorded or filled each grade.** A retrospective report should retain the original composite separately. Count an obscured field as missing for a direct comparison, including when the original worksheet contains a plausible number.

## A documented rule

[Roberge et al., British Journal of Ophthalmology 1998](https://doi.org/10.1136/bjo.82.10.1195), [p. 1196, Disease Evaluation](https://bjo.bmj.com/content/bjophthalmol/82/10/1195.full.pdf#page=2), describe a 0–20 eye score in ten monkeys. Four fundus components and vitreous haze each contribute up to four points. If haze prevented fundus assessment, the authors used the mean of the preceding and next available fundus scores. The examiner knew group assignment. [De Smet's Amsterdam thesis, chapter 12, PDF p. 5](https://pure.uva.nl/ws/files/3091547/11680_UBA002000175_20.pdf#page=5) reproduces this account. It is the same study. [Article record](https://pmc.ncbi.nlm.nih.gov/articles/PMC1722394/).

The rule does not identify which observations, if any, were filled. No frequency, component-specific implementation, repeated-gap convention or use in Bristol is assumed. A fundus grade constructed in this way would already contain information about the next visit.

## One fictional eye, three visits

For a single gap, interpret the rule as averaging the fundus subtotal while retaining the vitreous reading. Two fundus components count affected retinal and choroidal quadrants. Set vascular sheathing and haemorrhage to zero for the example. Explicit view status is assumed separately.

| Visit | Fundus view | Vitreous haze | Retinal / choroidal counts | Fundus subtotal | Combined |
|---|---|---:|---:|---:|---:|
| Earlier | Readable | 2 | 0 / 0 | 0 | 2 |
| Middle | Lost | 4 | Unknown | 2 filled | 6 filled |
| Later | Readable | 2 | 2 / 2 | 4 | 6 |

The last two totals look stable. Even filling each component separately would yield two ordinary integer entries of 1. However, the apparent rise from 2 to 4 in the fundus subtotal uses the later value twice. With exact arithmetic the later subtotal can be recovered as twice the filled value minus the earlier one. Using the filled grade to predict the later one would leak the answer.

Allow the two unknown counts to range from 0 to 4 each. The actual middle-to-later subtotal change could range from −4 to +4 and total change from −6 to +2. Both permit rise, tie and fall. If instead the **whole** composite were averaged, its middle value would be 4 and the apparent tie would disappear. Neither convention creates an observed middle score. The recorded endpoints span a gap and there are zero adjacent pairs with two readable views.

Run `python -B -S check.py` here to verify the example over all 25 hidden count pairs. These are arithmetic possibilities, without assigned probabilities. The fundus components describe inflammatory signs and supply no separate retinal injury grade. This source informs missing-data handling and supplies no independent masked visibility test.

**For an existing file**, look for an observed, filled or unknown origin alongside each score and the reason for loss of view. Preserve an unreadable visit on the roster. Only a source-confirmed assessment can enter the observed-grade comparison. If origin cannot be established, explain the gap and leave the exception unresolved.
