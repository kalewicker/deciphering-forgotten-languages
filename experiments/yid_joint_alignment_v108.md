# E108 tests joint alignment between candidate 04's fixed exact anchors

Use the frozen E106 extraction and all 30 candidate 04 English queries,
including the 12 exact anchors and 18 misses. Use E107's anchor gaps and
unit-cost Levenshtein distance over the same letter-token view. An admissible
near span is a nonempty contiguous source span entirely inside its query's
gap with distance at most floor(query length / 5). Retain all such spans and
their exact distances. For a second view restrict the admissible spans to
those attaining the query's saved E107 minimum gap distance.

In each view find the maximum number of missed queries that can be assigned
spans in package order with no source overlap, keeping all 12 anchors fixed.
Allow skipped queries and gaps in the source. Use half-open token intervals,
so one interval may start where the preceding interval ends. Solve each
anchor gap separately. For each assigned count, keep the partial solution
whose last interval ends earliest, breaking equal end positions by
lexicographic order of the retained witness tuples (ordinal, start, end,
distance). Report the resulting maximum, one witness chain and unassigned
ordinals. A reported witness does not establish uniqueness.

Freeze this code and the evidence before evaluation. Independently verify
the maximum in each gap using a suffix-based free-prefix edit search and
check saved span distances with ordinary global distance. The diagnostic
uses the already exposed chapter and post. It supplies no new exact matches,
replication eligibility, pairing scores, or semantic judgments.
