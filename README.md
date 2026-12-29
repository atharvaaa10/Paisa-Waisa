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

## First edition

- `/` shows the lead story and the feed with combined topic and region filters.
- `/editions/` lists the available issues.
- `/editions/2026-12-28/` contains the first reviewed issue.
- `/editions/2026-12-28/email/` previews the email with the same story order as the public edition and provides a downloadable text draft.

## Edit an edition

Add or update reviewed JSON files under `site/src/content/stories/`. Use the story slug as the filename and include at least one original source URL. The story's publication date is separate from the date of the underlying release, which appears in the sources section. To assemble an issue, add its dated manifest to `site/src/content/issues/` with three to five distinct story slugs in reading order. Run `npm run build` to validate content and references. Generated output is written to `dist/`.

The working display name is defined in `site/src/lib/site.ts`. The lead image is an AI-generated illustration of a financial district. See the [roadmap](ROADMAP.md) for the rollout.

## Deploy and recover the public site

GitHub Pages uses **GitHub Actions** as its publishing source. The [website workflow](https://github.com/atharvaaa10/Paisa-Waisa/actions/workflows/deploy-pages.yml) validates pull requests and relevant changes on `main`. Its build uses the URL and base path reported by GitHub Pages, validates the collector fixtures, then verifies generated links and assets. A successful build on `main` can deploy. The [collection workflow](https://github.com/atharvaaa10/Paisa-Waisa/actions/workflows/collect-news.yml) only produces review artifacts.

- For a material correction, edit the existing story under the same slug, set its update date, and add a short correction note. After deployment, check the original public URL and its dated note.
- If a build or feed collection fails, inspect its Action run. GitHub Pages continues serving the last successful deployment. After fixing a build failure, push the correction through `main` and verify the public URL.
- If a successful deployment contains a bad change, revert that commit on `main`. Wait for the new deployment, then check the homepage, affected story, and archive. To redeploy the current `main` after a transient outage, use **Run workflow** on the website workflow.

## Email pilot

The issue preview and its downloadable text draft use the reviewed issue's story order, market explanations, and absolute links to the public website. Open an issue's **Preview the email** page, then choose **Download text draft**. Use the subject line and paste the body into the provider's editor as a draft.

1. Use an eligible publisher account on [WordPress.com Newsletter](https://wordpress.com/support/newsletter/). Add a [Subscribe block](https://wordpress.com/support/wordpress-editor/blocks/subscribe-block/) to a public signup page. Configure the sender display name and review the provider's subscriber confirmation and footer settings.
2. Verify signup with a test inbox the publisher controls. Follow the confirmation link and check the subscriber status. Use the provider's [test email](https://wordpress.com/support/newsletter/send-newsletter-emails/) to check the draft on desktop and mobile. Test unsubscribe through an email to the opted-in test address and confirm the account shows it as unsubscribed.
3. After the test, set the repository Actions variable `PAISA_WAISA_NEWSLETTER_SIGNUP_URL` to the verified public signup URL. Run **Verify and deploy website** on `main`, then check that **Subscribe by email** opens the hosted page. An unset variable keeps the newsletter in preview mode. The provider handles subscription records, consent confirmations, and unsubscribe.
4. For a reviewed release, check the provider's draft or send history for the issue ID before sending. Record the issue ID, provider post or send reference, send timestamp, and status privately. If delivery status is unclear, check the provider's record before attempting another send.

[WordPress.com publisher terms](https://automattic.com/tos/#minimum-age-requirements)

## Collect the latest source releases

Run from the project root with Python 3.12 and `curl` on `PATH`. There are no Python packages to install.

```sh
python -m unittest discover -s tests
python -m pipeline.collect --summary .news/summary.md
```

Open `.news/candidates.json` for the review queue and `.news/summary.md` for the source counts and failures. The collector uses the prior output as its comparison baseline on the next run. Pass `--previous PATH` to compare against a separately downloaded snapshot or `--output PATH` to write somewhere else. The summary file appends one report per run.

Each candidate includes a source link, normalized UTC dates, a suggested topic, and a comparison status. `updated` means its metadata changed since the comparison snapshot. `updated_at` is the update time reported by the publisher when supplied. `uncompared` means the previous run did not establish a baseline for that source. `new` means the candidate was absent from that source's healthy comparison snapshot.

To promote a candidate, open its original release, check whether it merits coverage, and draft the three story sections in a new JSON file under `site/src/content/stories/`. Use the candidate's link and publication date as source metadata, set the story's own editorial date, and add its slug to an issue once reviewed. Source headlines and topic suggestions can change during review. Run `npm run build` to check the resulting edition.

When the workflow is on the default branch of a GitHub repository with Actions enabled, **Collect news candidates** runs every two hours at minute 17 UTC and can also run manually. Download `news-candidates` from a successful run within seven days. A partial outage leaves the other sources usable. If every source fails, the run reports the failures and leaves the most recent successful artifact available until it expires. [Scheduled workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule)
