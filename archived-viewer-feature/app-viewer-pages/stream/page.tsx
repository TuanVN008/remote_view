import { getDictionary } from '@/lib/i18n';
import { type Locale } from '@/lib/locales';
import StreamPlayer from './StreamPlayer';

// Static params for export mode
export function generateStaticParams() {
  return [{ locale: 'en' }, { locale: 'vi' }, { locale: 'pt-BR' }];
}

type PageParams = Promise<{ locale: Locale }>;

export default async function StreamPage({ params }: { params: PageParams }) {
  const resolved = await params;
  const dict = await getDictionary(resolved.locale);

  return <StreamPlayer dict={dict} locale={resolved.locale} />;
}

export const metadata = {
  title: 'Live Stream - HLBots',
  description: 'Watching game stream',
};
