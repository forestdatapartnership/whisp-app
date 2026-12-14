import { ChevronDown } from 'lucide-react';
import { getTranslations } from 'next-intl/server';
import { loadDoc, Markdown, MarkdownArticle } from '@/components/layout/markdown-page';

type Section = { title: string; body: string; questions: { number: number; title: string; answer: string }[] };

function parseFaq(markdown: string) {
  let title = '';
  let count = 0;
  const sections: Section[] = [];
  for (const line of markdown.split(/\r?\n/)) {
    const section = sections.at(-1);
    const question = section?.questions.at(-1);
    if (line.startsWith('# ')) title = line.slice(2);
    else if (line.startsWith('## ')) sections.push({ title: line.slice(3), body: '', questions: [] });
    else if (line.startsWith('### ')) section?.questions.push({ number: ++count, title: line.slice(4), answer: '' });
    else if (question) question.answer += `${line}\n`;
    else if (section) section.body += `${line}\n`;
  }
  return { title, sections };
}

export async function generateMetadata() {
  const t = await getTranslations('Footer');
  return { title: `${t('faq')} - Whisp` };
}

export default async function FaqPage() {
  const { title, sections } = parseFaq(await loadDoc('faq.md'));

  return (
    <MarkdownArticle>
      <h1>{title}</h1>
      {sections.map((section) => (
        <section key={section.title}>
          <h2>{section.title}</h2>
          <Markdown>{section.body}</Markdown>
          {section.questions.length > 0 && (
            <div className="divide-y divide-border rounded-[10px] border border-border bg-surface">
              {section.questions.map((question) => (
                <details key={question.number} className="group">
                  <summary className="flex cursor-pointer items-start gap-3 px-4 py-3.5 font-medium text-text-muted transition-colors hover:text-text-primary group-open:text-text-primary [&::-webkit-details-marker]:hidden">
                    <span className="tabular-nums text-text-dim">{question.number}.</span>
                    <span className="flex-1">{question.title}</span>
                    <ChevronDown className="mt-0.5 size-3.5 shrink-0 transition-transform group-open:rotate-180" />
                  </summary>
                  <div className="border-t border-border px-4">
                    <Markdown>{question.answer}</Markdown>
                  </div>
                </details>
              ))}
            </div>
          )}
        </section>
      ))}
    </MarkdownArticle>
  );
}
