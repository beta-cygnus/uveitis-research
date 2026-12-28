# Verify the two local calculation engines

From the project root run `node window/parity.cjs`. Set `PYTHON` to an installed Python executable if needed. The default is `python` on Windows and `python3` elsewhere. Only Node and Python standard libraries are required.

The checker generates fictional strings locally, passes them to [report.js](report.js), and gives [report.py](report.py) equivalent CSVs in temporary directories. It checks entire aggregate results including exact fractions for 44 cases and expects both engines to reject 48 invalid inputs. Cases cover field matching, masking, incomplete reads, lost-view code 5, thresholds, optional files, missing observations, row order, paired eyes, decimals and explicit missing amplitude categories. No input paths are accepted.

Use `node window/parity.cjs --large` for two additional cases. The first contains 25,000 eyes, 12,500 animals and 50,000 rows in each observation file. The second isolates rejection of 25,001 roster entries with no excess observation rows. This optional check uses more local memory. Agreement between implementations does not verify the source records or test the browser display.
