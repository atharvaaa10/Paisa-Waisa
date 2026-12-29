# Paisa Waisa architecture

## Deployment design

Astro generates static HTML for the public site. A Python command collects and normalizes feed items. Reviewed content lives in version control and both the site and the digest preview render from it. The first release needs no persistent application server, database, or paid model. The newsletter platform retains the subscriber list.

```mermaid
flowchart LR
    A[Official RSS and public filings] --> B[Scheduled Python collector]
    B --> C[Candidate snapshot and source health]
    C --> D[Editorial review]
    D --> E[Versioned stories and issues]
    E --> F[Astro build]
    F --> G[Public site on GitHub Pages]
    F --> H[Digest preview]
    H --> I[Reviewed send through newsletter provider]
    G --> J[Hosted opt-in form]
    J --> I
```

| Component | Responsibility |
| --- | --- |
| Site | Astro with build-time content validation, static story and issue routes, and a small client-side filter. Configure the GitHub Pages repository base path during deployment. |
| Collector | Python parses RSS and Atom from configured sources. The system curl executable fetches them over HTTPS with certificate checks, a response limit, and bounded retries. Each feed has its own lookback window. |
| Candidate snapshot | The collector writes `.news/candidates.json` locally. GitHub Actions uploads the equivalent artifact for ten days. It includes source metadata, per-source counts, and each feed's newest valid release timestamp. The run summary reports queued candidates by topic and region. Use the previous successful artifact to compare runs when available. |
| Editorial review | A maintainer drafts and reviews stories using the snapshot and original sources. A merge to the default branch publishes only the reviewed content after validation. |
| Hosting and build | The website workflow checks content on pull requests and builds on `main`. It verifies generated links and assets under the Pages base path before deploying a successful build. Collection and deployment have separate workflows. |
| Newsletter | The site builds a preview and a downloadable text draft from each reviewed issue. A repository Actions variable points to the hosted opt-in page after testing. WordPress.com is the free-plan candidate for managed signup, unsubscribe, and reviewed sends. |

### Repository layout

```text
site/src/                 Astro pages, layouts, and content schemas
site/src/content/stories/ Reviewed stories
site/src/content/issues/  Ordered digest manifests
pipeline/                 Feed configuration and Python collector
config/taxonomy.json      Topic and region labels shared by the collector and site
tests/fixtures/           Representative source fixtures
.github/workflows/        Scheduled collection and GitHub Pages deployment
```

## Data contracts

| Record | Required fields | Identity and lifecycle |
| --- | --- | --- |
| Candidate | `source_id`, `event_id`, `source_url`, `title`, `published_at`, `fetched_at`, `topic`, `region`, and `change`. Keep `upstream_id` and `updated_at` when supplied. | Pair the configured source ID with the upstream entry ID, falling back to the canonical URL. Use either key to match a candidate to its prior record. Mark date-only values so readers of the snapshot can distinguish them from publisher-supplied times. |
| Story | `slug`, `headline`, `topic`, `region`, `published_at`, `what_happened`, `why_it_matters`, `what_to_watch`, `sources`. Updates include `updated_at` and material corrections include a correction note. | Use an immutable slug when an existing story changes. `sources` identifies the publisher, canonical URL, and relevant source date or observation timestamp. A story can link several candidates describing the same event. |
| Issue | `issue_id`, `title`, `published_at`, and an ordered list of three to five unique `story_slugs` for a sendable digest. | Validate references to published stories. Keep each edition's issue ID stable. A preview is produced at build time. A provider draft is reviewed and sent once per issue. |

`topic` and `region` come from shared controlled lists. Canonicalize source links by stripping known tracking parameters and fragments while retaining query parameters that identify a document. Exact deduplication uses the event ID and canonical URL. Related items from different sources can be flagged for editorial review before they are grouped into one story.

## Reliability and operational checks

- The workflow requests a run every two hours at minute 17 UTC on the default branch. Scheduled GitHub Actions can run late. The source timestamps and site update time describe freshness. Use manual dispatch to recover if a scheduled run is missed. If long inactivity disables scheduling on the public repository, use the documented re-enable procedure.
- One unavailable source records a warning and leaves successful results usable. If all configured sources fail, the collector exits with an error and can save a separate health artifact. The previous usable editorial snapshot remains available for recovery. Collection cannot trigger a public deployment.
- The weekly reliability workflow compares GitHub run times with scheduled slots and reads recent collection artifacts. It reports source health, distinct candidate coverage, and editorial release-to-publication lag.
- The build rejects schema violations, slug or issue ID collisions, duplicate or broken issue references, invalid date ordering, and invalid source URL syntax. Editorial review checks whether external links work and support the story. Deploy only a successful build.
- A correction uses a normal reviewed content change. A bad deployment can be rolled back with a revert and rebuild. Publishing the site and sending mail are separate, with an issue ID and provider send status used to check for an existing send before any retry.
- A public repository keeps code, licensed fixtures, and reviewed material. Send provider credentials and subscriber addresses stay with the provider. If credentials become necessary later, use workflow secrets and scoped permissions.

## Free-tier assumptions

Use standard hosted GitHub Actions runners and a `github.io` address for the noncommercial pilot. WordPress.com documents newsletters on its free plan. Provider terms, sender eligibility, and the intended format must be confirmed before enabling signup. A paid data API, purchased domain, and commercial hosting are outside the $0 baseline.

The deployed email routes render an issue preview and a `draft.txt` with absolute story URLs. Set `PAISA_WAISA_NEWSLETTER_SIGNUP_URL` as a repository Actions variable after the hosted signup and delivery checks pass. With the variable unset, the public newsletter panels link to the preview. The newsletter provider manages confirmation, subscriber records, and unsubscribe. See the [email pilot runbook](README.md#email-pilot).

[Astro on GitHub Pages](https://docs.astro.build/en/guides/deploy/github/) · [GitHub Pages limits](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits) · [GitHub Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions) · [Scheduled workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule) · [WordPress.com newsletter](https://wordpress.com/support/newsletter/) · [Automattic terms](https://automattic.com/tos/#minimum-age-requirements)
