# Fee verification notes (2026-12-05)

Method: for each of 51 jurisdictions, read the statute/rule/state notary page (via curl, WebFetch or search-tool quotes of the official page) and recorded the figure and unit in `data/fees.json`.
Cross-check source: NNA "2026 Notary Fees By State" (last updated Sep 16, 2026), https://www.nationalnotary.org/knowledge-center/about-notaries/notary-fees-by-state

Result: 49 verified, 1 partly verified (MN), 1 unverified (VT).

Corrections vs. my first-guess citations (several well-known "fee" cites were wrong; the table uses the correct ones):
- GA fee is O.C.G.A. § 45-17-11 (not 45-17-8). IN is IC 33-42-14-1. MI is MCL 55.285(7). MN is Minn. Stat. § 357.17. MS is § 25-34-9 + SOS Rule 9.1. MO is RSMo § 486.685. NE is § 33-133. PA is 57 Pa.C.S. § 329.1 / 4 Pa. Code § 167.3. WA is WAC 308-30-220. WV is § 39-4-30. WI is § 140.02(9)(e). UT is § 46-1-12. DE is § 4311. DC is § 1-1231.23 (Mayor's rule, $5 per ONCA FAQ). TN is § 8-21-1201.
- CT: $10 effective July 1, 2026 (Public Act 26-81); many third-party pages still say $5.

Sites that block this box's curl (403/000): leginfo.legislature.ca.gov, ltgov.alaska.gov, ilga.gov, mass.gov, nysenate.gov, justia, sos.tn.gov, maine.gov. Those were read through WebFetch/search quotes or a public mirror; the links in the table go to the official page where one exists.

Open items for later nights: find an official Vermont statement on notary fees; confirm Minnesota's acknowledgment fee (Minn. Stat. § 357.17(6) defers to other officers' fees; possibly Minn. Stat. ch. 357 for deed acknowledgments); read DC Mayor's rule (17 DCMR § 2425) directly; re-check every row each quarter.
