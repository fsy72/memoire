import os
from pathlib import Path

from huggingface_hub import snapshot_download

MODEL_DIR = Path(
    os.environ.get("OOLEL_MODEL_DIR", "/opt/oolel-model")
)

REPO_ID = "soynade-research/Oolel-Voices"

MARKER = MODEL_DIR / ".download_complete"


def main():
    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    # Si le téléchargement est déjà terminé,
    # on ne télécharge plus rien.
    if MARKER.exists():
        print("Le modèle Oolel est déjà disponible.")
        return

    print(f"Téléchargement du modèle : {REPO_ID}")

    snapshot_download(
        repo_id=REPO_ID,
        local_dir=str(MODEL_DIR),
        max_workers=2,
    )

    # Marquer le téléchargement comme terminé
    MARKER.write_text("complete", encoding="utf-8")

    print("Téléchargement du modèle terminé.")


if __name__ == "__main__":
    main()
