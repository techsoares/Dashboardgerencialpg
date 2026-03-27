"""
PGMais Dashboard — Validador de Ambiente
Executa verificações no .env, conexão com Supabase e resolução do Jira.

Uso: python verify_env.py
"""

import os
import sys
from pathlib import Path

# ── Cores ANSI ──────────────────────────────────────────────────────────────
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
RESET = "\033[0m"
BOLD = "\033[1m"


def ok(msg: str) -> None:
    print(f"  {GREEN}[OK] {msg}{RESET}")


def fail(msg: str) -> None:
    print(f"  {RED}[FAIL] {msg}{RESET}")


def warn(msg: str) -> None:
    print(f"  {YELLOW}[WARN] {msg}{RESET}")


def header(msg: str) -> None:
    print(f"\n{CYAN}{BOLD}{'-' * 50}")
    print(f"  {msg}")
    print(f"{'-' * 50}{RESET}")


# ── Carregar .env ───────────────────────────────────────────────────────────
def load_env() -> dict[str, str]:
    """Carrega o .env da raiz do projeto manualmente (sem dependências extras)."""
    env_path = Path(__file__).parent / ".env"
    env_vars: dict[str, str] = {}

    if not env_path.exists():
        return env_vars

    with open(env_path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if "=" not in line:
                continue
            key, _, value = line.partition("=")
            env_vars[key.strip()] = value.strip()

    return env_vars


# ── Placeholders que indicam variável não preenchida ────────────────────────
PLACEHOLDER_PATTERNS = [
    "", "sua_senha_aqui", "your_password", "YOUR_PASSWORD",
    "CHANGE-ME", "CHANGE-ME-IN-PRODUCTION", "xxx", "TODO",
]


def is_filled(value: str) -> bool:
    """Retorna True se o valor parece real (não placeholder)."""
    stripped = value.strip().strip("'\"")
    if not stripped:
        return False
    for pattern in PLACEHOLDER_PATTERNS:
        if stripped.lower() == pattern.lower():
            return False
    return True


# ── Verificação 1: Variáveis críticas ──────────────────────────────────────
REQUIRED_VARS = [
    ("GOOGLE_CLIENT_ID", "Google OAuth2 — Client ID"),
    ("DATABASE_URL", "Supabase PostgreSQL — Connection String"),
    ("JIRA_BASE_URL", "Jira Cloud — URL base"),
    ("JIRA_EMAIL", "Jira Cloud — E-mail da conta"),
    ("JIRA_TOKEN", "Jira Cloud — API Token"),
    ("JWT_SECRET_KEY", "Backend — Secret para assinar JWT"),
]

OPTIONAL_VARS = [
    ("JIRA_WEBHOOK_SECRET", "Jira Webhook — Secret (necessário em produção)"),
    ("VITE_GOOGLE_CLIENT_ID", "Frontend — Google Client ID exposto ao Vite"),
    ("VITE_API_URL", "Frontend — URL da API backend"),
    ("FRONTEND_ORIGIN", "Backend — Origem CORS do frontend"),
]


def check_variables(env: dict[str, str]) -> int:
    """Verifica variáveis obrigatórias e opcionais. Retorna contagem de erros."""
    header("1. VARIÁVEIS DE AMBIENTE")
    errors = 0

    for var_name, description in REQUIRED_VARS:
        value = env.get(var_name, os.environ.get(var_name, ""))
        if is_filled(value):
            ok(f"{var_name} — {description}")
        else:
            fail(f"{var_name} — {description} [NÃO PREENCHIDA]")
            errors += 1

    for var_name, description in OPTIONAL_VARS:
        value = env.get(var_name, os.environ.get(var_name, ""))
        if is_filled(value):
            ok(f"{var_name} — {description}")
        else:
            warn(f"{var_name} — {description} [vazia — opcional]")

    return errors


# ── Verificação 2: Conexão com o Supabase (SQLAlchemy) ─────────────────────
def check_database(env: dict[str, str]) -> int:
    header("2. CONEXÃO COM O SUPABASE (PostgreSQL)")
    db_url = env.get("DATABASE_URL", os.environ.get("DATABASE_URL", ""))

    if not is_filled(db_url):
        fail("DATABASE_URL não preenchida — pulando teste de conexão.")
        return 1

    try:
        from sqlalchemy import create_engine, text

        engine = create_engine(db_url, connect_args={"connect_timeout": 10})
        with engine.connect() as conn:
            result = conn.execute(text("SELECT 1"))
            result.fetchone()
        ok("Conexão com o Supabase PostgreSQL estabelecida com sucesso.")
        return 0
    except ImportError:
        fail("SQLAlchemy não instalado. Execute: pip install sqlalchemy psycopg2-binary")
        return 1
    except Exception as exc:
        fail(f"Falha na conexão com o banco: {exc}")
        return 1


# ── Verificação 3: Resolução do domínio Jira ───────────────────────────────
def check_jira(env: dict[str, str]) -> int:
    header("3. RESOLUÇÃO DO JIRA CLOUD")
    jira_url = env.get("JIRA_BASE_URL", os.environ.get("JIRA_BASE_URL", ""))

    if not is_filled(jira_url):
        fail("JIRA_BASE_URL não preenchida — pulando teste.")
        return 1

    try:
        import urllib.request
        import urllib.error

        req = urllib.request.Request(
            f"{jira_url.rstrip('/')}/status",
            method="GET",
        )
        req.add_header("Accept", "application/json")

        with urllib.request.urlopen(req, timeout=10) as resp:
            if resp.status == 200:
                ok(f"Jira Cloud acessível em {jira_url} (HTTP {resp.status}).")
                return 0
            else:
                warn(f"Jira respondeu com HTTP {resp.status} — verifique a URL.")
                return 0
    except urllib.error.HTTPError as exc:
        if exc.code in (401, 403):
            ok(f"Domínio Jira resolve corretamente (HTTP {exc.code} — auth necessária, esperado).")
            return 0
        fail(f"Jira retornou HTTP {exc.code}: {exc.reason}")
        return 1
    except Exception as exc:
        fail(f"Não foi possível alcançar o Jira: {exc}")
        return 1


# ── Main ────────────────────────────────────────────────────────────────────
def main() -> None:
    print(f"\n{BOLD}{CYAN}PGMais Dashboard — Validador de Ambiente{RESET}")

    env_path = Path(__file__).parent / ".env"
    if not env_path.exists():
        fail("Arquivo .env não encontrado na raiz do projeto!")
        print(f"  Copie o template: {YELLOW}cp .env.example .env{RESET}")
        sys.exit(1)

    env = load_env()
    total_errors = 0

    total_errors += check_variables(env)
    total_errors += check_database(env)
    total_errors += check_jira(env)

    # ── Resumo ──
    header("RESUMO")
    if total_errors == 0:
        ok(f"{GREEN}{BOLD}Ambiente válido! Todos os checks passaram.{RESET}")
    else:
        fail(f"{RED}{BOLD}{total_errors} problema(s) encontrado(s). Corrija o .env e rode novamente.{RESET}")

    sys.exit(0 if total_errors == 0 else 1)


if __name__ == "__main__":
    main()
