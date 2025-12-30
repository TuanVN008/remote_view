import { redirect } from 'next/navigation';
import { getDictionary } from '@/lib/i18n';
import { type Locale } from '@/lib/locales';
import ViewerLogin from './ViewerLogin';

// Static params for export mode
export function generateStaticParams() {
  return [{ locale: 'en' }, { locale: 'vi' }, { locale: 'pt-BR' }];
}

type PageParams = Promise<{ locale: Locale }>;

export default async function ViewerPage({ params }: { params: PageParams }) {
  const resolved = await params;
  const dict = await getDictionary(resolved.locale);

  return <ViewerLogin dict={dict} locale={resolved.locale} />;
}

export const metadata = {
  title: 'Live Viewer - HLBots',
  description: 'Watch your game stream live',
};
