# Paisa Waisa data and editorial policy

## Source registry

| Source | Region and use | Rollout |
| --- | --- | --- |
| [Federal Reserve RSS](https://www.federalreserve.gov/feeds/feeds.htm) | Americas. Monetary policy, banking supervision, and regulation. | Phase 2. All press releases, 14-day lookback. |
| [European Central Bank RSS](https://www.ecb.europa.eu/home/html/rss.en.html) | Europe. Monetary policy and official announcements. | Phase 2. Press releases and related material, 14-day lookback. |
| [Reserve Bank of India RSS](https://rbi.org.in/Scripts/rss.aspx) | Asia-Pacific. Central bank announcements, notifications, and payments policy. | Phase 2. Press releases, seven-day lookback. Timezone-free dates are interpreted in India Standard Time. |
| [South African Reserve Bank RSS](https://www.resbank.co.za/en/home/quick-links/rss-feeds) | Africa. Monetary and markets operations, economic indicators, and official publications from South Africa. | Phase 5. Publications feed, 14-day lookback. |
| [SEC EDGAR feeds](https://www.sec.gov/about/rss-feeds) and [developer guidance](https://www.sec.gov/about/developer-resources) | Americas. Public filings and IPO milestones. | Form-filtered RSS is a viable next source. Add it after the filing filters and the publisher's automated-access requirements are configured. |
| [FCA Warning List](https://www.fca.org.uk/consumers/warning-list-unauthorised-firms) and [OFAC Recent Actions](https://ofac.treasury.gov/recent-actions) | Europe and Americas. Investor warnings, enforcement, and sanctions with a clear financial link. | Manual sourcing first. Consider scheduled adapters in Phase 5. |
| Company investor relations, exchange notices, and original fintech announcements | Company results, corporate actions, and fintech launches. | Manually verify when relevant. Add adapters according to coverage gaps. |

When adding an automated source, document the publisher, endpoint, coverage, approved fields, access conditions, and polling interval. Start with permitted metadata and original source links. Write summaries in our own words. Article bodies, provider images, raw quote streams, and paid content require permission for the intended use before they can appear in the site, email, or public repository. Keep stock quote rights, delay, and attribution in the source registry for any market-data integration. [Example market-data licensing terms](https://twelvedata.com/terms)

For the next filings adapter, use EDGAR's Latest Filings feeds filtered by form. Evaluate S-1 and F-1 registration statements and handle amendments as their own filing type when grouping developments. Send an identifying User-Agent with a project contact and stay within SEC fair-access limits. Check the filing's purpose before describing a registration as an IPO event. [SEC EDGAR access guidance](https://www.sec.gov/search-filings/edgar-search-assistance/accessing-edgar-data)

## Selecting stories

Check evidence before ranking. A single primary source can establish what that source formally announced. For a disputed claim or an explanation of a market move, seek corroboration and attribute interpretations to their source. Prefer stories with a material financial effect, a recent development, and a clear reason the reader should care. Consider geography and topic coverage when selecting a digest, without filling a slot with a weak story.

## Story format

1. **What happened.** State the event, who confirmed it, when it happened or was announced, and the relevant figures with units, currency, or reporting period.
2. **Why it matters.** Explain who could be affected and how. Attribute commentary and make conditional impact explicit. When an observed move is reported, include the quoted window and source. A price move following an announcement establishes sequence on its own. A causal explanation needs evidence or clear attribution.
3. **What to watch next.** Give a specific upcoming decision, filing, data release, result, or measurable development. Use a date when the source confirms it.
4. **Sources and updates.** Link the original source and any supporting evidence. Show the published date and disclose material corrections.

| Story type | Checks before publication |
| --- | --- |
| IPO | Check the market, company, filing type, and milestone. Distinguish filing, confirmed terms, pricing, listing, postponement, and withdrawal. |
| Market move | Confirm the symbol or index, exchange, currency, direction, percentage or other unit, and measurement window. Record quote time and delay when applicable. Attribute any market explanation. |
| Central bank | Check the decision, previous and new rate where relevant, effective date, and whether a statement describes the decision or signals future policy. |
| Fintech or banking | Check whether the announcement is a proposal, pilot, limited rollout, or launch. Mention affected users or businesses and the relevant jurisdiction. |
| Fraud or enforcement | Use the language and status in the regulator's notice or public filing. Distinguish allegations, warnings, settlements, and findings. Clearly name the authority and jurisdiction. |
| Geopolitics | Tie the event to a specific channel such as commodity supply, shipping costs, payments, tariffs, or borrowing costs. State which effects have been observed and which depend on future developments. |

## Publish, hold, or correct

- **Publish** when someone has reviewed the evidence, the financial link, and the formatting. The website can publish a single worthwhile story. Send a digest only when three to five reviewed items qualify.
- **Hold** when the underlying event, important number, allegation status, or financial link is unverified. Save the reason for editorial follow-up and exclude the item from the digest.
- **Correct** material errors at the original story URL with a dated note that explains the change. Update the archive and send a correction to the affected mailing audience if the original newsletter contains a material error. A provider send or draft ID should be checked before retrying any distribution.
