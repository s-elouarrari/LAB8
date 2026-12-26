from contextlib import ExitStack
from datetime import datetime


class LoggerMixin:
    """Mixin fournissant une journalisation horodatée."""

    def log(self, message: str) -> None:
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {message}")


# --- Partie 1 : Classe ConnectionManager ---
class ConnectionManager(LoggerMixin):
    """Gestionnaire de contexte simulant la connexion à un service externe."""

    def __init__(self, service_name: str):
        self.service_name = service_name

    def __enter__(self):
        self.log(f"Connexion à {self.service_name} établie.")
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.log(f"Déconnexion de {self.service_name}.")
        if exc_type:
            self.log(f"Erreur détectée : {exc_type.__name__} — {exc_value}")
        # Retourne False pour laisser l'exception se propager
        return False


if __name__ == "__main__":
    # --- Partie 2 : Composition avec ExitStack et fichier log.txt ---
    with ExitStack() as stack:
        log = stack.enter_context(open("log.txt", "a", encoding="utf-8"))
        conn = stack.enter_context(ConnectionManager("Serveur X"))
        log.write(f"[{datetime.now()}] Tâche effectuée sur {conn.service_name}\n")

    print("\n--- Test simulation d'erreur ---")
    # --- Partie 3 : Simulation d'erreur ---
    try:
        with ExitStack() as stack:
            log = stack.enter_context(open("log.txt", "a", encoding="utf-8"))
            conn = stack.enter_context(ConnectionManager("Base Y"))
            log.write(f"[{datetime.now()}] Début du traitement sur {conn.service_name}\n")
            raise RuntimeError("Erreur de traitement")
    except RuntimeError as e:
        print(f"Exception attrapée après fermeture propre des ressources : {e}")