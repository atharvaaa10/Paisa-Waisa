# Paisa Waisa implementation plan

Use the [roadmap](ROADMAP.md) for phase gates, the [PRD](PRD.md) for reader requirements, and the [architecture](ARCHITECTURE.md) for the planned data contracts. Work starts with a locally viewable edition. Each later phase builds on that edition and preserves its URLs.

## Phase 0. Design baseline

- [x] Document product scope, editorial policy, technical architecture, phase gates, and implementation tasks.
- [x] Use Paisa Waisa as the working name and keep the display name in one site configuration file.

## Phase 1. First complete edition

**Status:** Complete. The production build generated seven pages. The topic and region filters, empty state, mobile and desktop layouts, source links, and email story order were verified. A build with a missing issue story was rejected.

| Task | Implementation and verification |
| --- | --- |
| 1.1 Scaffold | Set up Astro and pin the runtime and dependencies. Add documented local commands to install, run, build, and preview. Confirm a clean build. |
| 1.2 Define the content | Implement story and issue schemas with stable slugs, source links, timestamps, topics, and regions. Verify a bad issue reference fails the build. |
| 1.3 Build the reader journey | Build the homepage, story pages, issue archive, and issue preview. Add combined filters, keyboard-accessible controls, clear empty states, and usable default content with JavaScript disabled. |
| 1.4 Curate a real edition | Select three stories spanning at least two regions. Verify each event against the original source, write the market explanation, and reference the three stories from one issue. |
| 1.5 Review the milestone | View the build on mobile and desktop. Check the filters, story URLs, source links, dates, and digest links. Compare the issue's story ordering in both previews. |

**Delivery:** one reproducible local build with a homepage, three reviewed story pages, an archive entry, and an email draft preview.

## Phase 2. Scheduled collection

