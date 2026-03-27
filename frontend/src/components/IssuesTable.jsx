import StatusBadge from './StatusBadge';
import styles from './IssuesTable.module.css';

const JIRA_BASE_URL = import.meta.env.VITE_JIRA_BASE_URL || 'https://pgmais.atlassian.net';

function formatDate(value) {
  if (!value) {
    return '-';
  }

  return new Intl.DateTimeFormat('pt-BR', {
    day: '2-digit',
    month: '2-digit',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  }).format(new Date(value));
}

export default function IssuesTable({ issues }) {
  return (
    <div className={styles.wrapper}>
      <table className={styles.table}>
        <thead>
          <tr>
            <th>Chave do Jira</th>
            <th>Projeto / Conta</th>
            <th>Resumo</th>
            <th>Status</th>
            <th>Atualizacao</th>
          </tr>
        </thead>
        <tbody>
          {issues.map((issue) => (
            <tr key={issue.id}>
              <td>
                <a
                  className={styles.issueKeyLink}
                  href={`${JIRA_BASE_URL}/browse/${issue.issue_key}`}
                  target="_blank"
                  rel="noreferrer"
                >
                  <span className={styles.issueKey}>{issue.issue_key}</span>
                </a>
              </td>
              <td>
                <div className={styles.projectCell}>
                  <strong>{issue.project_key}</strong>
                  <span>{issue.account}</span>
                </div>
              </td>
              <td className={styles.summary}>{issue.summary || '-'}</td>
              <td>
                <StatusBadge status={issue.status} />
              </td>
              <td className={styles.updatedAt}>{formatDate(issue.updated_at)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
