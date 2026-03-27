import styles from './StatusBadge.module.css';

function getTone(status) {
  const normalized = (status || '').toLowerCase();

  if (
    normalized.includes('progress') ||
    normalized.includes('andamento') ||
    normalized.includes('desenvolvimento')
  ) {
    return 'progress';
  }

  if (normalized.includes('review') || normalized.includes('revis')) {
    return 'review';
  }

  if (
    normalized.includes('cliente') ||
    normalized.includes('customer') ||
    normalized.includes('aberto')
  ) {
    return 'open';
  }

  return 'neutral';
}

export default function StatusBadge({ status }) {
  const tone = getTone(status);

  return <span className={`${styles.badge} ${styles[tone]}`}>{status || 'Sem status'}</span>;
}