**Status:** Complete. Two local live runs returned 23 candidates with stable IDs. The hosted verification run returned 22 candidates across the Fed, ECB, and RBI. All 10 collector tests passed. The SEC review identified form-filtered RSS as the next filings option. [Hosted collection run](https://github.com/atharvaaa10/Paisa-Waisa/actions/runs/52349468145)

| Task | Implementation and verification |
| --- | --- |
| 2.1 Add adapters | Configure Fed, ECB, and RBI feeds. Do a live check of URLs, available fields, timestamps, and access conditions. Check the SEC filings path separately before adding it. |
| 2.2 Normalize and deduplicate | Produce the candidate snapshot defined in the architecture. Re-run identical input and verify stable IDs. Verify a changed entry updates the candidate metadata while preserving identity. |
| 2.3 Handle unreliable feeds | Add test fixtures for duplicate links, a revised release, missing or invalid dates, a timeout, and an all-source failure. Verify a single outage retains results from the other sources and a total outage produces a failing run. |
| 2.4 Run on a schedule | Configure a scheduled and manually dispatchable workflow with bounded artifact retention. Publish per-source counts and failure reasons in the run summary. Walk through importing the snapshot and promoting a candidate into a reviewed story. |

## Phase 3. Public web pilot

**Status:** Complete. GitHub Pages serves the reviewed edition and archive publicly. Verified the filters and navigation at desktop, 390px, and 320px widths. A bad issue reference stopped the build. The SEC story's correction is visible at the original story path. [Verified deployment](https://github.com/atharvaaa10/Paisa-Waisa/actions/runs/52350454741)

[Public website](https://atharvaaa10.github.io/Paisa-Waisa/) · [Website workflow](https://github.com/atharvaaa10/Paisa-Waisa/actions/workflows/deploy-pages.yml) · [Recovery procedures](README.md#deploy-and-recover-the-public-site)

| Task | Implementation and verification |
| --- | --- |
| 3.1 Deploy | Configure GitHub Pages and deploy the reviewed edition. Check the public URL as an anonymous reader, including navigation and assets under the repository path. |
| 3.2 Confirm publishing controls | Validate content on changes and make sure a failed build does not deploy. Verify a failed collection does not change the live edition. |
| 3.3 Exercise corrections and recovery | Publish a small, clearly documented correction and verify its URL stays stable. Exercise restoring a known-good build and running collection manually. |
| 3.4 Document the reader experience | Describe the initial source coverage, time labels, editorial approach, and update cadence on the site. Check that published stories, history, and filters are usable at mobile sizes. |

## Phase 4. Email pilot

**Status:** In progress. The public preview and text draft contain the same three stories in the same order, with verified public links. WordPress.com sign-in is complete and onboarding is at **Claim your space on the web**. The free address, plan, and public signup page still need to be set up. Test delivery and unsubscribe checks are pending. [Newsletter deployment](https://github.com/atharvaaa10/Paisa-Waisa/actions/runs/52450987561) · [Pilot instructions](README.md#email-pilot)

- [x] Deploy the newsletter preview and downloadable draft. Exercise the optional signup link with an HTTPS test URL and confirm that preview mode works when the option is unset.
- [ ] Choose the free WordPress.com address and plan, publish the signup page, and capture its public URL.
- [ ] Create the provider draft. Verify opt-in, test delivery, story links, and unsubscribe using a publisher-controlled inbox.
- [ ] Configure the verified signup URL, redeploy, and check it as an anonymous reader.
- [ ] Release the first digest to opted-in pilot readers and record its delivery status.

| Task | Implementation and verification |
| --- | --- |
| 4.1 Configure signup | Confirm eligibility and use a provider-authorized sender account. Configure the hosted form, confirmation, unsubscribe, and the provider's sender and footer settings. Share the signup only after a test subscription works. |
| 4.2 Prepare the first email | Create a provider draft using the same issue as the site. Verify the links are absolute public URLs, the subject and ordering are correct, and the footer works on mobile. |
| 4.3 Test and release | Send to a test inbox, follow the links, unsubscribe, and confirm the subscriber status in the provider. Send to opted-in pilot readers after review. Record the issue ID, send time, and provider status. Confirm the provider's record before retrying an uncertain send. |

## Phase 5. Reliability and coverage review

**Status:** In progress. The scheduled run observed at 00:39 UTC on 29 December 2026 collected 22 candidates from the Fed, ECB, and RBI. A single run cannot establish the normal cadence. The South African Reserve Bank feed adds the first automated coverage for Africa. The collector now creates the summary folder on the first run and reports release freshness by source. [Baseline scheduled run](https://github.com/atharvaaa10/Paisa-Waisa/actions/runs/52418627038) · [SARB feed](https://www.resbank.co.za/en/home/quick-links/rss-feeds)

**Verified expansion:** GitHub Actions collected 42 candidates from four healthy feeds, including 20 from South Africa. All 13 collector tests passed. The deployed About page lists the South African Reserve Bank. [Hosted collection](https://github.com/atharvaaa10/Paisa-Waisa/actions/runs/52455426329) · [Deployment](https://github.com/atharvaaa10/Paisa-Waisa/actions/runs/52455424506)

**Editorial milestone:** The [29 December edition](https://atharvaaa10.github.io/Paisa-Waisa/editions/2026-12-29/) uses three stories reviewed against the original releases, including the first published story from the South African Reserve Bank feed. Its [email draft](https://atharvaaa10.github.io/Paisa-Waisa/editions/2026-12-29/email/) uses the same issue order. The gaps from source publication to publication on the site were one day for the RBI story, seven days for SARB, and eight days for the Fed.

**First report:** The 29 December 2026 partial-day review found one scheduled run, one closed slot with no observed run, and one still-open slot. Both observed runs supplied health data. The first full-period report is scheduled for 5 January 2027 UTC. [Verified report](https://github.com/atharvaaa10/Paisa-Waisa/actions/runs/52457564917)

- The [weekly reliability workflow](https://github.com/atharvaaa10/Paisa-Waisa/actions/workflows/review-reliability.yml) collects schedule evidence, per-source errors, recent candidate coverage, and editorial lag. Run it manually for a partial-day snapshot or use the scheduled report for a complete week. It uses a ten-day health artifact retention window.
- Review the seven complete UTC days beginning 29 December 2026 after the 5 January report. Compare the observed runs with the minute 17 schedule and look at gaps, delayed starts, feed failures, and the balance of coverage.
- Record source-to-publication lag in calendar days when a story has date-only timestamps. The first edition's baseline is zero days for the RBI story, 11 days for the ECB story, and 20 days for the SEC story. These are three curated stories and do not establish an ongoing publishing target.
- Use the full review to choose the next reliability fix. Record reader feedback when the email pilot has participants.
- Review reader feedback and gaps by topic and region. Prioritize one addition at a time, such as IPO filings, fraud warnings, or regional releases.
- Scope price-driven alerts only after verifying usage rights and expected cost. Scope assisted drafting only after collecting enough reviewed examples to check attribution, numerical accuracy, and market explanations.

## Build order and parallel work

The critical path is **content schema → first reviewed edition → live sources → public deployment → email pilot**. The shortlist of additional sources and eligibility checks for an email provider can progress while the local site is being built. The newsletter can stay in preview if the provider setup is pending while the public website proceeds.
