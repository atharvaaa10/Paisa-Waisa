# Paisa Waisa

Paisa Waisa explains what happened in global finance, why it could matter for markets, and what to watch next. The first edition covers the ECB rate increase, bad loans at India's commercial banks, and U.S. cross-border enforcement.

## Public website

[Read Paisa Waisa](https://atharvaaa10.github.io/Paisa-Waisa/). The public site includes the latest stories, the edition archive, and an overview of our source coverage and editorial process.

## Run locally

Use the Node version in `.nvmrc` or another version supported by `package.json`. From the project root, install the locked dependencies and start the development server.

```sh
npm ci
npm run dev
```

Open `http://localhost:4321/`. To check the production build, run these commands and open the preview URL printed in the terminal.

```sh
npm run build
npm run preview
```

## Published editions

- `/` shows the lead story and the feed with combined topic and region filters.
- `/editions/` lists the available issues.
- The [29 December edition](https://atharvaaa10.github.io/Paisa-Waisa/editions/2026-12-29/) covers India's bond auction, South Africa's leading indicator, and U.S. bank capital. Its [email preview](https://atharvaaa10.github.io/Paisa-Waisa/editions/2026-12-29/email/) has a downloadable text draft.
- The [28 December edition](https://atharvaaa10.github.io/Paisa-Waisa/editions/2026-12-28/) is the first reviewed issue and remains in the archive.

## Edit an edition

Add or update reviewed JSON files under `site/src/content/stories/`. Use the story slug as the filename and include at least one original source URL. The story's publication date is separate from the date of the underlying release, which appears in the sources section. To assemble an issue, add its dated manifest to `site/src/content/issues/` with three to five distinct story slugs in reading order. Run `npm run build` to validate content and references. Generated output is written to `dist/`.

The working display name is defined in `site/src/lib/site.ts`. The lead image is an AI-generated illustration of a financial district. See the [roadmap](ROADMAP.md) for the rollout.

## Deploy and recover the public site

GitHub Pages uses **GitHub Actions** as its publishing source. The [website workflow](https://github.com/atharvaaa10/Paisa-Waisa/actions/workflows/deploy-pages.yml) validates pull requests and relevant changes on `main`. Its build uses the URL and base path reported by GitHub Pages, validates the collector fixtures, then verifies generated links and assets. A successful build on `main` can deploy. The [collection workflow](https://github.com/atharvaaa10/Paisa-Waisa/actions/workflows/collect-news.yml) only produces review artifacts.

- For a material correction, edit the existing story under the same slug, set its update date, and add a short correction note. After deployment, check the original public URL and its dated note.
- If a build or feed collection fails, inspect its Action run. GitHub Pages continues serving the last successful deployment. After fixing a build failure, push the correction through `main` and verify the public URL.
- If a successful deployment contains a bad change, revert that commit on `main`. Wait for the new deployment, then check the homepage, affected story, and archive. To redeploy the current `main` after a transient outage, use **Run workflow** on the website workflow.

## Email pilot

The latest [email preview](https://atharvaaa10.github.io/Paisa-Waisa/editions/2026-12-29/email/) and [text draft](https://atharvaaa10.github.io/Paisa-Waisa/editions/2026-12-29/draft.txt) are live. Both use the same three reviewed stories, market explanations, and absolute story links. Subscriber signup and delivery are pending publisher setup.

### Finish the WordPress.com setup

Use the **Free** plan and a free `.wordpress.com` address to keep the newsletter setup at $0. An eligible publisher must follow WordPress.com's account terms, including parent or guardian supervision for eligible users under 18. [Free plan](https://wordpress.com/free/) · [Publisher terms](https://automattic.com/tos/#minimum-age-requirements)

1. On **Claim your space on the web**, search for `paisawaisa` or `paisawaisabrief`. Select an available address ending in `.wordpress.com` and marked **Free**. Use **Skip purchase** if WordPress offers it to continue with a free address. An offer marked **Free for the first year** can carry a renewal charge.
2. At the plan step, choose **Start with a free plan** or the **Free** option. If the site asks for payment details, review the address and plan selections before continuing.
3. In the dashboard, open **Pages → Add New Page**. Name the page **Subscribe to Paisa Waisa**, add the **Subscribe** block, and publish the page. Open it in a private window. If it shows **Coming Soon**, check **Settings → Reading → Site visibility** and select **Public**. Copy the public signup page URL. [Subscribe block](https://wordpress.com/support/wordpress-editor/blocks/subscribe-block/) · [Site launch guide](https://wordpress.com/support/courses/create-your-website/launch-your-site/)

### Verify and activate signup

1. Configure the provider's sender display name and review its confirmation and footer settings. Verify signup with an inbox the publisher controls. Follow the confirmation link and check the subscriber status.
2. Open the text draft and use its first line as the subject. Paste the body into the provider's editor as a draft. Check the three story links, the subject, and the provider footer in the mobile and desktop test messages. Verify unsubscribe from a message sent to the opted-in test inbox, then check that the provider shows it as unsubscribed. [WordPress.com test emails](https://wordpress.com/support/newsletter/send-newsletter-emails/)
3. After the checks pass, set the repository Actions variable `PAISA_WAISA_NEWSLETTER_SIGNUP_URL` to the verified public page URL. Run **Verify and deploy website** on `main` and confirm **Subscribe by email** opens that page in a private window. An unset variable keeps the newsletter in preview mode.
4. Send the reviewed pilot digest to opted-in readers. Check for an existing send for that issue first, then record the issue ID, provider reference, timestamp, and status privately. Check the provider's record before retrying if delivery status is unclear.

## Collect the latest source releases

Run from the project root with Python 3.12 and `curl` on `PATH`. There are no Python packages to install.

```sh
python -m unittest discover -s tests
python -m pipeline.collect --summary .news/summary.md
```

Open `.news/candidates.json` for the review queue and `.news/summary.md` for the source counts and failures. The collector uses the prior output as its comparison baseline on the next run. Pass `--previous PATH` to compare against a separately downloaded snapshot or `--output PATH` to write somewhere else. The summary file appends one report per run.

Each candidate includes a source link, normalized UTC dates, a suggested topic, and a comparison status. `updated` means its metadata changed since the comparison snapshot. `updated_at` is the update time reported by the publisher when supplied. `uncompared` means the previous run did not establish a baseline for that source. `new` means the candidate was absent from that source's healthy comparison snapshot.

To promote a candidate, open its original release, check whether it merits coverage, and draft the three story sections in a new JSON file under `site/src/content/stories/`. Use the candidate's link and publication date as source metadata, set the story's own editorial date, and add its slug to an issue once reviewed. Source headlines and topic suggestions can change during review. Run `npm run build` to check the resulting edition.

**Collect news candidates** is scheduled every two hours at minute 17 UTC and can also run manually. Download `news-candidates` from a successful run within ten days. A partial outage leaves the other sources usable. If every source fails, the run reports the failures and leaves the most recent successful artifact available until it expires. GitHub can delay scheduled runs. [Scheduled workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule)

### Review reliability and coverage

The [reliability workflow](https://github.com/atharvaaa10/Paisa-Waisa/actions/workflows/review-reliability.yml) runs on Tuesdays at 01:43 UTC and reviews the preceding seven completed UTC days. A manual run includes the current partial day. Open the run summary or download the `reliability-review` artifact for schedule gaps, source errors, candidate coverage, and editorial lag. Collection health artifacts are kept for ten days so early-week evidence is available for the review. The first review window and baseline are recorded in the [implementation plan](IMPLEMENTATION_PLAN.md#phase-5-reliability-and-coverage-review).
