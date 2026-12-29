import type { APIRoute, GetStaticPaths } from 'astro';
import { newsletterDraft, newsletterText } from '../../../lib/newsletter';
import { getPublication, type Issue } from '../../../lib/publication';

export const getStaticPaths = (async () => {
  const { issues } = await getPublication();
  return issues.map((issue) => ({ params: { issue: issue.issue_id }, props: { issue } }));
}) satisfies GetStaticPaths;

export const GET: APIRoute<{ issue: Issue }> = ({ props, site }) => {
  return new Response(newsletterText(newsletterDraft(props.issue, site)), {
    headers: { 'Content-Type': 'text/plain; charset=utf-8' },
  });
};
