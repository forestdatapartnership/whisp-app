import { getTranslations } from 'next-intl/server';
import { MarkdownPage } from '@/components/layout/markdown-page';

export async function generateMetadata() {
  const t = await getTranslations('Footer');
  return { title: `${t('faq')} - Whisp` };
}

export default function FaqPage() {
  return <MarkdownPage fileName="faq.md" />;
}
