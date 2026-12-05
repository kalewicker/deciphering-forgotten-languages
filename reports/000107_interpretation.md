# E107 finds close wording for 13 candidate 04 exact-match misses

Thirteen of the 18 unmatched English blocks had a close span in the saved
Hall chapter between their neighboring exact matches. The diagnostic defines
close as a contiguous span requiring edits to at most 20% of the query's letter
tokens. The other five exceeded that threshold. For every miss, searching the
full save gave the same minimum edit distance as searching its anchor-bounded
gap. [Registered protocol](../experiments/yid_gap_diagnostic_v107.md)

| Diagnostic result | Count |
|---|---:|
| Original exact matches reproduced as positive controls | 12/12 |
| Original misses with a close span in their anchor gap | 13/18 |
| Original misses above the edit cutoff in their gap | 5/18 |
| Original misses with tied optimal end offsets in their gap | 1/18 |

The result is consistent with local wording differences in many of the misses.
The search used case-folded letter tokens. It cannot establish whether the
differences arose from adaptation, editing, or a different edition. Each miss
was localized separately. Consecutive misses may share the same anchor gap,
so the 13 near hits do not establish a joint nonoverlapping alignment. The
20% cutoff was a new descriptive choice for this audit. E106's 12 exact token
matches and failed feasibility decision govern replication eligibility.
[Exact localization report](000106_interpretation.md)

A separate integer-only forward and reverse distance computation verified the
30 whole-source results, all 18 gap results, all tied end offsets and each
witness span. Exact text and offsets remain in the local evidence archive.
Use `.venv/bin/python scripts/verify_yid_gap_diagnostic_v107.py` with that archive.
