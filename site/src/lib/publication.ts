import { getCollection } from 'astro:content';

export async function getPublication() {
  const [storyEntries, issueEntries] = await Promise.all([getCollection('stories'), getCollection('issues')]);
  const stories = storyEntries.map(({ id, data }) => {
    if (id !== data.slug) throw new Error(`Story file ${id} must match its slug ${data.slug}`);
    const sourceAfterStory = data.sources.some((source) => source.date > (data.updated_at ?? data.published_at));
    if (sourceAfterStory) throw new Error(`Story ${id} cites a source dated after its publication or update`);
    return data;
  }).sort((a, b) => b.published_at.localeCompare(a.published_at));

  const storiesBySlug = new Map(stories.map((story) => [story.slug, story]));
  const issues = issueEntries.map(({ id, data }) => {
    if (id !== data.issue_id) throw new Error(`Issue file ${id} must match its issue ID ${data.issue_id}`);
    const issueStories = data.story_slugs.map((slug) => {
      const story = storiesBySlug.get(slug);
      if (!story) throw new Error(`Issue ${id} refers to missing story ${slug}`);
      if (story.published_at > data.published_at) throw new Error(`Issue ${id} contains future story ${slug}`);
      return story;
    });
    return { ...data, stories: issueStories };
  }).sort((a, b) => b.published_at.localeCompare(a.published_at) || b.issue_id.localeCompare(a.issue_id));

  const latestIssue = issues[0];
  if (!latestIssue) throw new Error('Publish at least one issue to build the site');

  return { stories, issues, latestIssue };
}

type Publication = Awaited<ReturnType<typeof getPublication>>;
export type Story = Publication['stories'][number];
export type Issue = Publication['issues'][number];
