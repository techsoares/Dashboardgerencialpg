import { useEffect, useMemo, useRef, useState } from 'react';
import styles from './FilterBar.module.css';

function FilterDropdown({
  label,
  placeholder,
  value,
  options,
  onChange,
  isLoading = false,
}) {
  const [isOpen, setIsOpen] = useState(false);
  const rootRef = useRef(null);
  const inputRef = useRef(null);

  useEffect(() => {
    function handleOutsideClick(event) {
      if (rootRef.current && !rootRef.current.contains(event.target)) {
        setIsOpen(false);
      }
    }

    function handleEscape(event) {
      if (event.key === 'Escape') {
        setIsOpen(false);
      }
    }

    document.addEventListener('mousedown', handleOutsideClick);
    document.addEventListener('keydown', handleEscape);

    return () => {
      document.removeEventListener('mousedown', handleOutsideClick);
      document.removeEventListener('keydown', handleEscape);
    };
  }, []);

  useEffect(() => {
    if (isOpen && inputRef.current) {
      inputRef.current.focus();
    }
  }, [isOpen]);

  const filteredOptions = useMemo(() => {
    const normalizedValue = value.trim().toLowerCase();

    if (!normalizedValue) {
      return options;
    }

    return options.filter((option) => option.toLowerCase().includes(normalizedValue));
  }, [options, value]);

  const hasValue = Boolean(value);

  return (
    <div className={styles.field} ref={rootRef}>
      <span className={styles.label}>{label}</span>

      <div className={`${styles.trigger} ${isOpen ? styles.triggerOpen : ''}`}>
        <input
          ref={inputRef}
          className={`${styles.input} ${hasValue ? styles.triggerValue : styles.triggerPlaceholder}`}
          type="text"
          value={isLoading ? 'Carregando...' : value}
          placeholder={placeholder}
          onFocus={() => setIsOpen(true)}
          onChange={(event) => {
            onChange(event.target.value);
            if (!isOpen) {
              setIsOpen(true);
            }
          }}
          disabled={isLoading}
          aria-expanded={isOpen}
          aria-label={label}
        />

        <button
          className={`${styles.chevronButton} ${isOpen ? styles.chevronButtonOpen : ''}`}
          type="button"
          onClick={() => setIsOpen((current) => !current)}
          aria-label={isOpen ? `Fechar filtro de ${label}` : `Abrir filtro de ${label}`}
        >
          <span className={`${styles.chevron} ${isOpen ? styles.chevronOpen : ''}`}>
          <svg viewBox="0 0 24 24" aria-hidden="true">
            <path d="M6 9.5 12 15l6-5.5" />
          </svg>
          </span>
        </button>
      </div>

      {isOpen && !isLoading && (
        <div className={styles.menu}>
          <div className={styles.menuHeader}>
            <p className={styles.menuHint}>
              Digite para filtrar ou selecione uma opcao da lista.
            </p>
          </div>

          <button
            className={`${styles.option} ${!value ? styles.optionActive : ''}`}
            type="button"
            onClick={() => {
              onChange('');
              setIsOpen(false);
            }}
          >
            Todos
          </button>

          {filteredOptions.map((option) => (
            <button
              key={option}
              className={`${styles.option} ${value === option ? styles.optionActive : ''}`}
              type="button"
              onClick={() => {
                onChange(option);
                setIsOpen(false);
              }}
            >
              {option}
            </button>
          ))}

          {filteredOptions.length === 0 && (
            <div className={styles.emptyState}>
              Nenhuma opcao encontrada para "{value}".
            </div>
          )}
        </div>
      )}
    </div>
  );
}

export default function FilterBar({
  projectValue,
  accountValue,
  projectOptions,
  accountOptions,
  filtersLoading,
  onProjectChange,
  onAccountChange,
  onSubmit,
  onClear,
}) {
  return (
    <form className={styles.bar} onSubmit={onSubmit}>
      <div className={styles.copy}>
        <p className={styles.eyebrow}>Visao operacional</p>
        <h2 className={styles.title}>Chamados ativos por conta e projeto</h2>
      </div>

      <div className={styles.controls}>
        <FilterDropdown
          label="Conta"
          placeholder="Selecione uma conta"
          value={accountValue}
          options={accountOptions}
          onChange={onAccountChange}
          isLoading={filtersLoading}
        />

        <FilterDropdown
          label="Projeto"
          placeholder="Selecione um projeto"
          value={projectValue}
          options={projectOptions}
          onChange={onProjectChange}
          isLoading={filtersLoading}
        />

        <div className={styles.actions}>
          <button className={styles.primaryButton} type="submit">
            Aplicar filtros
          </button>
          <button className={styles.secondaryButton} type="button" onClick={onClear}>
            Limpar
          </button>
        </div>
      </div>
    </form>
  );
}
