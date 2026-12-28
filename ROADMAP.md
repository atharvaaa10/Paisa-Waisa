# Paisa Waisa roadmap

**Working name:** Paisa Waisa. **Tagline:** Global finance news, with the market impact explained. The name is provisional.

Paisa Waisa is an English-language publication for readers who want to know what happened in global finance, how it could matter for markets, and what to watch next. The initial cash budget is $0. Start with a small set of official feeds and extend coverage after proving the publishing workflow.

**Status:** Phases 1 and 2 are complete in the workspace. The site is available locally and the collector passed two live runs. The scheduled workflow activates once it is on the default branch of a GitHub repository with Actions enabled. Public setup is Phase 3.

| Phase | Work | Exit criteria |
| --- | --- | --- |
| 0. Product and system design | Set the reader experience, free-tier scope, architecture, sourcing policy, and build order. | The five planning documents agree on the first milestone and launch constraints. |
| 1. First complete edition | Build the local public site, story layout, and digest preview. Curate three real stories spanning at least two regions, with original source links and market context. | The homepage, all three story pages, and the digest preview build locally from the same reviewed content. Source links and both mobile and desktop layouts are checked. |
| 2. Scheduled collection | Add the Fed, ECB, and RBI adapters. Normalize entries, mark updated releases, deduplicate, and produce an editorial queue. Evaluate SEC EDGAR as the first filings adapter. | A live run collects from the three baseline institutions. Fixture checks cover duplicates, updates, and a feed outage. A second run over identical input produces the same story identifiers. |
| 3. Public website | Publish on GitHub Pages, activate the collection workflow in GitHub, and establish corrections and recovery procedures. | An anonymous reader can open the public site, filter stories, and follow sources. A failed collection leaves the last deployed edition accessible. A reviewed correction rebuilds the site at the same story URL. |
| 4. Email pilot | Connect the hosted signup, review and send a digest, and check opt-in, unsubscribe, links, and send tracking. | Verify a test send and unsubscribe end to end. Release the first digest to opted-in pilot readers only after sender eligibility and account setup are confirmed. |
| 5. Coverage and reliability | Review a week of pipeline runs. Prioritize missing regions and categories. Add provider-approved market data or more automation where the evidence supports it. | Record the coverage gaps, missed or delayed runs, and readers' feedback. Choose the next source or workflow change based on those findings. |

## Beyond the first release

- Extend source coverage through the Americas, Europe, Asia-Pacific, the Middle East, and Africa in manageable batches. Add filings, payments and fintech announcements, enforcement actions, and investor warnings region by region.
- Evaluate end-of-day price moves before intraday alerts. Add a price-driven feature after confirming the source permits its intended web and email use and supplies timestamps, currency, and delay information.
- Consider assisted drafting after there is a reviewed set of stories to evaluate against. Require each factual claim to be traceable to evidence before publication.

## Planning documents

- [Product requirements](PRD.md) define the audience, site, digest, and launch scope.
- [Architecture](ARCHITECTURE.md) defines how collection, review, deployment, and email work together.
- [Data and editorial policy](DATA_AND_EDITORIAL_POLICY.md) defines sourcing, market explanations, and corrections.
- [Implementation plan](IMPLEMENTATION_PLAN.md) breaks each phase into build tasks and verification checks.
