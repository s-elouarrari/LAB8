# TP 8 : Gestion de contexte avancée en Python

## Contenu du dépôt
- `context_ex1.py` : Exercice 1 — `TempFileWriter`, `@contextmanager` et `ExitStack`.
- `context_ex2.py` : Exercice 2 — `ConnectionManager` avec `LoggerMixin`, `ExitStack` et gestion d'erreur.
- `batch_processor.py` : Exercice 3 — Gestionnaire `BatchProcessor` ouvrant un CSV d'opérations et un `journal.log` avec fermeture garantie (`csv`, `datetime`, `contextlib`).
- `operations.csv` : Fichier CSV de test pour `BatchProcessor`.

## Exécution
```bash
python context_ex1.py
python context_ex2.py
python batch_processor.py