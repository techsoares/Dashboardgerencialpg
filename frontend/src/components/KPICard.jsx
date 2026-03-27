import styles from './KPICard.module.css';

export default function KPICard({ title, value, hint, tone = 'primary' }) {
  return (
    <article className={`${styles.card} ${styles[tone]}`}>
      <div className={styles.topBar} />
      <p className={styles.title}>{title}</p>
      <strong className={styles.value}>{value}</strong>
      <p className={styles.hint}>{hint}</p>
    </article>
  );
}
