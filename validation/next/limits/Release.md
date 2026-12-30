# Verification of the public Bristol package

**The public candidate was downloaded without credentials and checked before packaging.** The [checked source](https://github.com/beta-cygnus/uveitis-research/tree/d2814e9c1645a20fed38652efc0978448d2f450d) contains 1,209 files. The anonymous ZIP, Git archive and tracked inventory agreed on all file paths and every file byte. The release completion record and final graph are written after this check. A released package should always be compared with the commit named by its own tag.

## Reproduce the check

* Download the [candidate revision](https://github.com/beta-cygnus/uveitis-research/archive/d2814e9c1645a20fed38652efc0978448d2f450d.zip) or use a local checkout. Compare relative paths and contents after removing only the generated root directory. GitHub can repack ZIP metadata. The archive checksum below identifies this download.
* From the source folder open [the verification instructions](Checks.md). The combined run passed 81 commands, including the 75-command analysis and six additional checks. The companion worksheets cover 144 and 60 browser layout cases. Run [the timing verifier](ReleaseTiming.md) separately to check the 15 recorded runs.
* The lab kit contains the two new worksheets, two older comparison tools, a starting guide, three lab notes, a graph and two fictional input tables. The research archive contains the complete source. Each ZIP has its own SHA-256 manifest. Verify every payload path and hash after extraction, including the files in nested directories.
* Keep all local records separate from the public project. The downloadable examples contain no original Shayan eye linkage. [The three external questions](../../PLAN.md) stay open regardless of software checks.

Candidate commit `d2814e9c1645a20fed38652efc0978448d2f450d`. Anonymous source archive SHA-256 `a647bc838c30b101420cf023965a497b9529f1752c66b03b2fb748e318c6cc46`.

[Lab guide](../../../START-WAVES.md) · [Decision limits](README.md) · [Source record](recheck/README.md) · [Task history](../../../TASKS.md)
