import type { ReactNode } from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import rehypeSlug from 'rehype-slug';
import { getLocale } from 'next-intl/server';
import { CenteredShell } from '@/components/layout/page-section';

const RAW_BASE_URL = 'https://raw.githubusercontent.com/forestdatapartnership/whisp-app/main';

function fetchDoc(...segments: string[]) {
  return fetch(`${RAW_BASE_URL}/${segments.filter(Boolean).join('/')}`, { next: { revalidate: 300 } });
}

export async function loadDoc(fileName: string, baseDir = 'docs') {
  let response = await fetchDoc(baseDir, await getLocale(), fileName);
  if (response.status === 404) {
    response = await fetchDoc(baseDir, fileName);
  }
  if (!response.ok) {
    throw new Error(`Failed to load ${fileName}: ${response.status}`);
  }
  return response.text();
}

export function Markdown({ children }: { children: string }) {
  return (
    <ReactMarkdown remarkPlugins={[remarkGfm]} rehypePlugins={[rehypeSlug]}>
      {children}
    </ReactMarkdown>
  );
}

export function MarkdownArticle({ children }: { children: ReactNode }) {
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
        {children}
      </article>
    </CenteredShell>
  );
}

export async function MarkdownPage({
  fileName,
  baseDir,
}: {
  fileName: string;
  baseDir?: string;
}) {
  return (
    <MarkdownArticle>
      <Markdown>{await loadDoc(fileName, baseDir)}</Markdown>
    </MarkdownArticle>
  );
}
