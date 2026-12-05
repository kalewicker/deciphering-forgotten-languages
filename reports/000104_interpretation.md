# E104 preserves the chapter save and identifies a publisher path discrepancy

The user delivered a browser save titled *Flowers, Plants, Fruits, and Trees*.
It also contains the expected work title. The HTML is 443,525 bytes and decodes
as strict UTF-8. All 22 supplied files, including companions, are preserved
locally with hashes. [Registered intake](../experiments/yid_local_intake_v104.md)

The browser saved-from marker, the document's canonical link and its Open Graph
URL agree on the same Sacred Texts chapter path. The E103 catalog cites a
different path on that host.

| Record | Path |
|---|---|
| E103 catalog locator | `/eso/sta/sta22.htm` |
| Saved-from, canonical and Open Graph | `/book/the-secret-teachings-of-all-ages/flowers-plants-fruits-and-trees` |

The registered intake required the saved-from path to agree with the catalog.
The title checks passed and the path check failed. The same-host metadata
consensus is evidence about the identity of the supplied page. Equivalence of the
two paths or their editions remains unverified. E104 performed no network
requests and stopped before the 30 English targets were loaded. Localization
counts remain unmeasured and E101 replication remains pending.

A subsequent provenance check could establish whether Sacred Texts identifies
the new path as the successor to the catalog locator. That would provide a
specific basis for deciding whether to admit the already preserved save.

Verification reproduced the metadata discrepancy from the saved HTML, checked
custody hashes and confirmed the absence of match outputs. With the local
archive, run `.venv/bin/python scripts/verify_yid_local_intake_v104.py`.
