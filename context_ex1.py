from contextlib import contextmanager, ExitStack
from datetime import datetime
from pathlib import Path


def log_action(message: str) -> None:
    """Journalise l'ouverture et la fermeture des ressources."""
    print(f"[LOG {datetime.now().strftime('%H:%M:%S')}] {message}")


# --- Partie 1 : Gestion manuelle avec __enter__ et __exit__ ---
class TempFileWriter:
    """Gestionnaire de contexte créant un fichier temporaire puis le supprimant à la sortie."""

    def __init__(self, filename: str = "temp.txt"):
        self.filepath = Path(filename)

    def __enter__(self):
        self.f = self.filepath.open("w", encoding="utf-8")
        log_action(f"Ouverture de {self.filepath} (TempFileWriter)")
        return self.f

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.f.close()
        if self.filepath.exists():
            self.filepath.unlink()
        log_action(f"Fermeture et suppression de {self.filepath} (TempFileWriter)")
        if exc_type is not None:
            log_action(f"Exception interceptée : {exc_type.__name__} - {exc_val}")
        # Retourne False pour propager l'exception si elle survient
        return False


# --- Partie 2 : Utilisation de contextlib.contextmanager ---
@contextmanager
def temp_file(filename: str = "temp.txt"):
    """Gestionnaire de contexte basé sur un générateur décoré."""
    path = Path(filename)
    f = path.open("w", encoding="utf-8")
    log_action(f"Ouverture de {path} (contextmanager)")
    try:
        yield f
    finally:
        f.close()
        if path.exists():
            path.unlink()
        log_action(f"Fermeture et suppression de {path} (contextmanager)")


# --- Partie 3 : Multiples ressources avec ExitStack ---
def ecrire_multiples_fichiers(paths: list[str], contenu: str = "test\n") -> None:
    """Ouvre plusieurs fichiers et garantit leur fermeture même en cas d'erreur."""
    with ExitStack() as stack:
        files = [stack.enter_context(open(p, "w", encoding="utf-8")) for p in paths]
        log_action(f"{len(files)} fichiers ouverts via ExitStack")
        for f in files:
            f.write(contenu)
    log_action("Tous les fichiers ont été fermés proprement par ExitStack")


if __name__ == "__main__":
    # Test Partie 1
    with TempFileWriter() as f:
        f.write("Contenu temporaire\n")

    # Test Partie 2
    with temp_file() as f:
        f.write("Autre test\n")

    # Test Partie 3
    ecrire_multiples_fichiers(["a.txt", "b.txt", "c.txt"])