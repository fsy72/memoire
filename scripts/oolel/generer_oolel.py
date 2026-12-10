"""Génère un WAV wolof avec l'image Docker Oolel-Voices."""

from __future__ import annotations

import argparse
from pathlib import Path

import torch
import torchaudio
from transformers import AutoModel


MODEL_DIR = "/opt/oolel-model"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Synthèse vocale wolof avec Oolel-Voices")
    parser.add_argument("--text", required=True, help="Texte wolof à prononcer.")
    parser.add_argument(
        "--reference-audio",
        required=True,
        help="Chemin, dans le conteneur, d'un WAV de référence pour le clonage vocal.",
    )
    parser.add_argument("--output", default="/output/oolel.wav", help="WAV de sortie.")
    parser.add_argument("--cfg-weight", type=float, default=0.5)
    parser.add_argument("--exaggeration", type=float, default=0.2)
    parser.add_argument("--temperature", type=float, default=0.3)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    reference_audio = Path(args.reference_audio)
    if not reference_audio.is_file():
        raise FileNotFoundError(f"Audio de référence introuvable : {reference_audio}")

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)

    model = AutoModel.from_pretrained(MODEL_DIR, trust_remote_code=True)
    if torch.cuda.is_available():
        model = model.cuda()

    with torch.inference_mode():
        wav = model.generate(
            args.text,
            audio_prompt_path=str(reference_audio),
            cfg_weight=args.cfg_weight,
            exaggeration=args.exaggeration,
            temperature=args.temperature,
        )

    # L'API du modèle retourne un tenseur mono ; torchaudio attend [canaux, échantillons].
    if wav.ndim == 1:
        wav = wav.unsqueeze(0)
    torchaudio.save(str(output), wav.detach().cpu(), model.sr)
    print(f"WAV créé : {output} ({model.sr} Hz)")


if __name__ == "__main__":
    main()
