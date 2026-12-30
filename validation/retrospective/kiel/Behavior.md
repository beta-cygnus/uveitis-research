# Day-18 acuity rose from day 13 but fell short of day 10

All eight EAU eyes with day 18 measurements had lower grating acuity than on day 10. Against day 13, the **average change was positive even after omitting any one of the four mice**. The apparent advantage of eyes with falling fundus scores was more sensitive to which mice remained.

This is a paired behavioral comparison in [Markus Stöcker’s Kiel dissertation, appendix, PDF pp. 78–84](https://macau.uni-kiel.de/servlets/MCRFileNodeServlet/macau_derivate_00005086/Dissertation_MSt%C3%B6cker_2022.pdf#page=78). It measures directional visual behavior, with no electroretinogram or independent lesion endpoint in those rows.

## Can an eye be followed?

The source assigns responses to an eye by [stimulus direction](https://macau.uni-kiel.de/servlets/MCRFileNodeServlet/macau_derivate_00005086/Dissertation_MSt%C3%B6cker_2022.pdf#page=16). The observer was [unmasked](https://macau.uni-kiel.de/servlets/MCRFileNodeServlet/macau_derivate_00005086/Dissertation_MSt%C3%B6cker_2022.pdf#page=59). Across both cohorts, mouse, side and visit identify 147 distinct records in 39 eyes. Acuity differs in 40 of 71 bilateral mouse-visits. Among the 57 bilateral visits with numerical contrast thresholds in both eyes, 17 differ. That rules out uniform copying of an animal value to its two eyes. It does not establish independent responses.

One control eye was [excluded for a pre-existing opacity](https://macau.uni-kiel.de/servlets/MCRFileNodeServlet/macau_derivate_00005086/Dissertation_MSt%C3%B6cker_2022.pdf#page=30). The EAU roster [narrows by design](https://macau.uni-kiel.de/servlets/MCRFileNodeServlet/macau_derivate_00005086/Dissertation_MSt%C3%B6cker_2022.pdf#page=33) from 32 to 32, 24, 16 and 8 eyes. The first visit is called day 0 in the results and day 1 in the legend. Neither comparison below uses it. We retain the same eight eyes at days 10, 13 and 18. Their maximum day 18 acuity is 0.397 cycles per degree (cpd), matching [Table 7](https://macau.uni-kiel.de/servlets/MCRFileNodeServlet/macau_derivate_00005086/Dissertation_MSt%C3%B6cker_2022.pdf#page=36) despite 0.519 in the following prose.

## Animal weighting and censoring

Use a strictly lower **raw fundus score** from day 13 to day 18. Four eyes in three animals qualify. Four eyes in three animals do not, including ties. Two animals contribute to both subsets. Hold these memberships fixed for the earlier acuity comparison. The [fundus scale](https://macau.uni-kiel.de/servlets/MCRFileNodeServlet/macau_derivate_00005086/Dissertation_MSt%C3%B6cker_2022.pdf#page=24) includes retinal abnormalities. A lower grade alone cannot identify a fall in inflammation independent of injury.

Average changes within animal in each subset, then weight the represented animals equally. An acuity code of zero means below 0.061 cpd. Allow each such value independently anywhere from 0 to 0.061, including the upper endpoint for conservative bounds. All other printed readings stay fixed. Gap means average change in the lower-score subset minus that in the other subset.

| Acuity interval | Eyes | Full bound (cpd) | Range over whole-mouse omissions (cpd) |
|---|---|---:|---:|
| Day 13 to 18 | All | +0.0650 to +0.1260 | +0.0205 to +0.1832 |
| Day 13 to 18 | Lower score | +0.1068 to +0.1882 | +0.0610 to +0.2518 |
| Day 13 to 18 | Other | +0.0155 to +0.0765 | −0.0533 to +0.1375 |
| Day 13 to 18 | Gap | +0.0303 to +0.1727 | −0.0307 to +0.2135 |
| Day 10 to 18 | All | −0.1949 to −0.1796 | −0.2395 to −0.1275 |
| Day 10 to 18 | Lower score | −0.2345 to −0.2142 | −0.2905 to −0.1533 |
| Day 10 to 18 | Other | −0.2240 to −0.2037 | −0.3055 to −0.1375 |
| Day 10 to 18 | Gap | −0.0308 to +0.0098 | −0.0868 to +0.0913 |

Numbers are rounded. Each deletion removes one mouse from both subsets together and recalculates weights. Two of four deletions allow either sign for the day 13 gap. For the day 10 gap, three deletions each give a strictly negative range and one a strictly positive range. No individual day 10 deletion contains zero. Among the four lower-score eyes three moved from below detection to measurable acuity. The fourth was below detection twice, leaving its direction unknown. These ranges describe sensitivity to censoring and selection, without accounting for measurement error or population sampling.

## Contrast availability changes the comparison

[Results on contrast, PDF pp. 39–40](https://macau.uni-kiel.de/servlets/MCRFileNodeServlet/macau_derivate_00005086/Dissertation_MSt%C3%B6cker_2022.pdf#page=39) explain that the acuity needed for a contrast measurement was often unavailable. Code 777 means untested. Code 999 means no detection at the stated limit. Neither supplies a numerical threshold. Of 18 EAU records coded 999, 17 also have acuity below detection. A higher measurable contrast threshold means poorer contrast sensitivity.

- Day 13 has two numerical thresholds in 16 EAU eyes. Day 18 has six in eight eyes. Just two eyes have thresholds on both dates. Neither has a lower fundus score. One threshold improved and one was unchanged.
- Day 10 and day 18 have six paired thresholds. Five worsened and one was unchanged. The three reportable pairs in the lower-score subset all worsened.

The [failed-test analysis](Contrast.md) tests two ways of handling the unmeasured thresholds. The archive can show recovery of the ability to report a threshold. It cannot quantify a contrast improvement from an unmeasurable day 13 value.

Run `python -B -S behavior.py` to display the frozen bounds. With pypdf installed, `python -B behavior.py --pdf Stoecker.pdf` checks the document and independent reading hashes, recomputes the bounds with fractions and verifies paired counts. [The checker](behavior.py) exports no individual rows.
