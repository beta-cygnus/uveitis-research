# An offline check for a same-eye research discussion

**Decision for the group.** Would a report saying inflammation improved or the total stayed stable change if an existing structural grade rose in a comparable field? If the answer is no, or component and recording checks already cover this, there may be little benefit in repeating the review.

Use only existing authorised animal records. No new animal work, upload, server or clinical use. The included examples are fictional except for the explicitly labelled rabbit controls. This project is independent of Bristol and does not imply endorsement.

## A five-minute demonstration

Extract the kit and open [Profile.html](Profile.html) in a current local browser with JavaScript enabled. No installation or network access is required. The page does not save entries. Keep results at the site.

1. **Response profile.** The middle peak stays at 231 µV. The dim peak rises from 42 to 57.75 while the bright peak falls from 420 to 330. An unchanged vertical scale fails at 5% tolerance. A smaller and a larger scale each fit somewhere in the selected range. Choose **Same or higher** under input to see the upper range disappear. A clearer photograph alone cannot justify this restriction. Return to **Either direction** and set the error to 12%. The unchanged scale now fits.
2. **Two waves.** In the first real rabbit reference, a shared input shift is possible but no single recording gain can fit both waves within the stated limits. Choose **Rabbit · Ordering fails**. Here a b-wave already violates the assumed rising branch. Treat that comparison as uninterpretable under this model. The recordings lack a verified quality verdict. They are separate from the uveitis evidence.
3. **Visibility simulation.** All fictional candidates show a vitreous decline and a recorded structural rise. Of 1,200 passing both reader votes and the field assessment, 192 reflect a simulated previously hidden finding. Change the chance of passing a field with a hidden finding to zero. This removes the ambiguity by assumption. Real detection performance was never measured. Restore the example and reverse the trace acceptance rates to see how the usable subset changes.

[Equations and counterexamples](https://github.com/beta-cygnus/uveitis-research/blob/main/validation/profiles/Simulation.md) · [Rabbit recordings and timing issues](https://github.com/beta-cygnus/uveitis-research/blob/main/validation/profiles/coupled/Rabbit.md) · [Independent visibility calculation](https://github.com/beta-cygnus/uveitis-research/blob/main/validation/profiles/selection/README.md)

## One review of existing records

Start with **one experiment and a preselected pair of consecutive scheduled visits**. Fix the endpoint, thresholds, missingness rules and report sentence on the [two-visit form](Review-plan.md). Use [Validation.html](Validation.html) → **Lab report** for the roster and grade comparison. [Columns](Columns.md) describes the different input files. Preserve all eligible eyes. Count distinct animals at each step.

| Confirm before using an observation | If the record is inadequate |
|---|---|
| Original animal, side, date and acquisition, observed grades with separate inflammation and structure | Retain the original roster. Leave filled, carried-forward or unverifiable grades blank in the two-visit analysis. |
| Independent field coverage and masked grades for the full required region | Separate newly visible, obscured and unmatched views. Reader agreement alone cannot date an abnormality. |
| Identical stimulus units, adaptation, waveform, reference series and trace acceptance | Keep absent, poor and non-recordable recordings distinct. Reserve `NONE` for zero ERG rows. Missing function does not prevent an image-only review. |
| Positive peaks on a defensible rising branch at the same strengths | Stop on an ordering failure. Report which assumptions failed before looking at gains. Never delete a strength just to rescue a profile. |

Use [Profile.html](Profile.html) for one authorised numerical example after verifying the keys. It cannot join tables or determine whether records belong to one eye. The optional [single-wave batch command](https://github.com/beta-cygnus/uveitis-research/blob/main/validation/profiles/archive/README.md) in the full project checks joins and coverage against the roster. The two-wave screen is a per-eye sensitivity analysis. Do not pool raw amplitudes across animals or replace a missing eye with its fellow eye.

## What to report back locally

Record eligible eyes and animals ___, directly observed grade pairs ___, comparable fields ___, corroborated rises with vitreous decline ___, accepted reference pairs ___ and complete profiles ___.

Original statement ___________________  Revised statement if warranted ___________________

Report the two dates and exact exclusions. Describe observed changes separately from changes allowed by a model. The available [external evidence](https://github.com/beta-cygnus/uveitis-research/blob/main/validation/leads/README.md) cannot establish an independent uveitis trajectory linking inflammation, injury, visibility and retinal function. An incompatible fixed scale does not prove tissue loss, cause or treatment efficacy.
