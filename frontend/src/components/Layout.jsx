import styles from './Layout.module.css';

function BrandMark() {
  return (
    <div className={styles.brandMark} aria-hidden="true">
      <svg viewBox="0 0 48 48" className={styles.brandIcon}>
        <circle cx="24" cy="24" r="18" />
        <path d="M15 28c2.5 3 5.7 4.5 9 4.5s6.5-1.5 9-4.5" />
      </svg>
    </div>
  );
}

export default function Layout({ user, onLogout, children }) {
  return (
    <div className={styles.shell}>
      <header className={styles.header}>
        <div className={styles.brandArea}>
          <BrandMark />
          <div>
            <p className={styles.brandTitle}>PGMais</p>
            <p className={styles.brandSubtitle}>Dashboard Executivo</p>
          </div>
        </div>

        <div className={styles.userArea}>
          {user?.picture ? (
            <img className={styles.avatar} src={user.picture} alt="" />
          ) : (
            <div className={styles.avatarFallback} aria-hidden="true">
              {(user?.name || 'PG').slice(0, 2).toUpperCase()}
            </div>
          )}

          <div className={styles.userCopy}>
            <span className={styles.userLabel}>Sessao ativa</span>
            <span className={styles.userName}>{user?.name || 'Usuario'}</span>
          </div>

          <button className={styles.logoutButton} type="button" onClick={onLogout}>
            Sair
          </button>
        </div>
      </header>

      <main className={styles.content}>{children}</main>
    </div>
  );
}
