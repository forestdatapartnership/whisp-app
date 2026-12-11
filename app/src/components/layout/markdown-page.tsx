import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import rehypeSlug from 'rehype-slug';
import { getLocale } from 'next-intl/server';
import { CenteredShell } from '@/components/layout/page-section';

const RAW_BASE_URL = 'https://raw.githubusercontent.com/forestdatapartnership/whisp-app/main';

function fetchDoc(...segments: string[]) {
  return fetch(`${RAW_BASE_URL}/${segments.filter(Boolean).join('/')}`, { next: { revalidate: 300 } });
}

export async function MarkdownPage({
  fileName,
  baseDir = 'docs',
}: {
  fileName: string;
  baseDir?: string;
}) {
  let response = await fetchDoc(baseDir, await getLocale(), fileName);
  if (response.status === 404) {
    response = await fetchDoc(baseDir, fileName);
  }
  if (!response.ok) {
    throw new Error(`Failed to load ${fileName}: ${response.status}`);
  }
  const content = await response.text();

  return (
    <CenteredShell className="items-start py-10">
      <style>{`[data-markdown] [id] { scroll-margin-top: 4rem; }`}</style>
      <article
        data-markdown
        className={[
          'prose prose-sm max-w-3xl w-full',
          'prose-headings:text-text-primary prose-p:text-text-muted prose-li:text-text-muted',
          'prose-strong:text-text-primary prose-a:text-accent-green prose-a:no-underline prose-a:hover:underline',
          'prose-th:border-border prose-td:border-border prose-hr:border-border',
          'dark:prose-invert',
        ].join(' ')}
      >
        <ReactMarkdown remarkPlugins={[remarkGfm]} rehypePlugins={[rehypeSlug]}>
          {content}
        </ReactMarkdown>
      </article>
    </CenteredShell>
  );
}
