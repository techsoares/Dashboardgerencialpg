import { useState } from 'react';
import { GoogleLogin } from '@react-oauth/google';
import { Navigate, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import styles from './Login.module.css';

export default function Login() {
  const { login, user } = useAuth();
  const navigate = useNavigate();
  const [error, setError] = useState(null);
  const [isLoading, setIsLoading] = useState(false);

  if (user) {
    return <Navigate to="/dashboard" replace />;
  }

  return (
    <div className={styles.container}>
      <div className={styles.card}>
        <div className={styles.brand}>
          <div className={styles.logoMark}>PG</div>
          <h1 className={styles.title}>
            PG<span className={styles.titleAccent}>Mais</span>
          </h1>
          <p className={styles.subtitle}>
            Dashboard Corporativo - Visao Empresa
          </p>
        </div>

        <div className={styles.divider} />

        {error && (
          <div className={styles.errorBox}>
            <p className={styles.errorText}>{error}</p>
          </div>
        )}

        <div className={styles.googleWrapper}>
          <GoogleLogin
            onSuccess={async (credentialResponse) => {
              if (!credentialResponse?.credential) {
                setError('Resposta invalida do Google.');
                return;
              }

              setError(null);
              setIsLoading(true);
              try {
                await login(credentialResponse.credential);
                navigate('/dashboard');
              } catch (err) {
                setError(err.message);
              } finally {
                setIsLoading(false);
              }
            }}
            onError={() => setError('Nao foi possivel conectar ao Google. Tente novamente.')}
            text="signin_with"
            shape="pill"
            size="large"
            width="320"
          />
        </div>

        {isLoading && <span className={styles.loadingText}>Autenticando...</span>}

        <p className={styles.footer}>
          Acesso restrito a colaboradores @pgmais.com.br e @ciclo.com.br
        </p>
      </div>
    </div>
  );
}
