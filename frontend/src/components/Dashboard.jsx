import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { useFilters } from '../hooks/useFilters';
import { useIssues } from '../hooks/useIssues';
import FilterBar from './FilterBar';
import IssuesTable from './IssuesTable';
import KPICard from './KPICard';
import Layout from './Layout';
import styles from './Dashboard.module.css';

function countInProgress(issues) {
  return issues.filter((issue) => {
    const normalized = (issue.status || '').toLowerCase();
    return normalized.includes('progress') || normalized.includes('andamento');
  }).length;
}

function countAwaitingClient(issues) {
  return issues.filter((issue) => {
    const normalized = (issue.status || '').toLowerCase();
    return normalized.includes('cliente') || normalized.includes('customer');
  }).length;
}

function countCriticalIssues(issues) {
  return issues.filter((issue) => {
    const priority = issue.payload?.fields?.priority?.name?.toLowerCase() || '';
    return priority.includes('critical') || priority.includes('highest') || priority.includes('high');
  }).length;
}

export default function Dashboard() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [projectInput, setProjectInput] = useState('');
  const [accountInput, setAccountInput] = useState('');
  const [projectKey, setProjectKey] = useState('');
  const [account, setAccount] = useState('');
  const [page, setPage] = useState(1);
  const { data: filterOptions, isLoading: filtersLoading } = useFilters();

  const { data: issuesPage, isLoading, isError, error } = useIssues({
    projectKey,
    account,
    page,
  });

  const issueList = issuesPage?.items || [];
  const totalIssues = issuesPage?.total || 0;
  const criticalIssues = countCriticalIssues(issueList);
  const waitingCustomer = countAwaitingClient(issueList);
  const inProgress = countInProgress(issueList);

  const handleLogout = () => {
    logout();
    navigate('/');
  };

  const handleFilter = (event) => {
    event.preventDefault();
    setProjectKey(projectInput.trim().toUpperCase());
    setAccount(accountInput.trim());
    setPage(1);
  };

  const handleClear = () => {
    setProjectInput('');
    setAccountInput('');
    setProjectKey('');
    setAccount('');
    setPage(1);
  };

  return (
    <Layout user={user} onLogout={handleLogout}>
      <section className={styles.page}>
        <FilterBar
          projectValue={projectInput}
          accountValue={accountInput}
          projectOptions={filterOptions?.projects || []}
          accountOptions={filterOptions?.accounts || []}
          filtersLoading={filtersLoading}
          onProjectChange={setProjectInput}
          onAccountChange={setAccountInput}
          onSubmit={handleFilter}
          onClear={handleClear}
        />

        <section className={styles.kpiGrid}>
          <KPICard
            title="Total de Chamados Abertos"
            value={totalIssues}
            hint="Volume consolidado da operacao visivel no filtro atual."
            tone="primary"
          />
          <KPICard
            title="Chamados Criticos"
            value={criticalIssues}
            hint="Baseado na prioridade recebida do payload bruto do Jira."
            tone="pink"
          />
          <KPICard
            title="Aguardando Cliente"
            value={waitingCustomer}
            hint="Status que dependem de retorno do cliente para avancar."
            tone="neutral"
          />
          <KPICard
            title="Em Progresso"
            value={inProgress}
            hint="Itens em execucao ativa pela operacao."
            tone="primary"
          />
        </section>

        <section className={styles.tableSection}>
          <div className={styles.sectionHeading}>
            <div>
              <p className={styles.sectionEyebrow}>Painel de chamados</p>
              <h3 className={styles.sectionTitle}>Fila operacional detalhada</h3>
            </div>

            <div className={styles.activeFilters}>
              {account && <span className={styles.filterChip}>Conta: {account}</span>}
              {projectKey && <span className={styles.filterChip}>Projeto: {projectKey}</span>}
            </div>
          </div>

          <div className={styles.tableBody}>
            {isLoading && (
              <div className={styles.stateBox}>
                <span className={styles.spinner} />
                <p className={styles.stateText}>Carregando chamados...</p>
              </div>
            )}

            {isError && (
              <div className={styles.stateBox}>
                <p className={styles.errorText}>
                  {error?.message || 'Erro ao carregar chamados.'}
                </p>
              </div>
            )}

            {!isLoading && !isError && issueList.length === 0 && (
              <div className={styles.stateBox}>
                <p className={styles.stateText}>
                  Nenhum chamado encontrado
                  {projectKey ? ` para o projeto ${projectKey}` : ''}
                  {account ? ` na conta ${account}` : ''}.
                </p>
              </div>
            )}

            {!isLoading && !isError && issueList.length > 0 && (
              <>
                <IssuesTable issues={issueList} />

                <div className={styles.pagination}>
                  <div className={styles.paginationMeta}>
                    <span className={styles.paginationText}>
                      Mostrando {((issuesPage?.page || 1) - 1) * (issuesPage?.page_size || 50) + 1}
                      {' '}a{' '}
                      {Math.min(
                        (issuesPage?.page || 1) * (issuesPage?.page_size || 50),
                        issuesPage?.total || 0,
                      )}
                      {' '}de {issuesPage?.total || 0} chamados
                    </span>
                    <span className={styles.paginationText}>
                      Pagina {issuesPage?.page || 1} de {issuesPage?.total_pages || 1}
                    </span>
                  </div>

                  <div className={styles.paginationActions}>
                    <button
                      className={styles.paginationButton}
                      type="button"
                      onClick={() => setPage((current) => Math.max(current - 1, 1))}
                      disabled={!issuesPage?.has_previous}
                    >
                      Anterior
                    </button>

                    <button
                      className={styles.paginationButton}
                      type="button"
                      onClick={() => setPage((current) => current + 1)}
                      disabled={!issuesPage?.has_next}
                    >
                      Proxima
                    </button>
                  </div>
                </div>
              </>
            )}
          </div>
        </section>
      </section>
    </Layout>
  );
}
