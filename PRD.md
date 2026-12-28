# Paisa Waisa product requirements

## Product and audience

Paisa Waisa helps readers catch up on global finance and understand how an event could affect companies, consumers, or markets. The primary reader follows financial news casually, understands basic market terms, and wants a short explanation with a way to check the original source. The initial edition is in English, with a region filter so readers can find developments beyond their home market.

## Reader experience

| Priority | Requirement | Acceptance criteria |
| --- | --- | --- |
| Must | Public homepage with latest news | Browsing requires no login. The page shows a top story and a list of recent stories. Cards show topic, region, publication time, and a short explanation. Dates display an explicit timezone. |
| Must | Filter and browse | Readers can combine topic and region filters, clear them, and see an actionable empty state. The latest stories and their links are readable with JavaScript disabled. |
| Must | Source-linked story pages | Each story has a stable URL, one or more source links, and sections for what happened, why it matters, and what to watch next. Reported market reactions and possible effects are distinguishable in the copy. |
| Must | Digest and archive | An issue groups three to five reviewed stories when enough qualify. An issue page and email preview use the same story references. Each email item links to its public story. |
| Must for email pilot | Newsletter signup | Visitors can opt in through a hosted subscription form. Require email confirmation and verify unsubscribe. Readers can reach the site and archive without subscribing. |
| Must | Visible updates and corrections | A material correction explains what changed and when. Return visitors can reach the corrected story through its original URL. |
| Later | Reader preferences and price alerts | Evaluate topic subscriptions, watchlists, intraday alerts, and multilingual editions after reviewing pilot usage and data rights. |

## Editorial scope

- **Markets and companies:** earnings, material announcements, and significant reported moves in equities, rates, currencies, commodities, or indices.
- **IPOs and filings:** draft or initial filings, confirmed terms and dates, changes, withdrawals, and trading debuts. Use the actual milestone in the headline and summary.
- **Economy and central banks:** rate actions, policy signals, and market-moving economic releases.
- **Fintech and banking:** payments, financial infrastructure, bank developments, and technology launches with a meaningful financial effect.
- **Fraud and enforcement:** investor alerts, regulator actions, and major reported fraud cases, with clear attribution and status.
- **Geopolitics:** include a story when it has a concrete connection to finance, such as sanctions affecting settlements or trade measures affecting costs.

For the public pilot, cover selected sources across the Americas, Europe, and Asia-Pacific. The homepage describes the feed as curated and shows when the published content was last updated. Daily email is a target cadence when sufficient reviewed stories are available.

## Definition of a successful pilot

- Every pilot story has an attributable source and a clear explanation of the financial link. When the link is speculative, the copy identifies it as a possible effect and names what would confirm it.
- The same issue reads correctly on the website and in an email preview. Thin news days may have new web stories without a digest.
- Readers can browse, filter, and follow sources on mobile and desktop. A test subscriber receives the digest and can unsubscribe.
- Review at least one week of attempted collection before expanding. Record successful runs, delays, failed sources, rejected candidates, and what readers found useful. Use the provider's delivery and bounce data if available. The pilot can run without installing visitor trackers.

Implementation sequence and launch gates are in the [roadmap](ROADMAP.md). The [editorial policy](DATA_AND_EDITORIAL_POLICY.md) defines the publication rules for each story type.
