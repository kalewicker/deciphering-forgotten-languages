# E107 diagnoses candidate 04's exact-match misses

Use E106's saved chapter extraction, original 30 English spans and exact-match
ledger. Carry forward all 12 unique token matches as fixed anchors. For each of
the 18 original misses compute the minimum unit-cost Levenshtein distance from
the full query token sequence to any contiguous source token span, first across
the whole saved representation and then between the nearest preceding and
following anchors in package order. For a missing outer anchor use the source
boundary. Tokenization is E104's frozen letter-token view. Substitutions,
insertions and deletions each cost one. A skipped source prefix or suffix
outside the chosen span costs zero. Allow an empty span at full deletion cost.

Save all minimum-cost end offsets and a witness span using the earliest end
and then earliest start across optimal paths. Record gap bounds, distances and
query lengths. Define a small-edit hit as a nonempty witness needing edits on
at most 20% of the query token count. This descriptive threshold was selected
for this diagnosis. Report whole-source and anchor-gap counts, including empty
gaps and any tied best endings. Use the 12 original exact matches as positive
controls for the whole-source distance and offsets. A near hit inside a gap
is consistent with local wording changes. A hit elsewhere or a large minimum
distance leaves the text relationship unresolved. Shared wording and chance
matches can contribute, especially in the whole-source search.

Freeze inputs and the diagnostic before running it. Check distances independently
with a reversed pattern and source, and check each witness by ordinary global
distance. There is no new source, pairing run, or admission decision in this
diagnostic. E106's exact counts and failed feasibility decision stand.
