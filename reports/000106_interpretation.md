# E106 localizes 12 of 30 proposed renderings in the saved Hall chapter

Candidate 04 fell below the registered feasibility thresholds for advancing to
passage adjudication. The saved Sacred Texts chapter contained **8 of 30** full
renderings after whitespace collapse and **12 of 30** unique consecutive
letter-token matches. All 12 unique token spans were disjoint and in package
order. [Registered protocol](../experiments/yid_localization_v106.md)

| Measurement | Observed | Required for advancement |
|---|---:|---:|
| Full matches after whitespace collapse | 8/30 | Descriptive |
| Unique letter-token matches | 12/30 | 24/30 |
| Maximum mutually disjoint unique matches | 12 | 22 |

All 30 queries met the eight-token minimum. Eighteen had no exact token
occurrence and zero had multiple token occurrences. No unique spans overlapped
or backtracked. The token comparison disregards case, punctuation, digits and
other nonletter delimiters. These counts apply to the single preserved HTML
representation and the two specified views. They do not distinguish adapted
wording, selection of other passages, and differences between editions.

The provider-reported redirect from E105 supplied the documented destination
for the new intake. The save's chapter and work titles, saved-from marker,
canonical URL and Open Graph URL passed the new gate. Edition equivalence
remains open. The entire extracted string was saved and hashed before reading
the 30 package English spans. A separate verification reconstructed every
occurrence with overlapping regular-expression searches and confirmed the
disjoint count with dynamic programming.

This localization attempt closes below threshold. Candidate 04 has no admitted
replication panel. E101's Burton development result stands separately, with
zero new pairing scores and semantic benchmark capacity at 0/4. E103's 403,
E104's path-gate outcome and E105's provider evidence are preserved.

With the local archive, run
`.venv/bin/python scripts/verify_yid_localization_v106.py` to replay the checks.
