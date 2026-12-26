from contextlib import ExitStack
import csv
from datetime import datetime


class BatchProcessor:
    """
    Gestionnaire de contexte traitant un fichier CSV d'opérations tout en
    journalisant automatiquement le début, la fin et les éventuelles erreurs
    dans un fichier journal.log.
    """

    def __init__(self, csv_path: str, log_path: str = "journal.log"):
        self.csv_path = csv_path
        self.log_path = log_path
        self._stack = None
        self._csv_file = None
        self._log_file = None
        self.reader = None

    def _ecrire_log(self, message: str) -> None:
        """Écrit une entrée horodatée dans le fichier de log."""
        if self._log_file and not self._log_file.closed:
            horodatage = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            self._log_file.write(f"[{horodatage}] {message}\n")
            self._log_file.flush()

    def __enter__(self):
        self._stack = ExitStack()
        try:
            self._log_file = self._stack.enter_context(
                open(self.log_path, mode="a", encoding="utf-8")
            )
            self._ecrire_log(f"DEBUT du batch pour le fichier : {self.csv_path}")

            self._csv_file = self._stack.enter_context(
                open(self.csv_path, mode="r", encoding="utf-8", newline="")
            )
            self.reader = csv.reader(self._csv_file)
            return self
        except OSError as e:
            self._ecrire_log(f"ERREUR d'ouverture de fichier : {e}")
            self._stack.close()
            raise

    def traiter(self, simuler_erreur_a_ligne: int | None = None) -> int:
        """Exécute un traitement simulé pour chaque ligne du CSV."""
        compteur = 0
        for num_ligne, ligne in enumerate(self.reader, start=1):
            if not ligne or all(not c.strip() for c in ligne):
                continue

            if simuler_erreur_a_ligne == num_ligne:
                raise RuntimeError(f"Erreur simulée pendant la ligne {num_ligne}")

            operation = " | ".join(champ.strip() for champ in ligne)
            print(f"[Ligne {num_ligne}] Opération exécutée : {operation}")
            self._ecrire_log(f"Traitement réussi - Ligne {num_ligne} : {operation}")
            compteur += 1
        return compteur

    def __exit__(self, exc_type, exc_val, exc_tb):
        try:
            if exc_type is not None:
                self._ecrire_log(
                    f"ERREUR durant le batch : {exc_type.__name__} — {exc_val}"
                )
            else:
                self._ecrire_log(f"FIN du batch réussie pour : {self.csv_path}")
        except OSError as e:
            print(f"Erreur d'écriture dans le journal : {e}")
        finally:
            if self._stack is not None:
                self._stack.close()
        # Retourne False pour propager l'exception si elle a eu lieu
        return False


if __name__ == "__main__":
    # 1. Exécution nominale
    print("=== Test 1 : Exécution normale ===")
    try:
        with BatchProcessor("operations.csv", "journal.log") as batch:
            nb = batch.traiter()
            print(f"Total d'opérations traitées : {nb}")
    except (OSError, RuntimeError) as e:
        print(f"Exception interceptée : {e}")

    # 2. Exécution avec exception simulée (les deux fichiers restent fermés proprement)
    print("\n=== Test 2 : Simulation d'erreur ===")
    try:
        with BatchProcessor("operations.csv", "journal.log") as batch:
            batch.traiter(simuler_erreur_a_ligne=2)
    except (OSError, RuntimeError) as e:
        print(f"Exception interceptée après fermeture propre : {e}")