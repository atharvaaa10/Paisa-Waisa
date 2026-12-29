import type { Issue } from './publication';
import { brand, formatDate, sitePath } from './site';

const liveSite = new URL('https://atharvaaa10.github.io/Paisa-Waisa/');
const configuredSignup = process.env.PAISA_WAISA_NEWSLETTER_SIGNUP_URL?.trim();

export const newsletterSignup = configuredSignup ? new URL(configuredSignup) : undefined;
if (newsletterSignup && (newsletterSignup.protocol !== 'https:' || newsletterSignup.username || newsletterSignup.password)) {
  throw new Error('The newsletter signup URL must be a public HTTPS address.');
}

export function newsletterDraft(issue: Issue, site?: URL) {
  const absolute = (path: string) => (site ? new URL(sitePath(path), site) : new URL(path, liveSite)).href;
  return {
    subject: issue.title,
    date: formatDate(issue.published_at),
    summary: issue.summary,
    editionUrl: absolute(`editions/${issue.issue_id}/`),
    stories: issue.stories.map((story) => ({
      ...story,
      url: absolute(`stories/${story.slug}/`),
    })),
  };
}

export function newsletterText(draft: ReturnType<typeof newsletterDraft>) {
  const stories = draft.stories.map((story) => [
    story.headline,
    `${story.topic} · ${story.region}`,
    '',
    story.summary,
    '',
    `Why it matters: ${story.why_it_matters}`,
    `Read the full story: ${story.url}`,
  ].join('\n'));
  return [
    `Subject: ${draft.subject}`,
    '',
    `${brand} · ${draft.date}`,
    '',
    draft.summary,
    '',
    stories.join('\n\n---\n\n'),
    '',
    `Read this edition on the web: ${draft.editionUrl}`,
    '',
  ].join('\n');
}
