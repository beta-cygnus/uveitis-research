# When a retinal finding goes unreported

**Use this as an archive check.** In seven horses with spontaneous clinical uveitis, six affected eyes had smaller electroretinogram (ERG) b-wave amplitudes than their fellow eyes in all three recorded conditions. Only two affected eyes had explicit retinal findings. The five remaining records leave even the direction of a structure–response association unresolved. The source does not establish a noninfectious cause, an autoimmune diagnosis per eye or applicability to mice.

## What is linked

[Eckenweiler, LMU Munich, 2008, §4.2](https://edoc.ub.uni-muenchen.de/8806/1/Eckenweiler_Judith.pdf#page=94) pairs each horse's uveitic and reference eyes and describes the affected eye. The source classifies recurrent uveitis clinically and notes frequent difficulty seeing the retina through cloudy media ([PDF p. 77](https://edoc.ub.uni-muenchen.de/8806/1/Eckenweiler_Judith.pdf#page=77)). It does not give per-eye examination dates, left/right keys for these pairs or a selection denominator for this subset. The narratives support linkage by eye role within the horse. Simultaneous ascertainment of anatomy and ERG remains uncertain.

| Horse | Reference / affected amplitude tables | Affected narrative, PDF page | Retinal finding | Largest b-wave ratio |
|---|---|---|---|---:|
| I | 13 / 15 | 98 | Folded elevation near disc | 0.334 |
| II | 17 / 19 | 100 | Unknown | 0.854 |
| III | 21 / 23 | 102 | Unknown | 1.292 |
| IV | 25 / 27 | 106 | Unknown | 0.910 |
| V | 29 / 31 | 108 | Raised retinal fold | 0.691 |
| VI | 33 / 35 | 110 | Unknown | 0.927 |
| VII | 37 / 39 | 112 | Unknown | 0.380 |

Every affected eye had vitreous clouding. The short media codes in `ratios.csv` summarize descriptions, without assigning inflammation grades. Horse VII had a mature cataract. III, V and VI had restricted pupil opening or adhesions. Optical transmission, response of the fellow eye and underlying disease can all affect the ratios. A strong b-wave difference in VII cannot establish retinal damage.

## Identification check

Divide amplitude in the affected eye by that in its own reference eye, separately for the three light-adapted conditions in table order. Each horse contributes one paired profile across these conditions. Strict b-wave reductions occurred in 6, 7 and 7 pairs respectively, with 6/7 reduced in all three. For the a-wave the counts were 2, 5 and 2, with only VII reduced in all three. A ratio of one or more in any condition rules out a consistent strict reduction for that wave.

Following [the exploratory plan](PLAN.md), keep I and V structural-positive and allow each unknown to have or lack a retinal finding. For each assignment compare all positive–negative horse pairs. Count the share in which the positive has the **smaller maximum b-wave ratio**, giving half credit to ties. The 31 assignments with both classes span **1/6 to 1**. For example, only VII negative yields 1/6 and I, V and VII positive with the others negative yields 1. The all-positive assignment is undefined. Omitting I broadens the range to 0–1. Omitting VII gives 2/5–1. These are attainable extremes conditional on the coding, without probabilities or sampling coverage. There are zero documented structural negatives in this subset.

**Possible repeat.** One eye in [§4.5, tables 54–55](https://edoc.ub.uni-muenchen.de/8806/1/Eckenweiler_Judith.pdf#page=119) had b-wave values 23.8, 30.7 and 36.1 as the media cleared. The first gap was two days. The third observation was two days after an intervening procedure, with the second-to-third gap unspecified. [The discussion, PDF p. 214](https://edoc.ub.uni-muenchen.de/8806/1/Eckenweiler_Judith.pdf#page=214) describes a matching sequence with suspected partial detachment confirmed after clearing. Its cross-reference points to §4.4, although the sequence appears in §4.5. The final two amplitudes and two latencies exactly match I's first condition, uniquely among 21 profiles. Identity remains uncertain. We count no additional horse and infer no structural change or isolated cause of the electrical change.

## Decision for a lab archive

Retain visibility, explicit examined-negative status, optical confounders, chronology and the reason each ERG was available. A selected sample can erase discordant cases. For instance, [Gilger et al., 2001](https://doi.org/10.2460/ajvr.2001.62.1892) required adequate retinal function in a 16-horse series and excluded severe cataract, retinal detachment and severe degeneration. No such selection rule was assumed for the LMU seven.

A targeted Europe PMC screen combined veterinary uveitis terms with ERG or electroretinography. It returned 11 equine hits, zero for the chosen canine terms and 19 broad rabbit, avian or spontaneous hits including unrelated species. German, English and Portuguese web searches supplemented this nonexhaustive screen. In [one report](https://doi.org/10.1038/s41598-022-11338-x) and [another](https://doi.org/10.3389/fimmu.2024.1513157), ERG in separate healthy-horse arms could not be joined to uveitis cases. A [UFRRJ dissertation notice](https://sigaa.ufrrj.br/sigaa/public/programa/noticias_desc.jsf?id=7418&lc=en_US&noticia=17628121) mentions 539 horses in a vitiligo project and several modalities. No linked outcomes or uveitis denominator were recoverable from the notice.

## Replay

Run from this folder with Python 3.9+ and the standard library.

```sh
python -B vet.py
python -B test_vet.py
```

`ratios.csv` holds exact fractions. In `check.csv`, `lt` means ratio below 1, `any` and `all` refer to conditions, and `defined` and `undefined` count assignments. The tests independently check the bounds using ranks at each possible positive count.

Optionally run `python -B verify_source.py PATH_TO_PDF` with pypdfium2 and the linked LMU PDF. It checks the pinned SHA-256, 42 ratios, 21 affected-eye profiles against the repeated endpoint and selected text locators. Narrative coding and timing require manual review. All pages above use the PDF page index starting at one. Only derived ratios, factual annotations and original analysis are included. The dissertation and its figures remain with the source.
