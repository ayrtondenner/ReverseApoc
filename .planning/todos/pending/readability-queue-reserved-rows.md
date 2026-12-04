---
title: The readability queue does not leave reserved rows out
created: 2026-12-04
area: driver
files: tools/reverseapoc/driver.py (readability_source, left_out_sets)
source: held-v2 tooling batch (2026-11-25), two gaps the agent flagged and did not build
---

# A readability night can name a reserved row's unit

**Why.** The matching queues drop reserved rows (`_left_out`, driver.py), but
`readability_source` has no such filter. A readability session renames and comments a matched
unit; a held set's rows are unmatched until `--land-held`, so today the gap is mostly moot, but
a unit that holds both a matched function and a reserved row could be edited mid-benchmark,
changing the C a held session sees.

The other flagged gap, a typo in config/benchmarks/reserved.txt silently reserving nothing, is
already closed: `reserved_sets` refuses the drive on a name with no file (checked 2026-12-04).

**Do.** Test first: a readability night leaves out any unit that holds a reserved row (or says
why that is unnecessary), then filter in `readability_source`.

**Done when.** The test passes, or the todo is closed with the reason it cannot happen.
