# Fee verification notes (2026-12-05)

Method: for each of 51 jurisdictions, read the statute/rule/state notary page (via curl, WebFetch or search-tool quotes of the official page) and recorded the figure and unit in `data/fees.json`.
Cross-check source: NNA "2026 Notary Fees By State" (last updated Sep 16, 2026), https://www.nationalnotary.org/knowledge-center/about-notaries/notary-fees-by-state

Result: 49 verified, 1 partly verified (MN), 1 unverified (VT).

Corrections vs. my first-guess citations (several well-known "fee" cites were wrong; the table uses the correct ones):
- GA fee is O.C.G.A. § 45-17-11 (not 45-17-8). IN is IC 33-42-14-1. MI is MCL 55.285(7). MN is Minn. Stat. § 357.17. MS is § 25-34-9 + SOS Rule 9.1. MO is RSMo § 486.685. NE is § 33-133. PA is 57 Pa.C.S. § 329.1 / 4 Pa. Code § 167.3. WA is WAC 308-30-220. WV is § 39-4-30. WI is § 140.02(9)(e). UT is § 46-1-12. DE is § 4311. DC is § 1-1231.23 (Mayor's rule, $5 per ONCA FAQ). TN is § 8-21-1201.
- CT: $10 effective July 1, 2026 (Public Act 26-81); many third-party pages still say $5.

Sites that block this box's curl (403/000): leginfo.legislature.ca.gov, ltgov.alaska.gov, ilga.gov, mass.gov, nysenate.gov, justia, sos.tn.gov, maine.gov. Those were read through WebFetch/search quotes or a public mirror; the links in the table go to the official page where one exists.

Open items for later nights: find an official Vermont statement on notary fees; confirm Minnesota's acknowledgment fee (Minn. Stat. § 357.17(6) defers to other officers' fees; possibly Minn. Stat. ch. 357 for deed acknowledgments); read DC Mayor's rule (17 DCMR § 2425) directly; re-check every row each quarter.

## 2026-12-06 Chase notary (/free/chase-notary/)
Raw downloads in research/src/chase/ (gitignored). Read on 2026-12-06:
- https://www.chase.com/content/dam/chase-ux/documents/digital/resources/general_products_and_services_offered_at_branches.pdf : "Notary Services" in list "GENERALLY OFFERED as of 12/31/2025"; full-service vs Companion branches; "no material differences in the cost of services at Chase branches"; hours wording.
- https://www.chase.com/personal/banking/education/basics/what-are-notary-services : generic ("banks may provide them for free to their account holders"; "availability can differ by location"; ID varies by state; signing beforehand "may make it invalid").
- https://www.chase.com/content/dam/chase-ux/documents/personal/checking/ABSF-en.pdf (effective 11/15/2026): no notary line in fee schedule. Deposit account agreement PDF: 0 mentions of "notar".
- Old guessed URLs chase.com/personal/branch-services/notary etc. are 404; Chase has no notary FAQ page. Cross-check: usanotary.net and erranddesk.com (Oct-Nov 2026) reach the same conclusion (no published price/eligibility).

## 2026-12-09 Holiday hours (/open/notary-holiday-hours/)
Raw downloads in research/src/holiday/ (gitignored). Read on 2026-12-09:
- federalreserve.gov/aboutthefed/k8.htm: Christmas Day Dec 25 (2026), New Year's Day Jan 1 (2027); Dec 24/31 not listed. Last update July 8, 2026.
- Chase cco_la_holidays.pdf: "generally closed" Jan 1 and Dec 25 in 2026/2027; Columbus Day branches open.
- wellsfargo.com/help/locations/: closed list incl. Christmas Day, New Year's Day; "some locations may have reduced hours around the holidays (for example: Christmas Eve)"; locator > "Services and Information".
- bankofamerica.com/help/financial-center-faqs/: holiday list still headed "2024" (stale on BofA's side) incl. Jan 1 and Dec 25.
- ups.com holiday-shipping-schedule (WebFetch; the PDF returns a 30-byte bot stub to curl): Dec 24 "The UPS Store locations are open"; Dec 25, Dec 31, Jan 1 "may be closed. Check with your local store".
- theupsstore.com/store-services/notary-services: participating locations; many don't do I-9 or wills; online appointments at 3,900+ locations; witnesses not at all stores.
- FedEx 2026_Holiday_Operations_Schedule.pdf: FedEx Office Dec 24 "Modified Hours", Dec 25 Closed, Dec 26 Open, Dec 31 "Modified Hours"; winter PDF: Dec 25 and Jan 1 "All locations and operations are unavailable".
- office.fedex.com/default/online-notary: online only ("Documents can only be notarized online on your own device"); 24/7/365; $25 single doc, $15 extra seal, $15 witness; SSN needed; not for use outside U.S.
- notarize.com: "24/7 access", "$25 for first notary seal". onenotary.com FAQ: "$25 USD" single doc one seal; "24/7 On-Demand Notaries".
Cross-check: usbankingholidays.com and bluenotary.us (Oct 2026) agree on Fed holidays and bank closures; neither used as a source.

## 2026-12-12 UPS Store (/free/ups-store-notary/)
Raw downloads in research/src/ups/ (gitignored; curl, read 2026-12-12):
- theupsstore.com/store-services/notary-services (old guesses /print/notary, /notary, /tools/notary-services redirect to page-not-found): participating locations; footer "independently owned and operated by franchisees"; notary is franchisee's employee; "Products, services, prices, and hours of operation may vary by location"; photo ID; many don't do I-9/wills; witnesses not at all stores; online scheduling 3,900+ locations; 5,600+ stores.
- Store notary pages (locations.theupsstore.com/<st>/<city>/<addr>/notary): North Oaks MN $5.00/stamp, $2.00/witness; Austin TX 1108 Lavaca $6.00/stamp, notary M-F 8-5:30, Sat 9-2, no staff witnesses; Morehead City NC $10.00/stamp, $2.00/witness, M-F 10-5; Chicago IL 47 W Polk "Stamps - $5 Signature - $1"; Salem MA "$17.95 per stamp and seal, $22.95 per certified copy". Prices sit in "View Pricing" block (separate "$" and amount nodes).
- 5 ILCS 312/3-104(e) itemized receipts: ilga.gov 500 to WebFetch/curl; text from search-tool quote of ilga.gov + Justia + FindLaw (identical). 14 Ill. Adm. Code 176.540 via Cornell LII (fee disclosure before act).
- Scan 2026-12-12: X searches (2 calls) and Reddit web search (2) found nothing new/urgent.
