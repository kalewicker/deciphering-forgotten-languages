# E104 localizes candidate 04 using the supplied chapter save

Register the user-supplied HTML as a new documented intake of the exact E103
chapter. Preserve the HTML and regular companion files without decoding or
executing them. The HTML byte ceiling is 16 MiB. Source provenance is the user's
identification of the file as the requested page. Record browser origin metadata
if present, require any explicit saved-from URL to agree with the E103 locator
after normalizing scheme to HTTPS and treating a www prefix as equivalent, and
require chapter and work title evidence compatible with the Hall citation. A
missing saved-from marker does not invalidate the user's identification. Record
that status. The representation is a browser save. No remote access is involved.

Inherit E103's whole-representation search, strict UTF-8 HTML extraction using
BeautifulSoup/html.parser, excluded subtrees, 30 English spans and matching
rules. Freeze the extracted string before loading targets. Count all overlapping
exact occurrences by start position in both views. Report unique token spans,
overlap and ordering. Compute the maximum number of mutually nonoverlapping
unique spans by choosing the earliest ending interval at each step. Require
at least 22 such spans and at least 24 unique token matches of 30. The token
minimum is eight. Offsets are half-open code-point positions in the whitespace
view and half-open token positions in the token view.

Stop after intake, one comparison if admitted, and verification. The source gate
supports a later native-text and passage adjudication step if met. Pairing
replication and semantic evaluation are outside this step.
