import clsx from 'clsx';
import logoUrl from '@/assets/logo.png';

interface Props {
  size?: number;
  className?: string;
}

/** Logo Pantheon — icône officielle, centrée, sans étirement. */
export default function AppLogo({ size = 56, className }: Props) {
  return (
    <img
      src={logoUrl}
      alt="Pantheon"
      width={size}
      height={size}
      className={clsx(
        'shrink-0 block rounded-2xl shadow-neon ring-2 ring-accent/40',
        'object-cover object-center',
        className
      )}
      draggable={false}
    />
  );
}
