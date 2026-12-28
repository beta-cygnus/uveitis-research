# Which recording checks changed the answer?

**An additive error big enough on paper can be impossible on the actual trace.** The [B416 right-eye result](../pig/README.md) is the clearest example. The [earlier model](../../calibration/bridge/Inputs.md) allowed an 8.5001 µV change in shared reference at the strongest step. With the same assumptions, a displacement along the displayed line of about 1.30 ms at follow-up can produce that much. But it puts the mark on the rising slope. Searching for a displayed local minimum within four milliseconds cannot supply the required movement, including the specified rounding checks.

Keep the signal baseline and b-peak **crosses** fixed for that test. At step 6 those crosses sit one displayed quantum above their nearby curve vertices. The sensitivity applies to the a-mark with those references and the printed distances. Altering all three references is a different model. These are repeated minipig recordings, not a direct result in mouse uveitis.

In a separate [open example exam](../markers/README.md), four records provide three or four trials apiece. The deepest nearby sample was always 0.5 ms earlier than the imported trough, a 0.28–3.53 µV amplitude change. Changing the positive peak on the same recordings could produce a larger apparent trough term. Splitting the trials makes a model that absorbs all differences into gain and a shared offset return offsets up to 41.07 µV. That is a difference between averages of trials, not observed reader error. Recheck the waveform before accepting a fitted offset.

## Voltage scale in a related mouse study

[Zhu, Shayan, Huckfeldt and Chen (2025), Figure 3A](https://pmc-oa-opendata.s3.amazonaws.com/PMC12060075.1/PMC12060075.1.pdf#page=6) give group-mean absolute dark-adapted amplitudes in chronic uveitis. They used an Espion system with gold wire loop and the same a and b definitions. The caption identifies 24.1 cd·s/m² for the representative traces. We do not infer identical acquisition settings for all underlying group summaries. Their week 0 is already a chronic cohort. It is not the pre-disease reference in Shayan. Authors overlap.

| Week-0 group, from top | a, µV | b, µV | b−a, µV | b−a range allowing ±6 pixels |
|---|---:|---:|---:|---:|
| First | 132 | 275 | 143 | 127–160 |
| Second | 120 | 281 | 161 | 145–177 |
| Third | 126 | 240 | 113 | 97–129 |

This is the right-hand **group** plot at week 0, not a measurement of the illustrative waveforms at left. Equal contributing observations and weights are needed to interpret the difference as a mean peak. [Previously checked unit and attrition limits](../../../../zhu/README.md) still apply. Readings use approximate centers of the week-0 markers and axis ends on the original 3,417 × 4,487 image, origin at top left. An independent read gave approximately 144, 161 and 114 µV. [Coordinates and endpoint checks](size.py) reproduce both the nominal conversion and sensitivity. Run `python -B -S size.py` here. The optional `--pdf PATH` checks the version only.

A [different control illustration](../comparable/README.md) shows about 950 µV at the same nominal stimulus. [Independent normal mouse controls](../scales/README.md) at a different strength span 117–556 µV. These radically different reference scales explain why any fixed percentage needs to be paired with the actual baseline. Do not pool these selected studies into a reference interval.
