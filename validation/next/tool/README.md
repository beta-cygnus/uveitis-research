# Same-eye explorer

Save [SameEye.html](../../../SameEye.html) and open it locally in a current browser. It needs no server, installation or network. Links to publications and the repository open only if followed. Calculations are for research. Every tab addresses a different question. Never combine records across tabs.

| View | Try this | What to check |
|---|---|---|
| Shayan | Select a 50 µV loss, then raise the allowance to 3 chart pixels. | [The omitted count](../selection/README.md) can lose its positive lower bound. The separate [baseline test](../selection/reference/README.md) fixes the membership of the thickness band and varies the ERG reference. |
| Detection | Double the allowed field change. | The [required detection improvement](../eyes/Detection.md) falls by half. Both changes are hypothetical. |
| Bristol scans | Compare the center with the spaced layout in TX13-A2 left. | [Three local readings](../planes/README.md) can agree and still differ from the direction elsewhere in the same volumes. |
| Repeat ERG | Change the digital reduction from zero to 20%. | [Pre-existing flags](../repeat/README.md) are counted separately. |
| Light & gain | Change B416's gain limit from 1.10 to 1.15. | [Unchanged input](../pig/smooth/README.md) becomes possible. The [grouped date calculation](../pig/session/README.md) separately uses unrestricted positive gain. |
| Review | Keep the fictional example or check an authorized local coded file. | [Only a documented oversight](../pilot/README.md) counts as an added finding. Read [the archive decision](../Impact.md) first. |

## Data scope

The Bristol position counts and results are for non-commercial research. Derived from Lindsay Nicholson and Amy Ward (2023), [3D OCT Images of Murine Uveitis](https://doi.org/10.5523/bris.ypfrg4sz8jwi2ehjqjubbq526), University of Bristol. Contains information licensed under the [Non-Commercial Government Licence v2.0](https://www.nationalarchives.gov.uk/doc/non-commercial-government-licence/version/2/). Other sources and adaptation credits are beside each result. No institutional endorsement or access to private laboratory files is implied.

Only unlabelled amplitudes and coded animal observations belong here. The calculator does not transmit input, write to browser storage or download user records. Download buttons produce the built-in blank header and fictional file. Local files, browser history, extensions, screenshots, shared computers and small counts can still carry disclosure risks. Follow local data rules. No source file is needed to try the example. The aggregate report cannot verify the roster.

## Check or rebuild

From this directory use `python -B -S build.py` to compare the current page to the bundled sources. Add `--write` only to replace the generated file. The builder reads these sources, includes only the selected numerical columns and synthetic example and hashes the inline script for the page's security policy.

From the project root `python -B -S validation/next/replay.py --node` runs the numerical checks and dependency-free JavaScript comparisons. An optional `node validation/next/tool/browser.cjs` uses Playwright and Chromium. Set `OCT_CHROME` to use an existing Chrome executable. It opens the local file in an offline context, checks both examples, invalid inputs, the file controls, local calculations and layouts from 320 to 1260 pixels, and rejects unexpected requests or persistent web storage. It does not submit actual research records.
