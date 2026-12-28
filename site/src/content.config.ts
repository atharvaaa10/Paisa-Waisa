import { defineCollection } from 'astro:content';
import { glob } from 'astro/loaders';
import { z } from 'astro/zod';
import taxonomy from '../../config/taxonomy.json';

const text = z.string().trim().min(1);
const slug = z.string().regex(/^[a-z0-9]+(?:-[a-z0-9]+)*$/);
const date = z.iso.date();
const httpsUrl = z.url().refine((url) => /^https:\/\//i.test(url), 'Use an HTTPS source link');

const stories = defineCollection({
  loader: glob({ base: './site/src/content/stories', pattern: '*.json' }),
  schema: z.object({
    slug,
    headline: text,
    summary: text,
    topic: z.enum(taxonomy.topics),
    region: z.enum(taxonomy.regions),
    published_at: date,
    updated_at: date.optional(),
    correction: text.optional(),
    what_happened: text,
    why_it_matters: text,
    what_to_watch: text,
    sources: z.array(z.object({ publisher: text, title: text, url: httpsUrl, date })).min(1),
  }).refine((story) => !story.updated_at || story.updated_at >= story.published_at, {
    path: ['updated_at'],
    message: 'The update must be on or after the publication date',
  }).refine((story) => !story.correction || !!story.updated_at, {
    path: ['correction'],
    message: 'A correction needs an update date',
  }),
});

const issues = defineCollection({
  loader: glob({ base: './site/src/content/issues', pattern: '*.json' }),
  schema: z.object({
    issue_id: date,
    title: text,
    summary: text,
    published_at: date,
    story_slugs: z.array(slug).min(3).max(5).refine((slugs) => new Set(slugs).size === slugs.length, 'Each issue story must be unique'),
  }),
});

export const collections = { stories, issues };
