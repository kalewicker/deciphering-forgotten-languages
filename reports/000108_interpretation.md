# E108 fits all 13 near matches around candidate 04's exact anchors

All **13 near matches** identified individually in E107 can fit in one ordered,
nonoverlapping alignment with the **12 fixed exact anchors**. Together they
cover **25 of 30** proposed English blocks. The same maximum holds when each
near match is restricted to its individual minimum edit distance. Five blocks
remain outside the 20% token-edit cutoff in their anchor gaps. Their package
ordinals are 6, 16, 19, 27 and 29. [Registered protocol](../experiments/yid_joint_alignment_v108.md)

| Search within the six anchor gaps | Maximum jointly placed misses | Total with exact anchors |
|---|---:|---:|
| Any span within the cutoff | 13/18 | 25/30 |
| Spans at each query's minimum distance within the cutoff | 13/18 | 25/30 |

The diagnostic accounts for the full query in each contiguous source span.
It allows unused source text between blocks. There are 513 admissible spans
across the 13 individually eligible queries. The witness chain gives one
alignment and leaves span uniqueness open. The result supports ordered wording
correspondence in the saved transcription and leaves the origin of the wording
differences unresolved.

The diagnostic inherits the 20% cutoff from E107. E106's 12 unique exact
token matches still govern replication eligibility. Candidate 04 has no
admitted replication panel or pairing score. [Exact localization](000106_interpretation.md)

A backward, free-prefix edit-distance calculation independently reproduced
both joint maxima and verified the distances of all 513 retained spans.
The ledger with exact offsets and witness chains remains in the local evidence
archive. Replay with `.venv/bin/python scripts/verify_yid_joint_alignment_v108.py`.
