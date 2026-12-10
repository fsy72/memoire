"""
Module Oolel-Voices TTS (Text-to-Speech & Clonage Vocal Wolof)
Modèle : soynade-research/Oolel-Voices (Architecture T3 + S3Gen)
"""

from __future__ import annotations

import copy
import io
import os
import threading
import time
from pathlib import Path
from typing import Optional, Tuple

import numpy as np
import soundfile as sf
import torch
from transformers import AutoModel

DEFAULT_MODEL_DIR = os.environ.get("OOLEL_MODEL_DIR", "/opt/oolel-model")

_CACHED_MODEL = None
_DEFAULT_CONDS = None
_INFERENCE_LOCK = threading.Lock()


def get_model(model_dir: str = DEFAULT_MODEL_DIR, force_reload: bool = False):
    """
    Charge et met en cache le modèle Oolel-Voices.
    Sauvegarde les conditionnements par défaut (conds.pt) afin de pouvoir
    y revenir après une requête utilisant un audio de référence personnalisé.
    """
    global _CACHED_MODEL, _DEFAULT_CONDS

    if _CACHED_MODEL is not None and not force_reload:
        return _CACHED_MODEL

    model_path = Path(model_dir)
    target = str(model_path) if model_path.exists() else "soynade-research/Oolel-Voices"

    print(f"[oolel_tts] Chargement du modèle depuis {target}...")
    model = AutoModel.from_pretrained(target, trust_remote_code=True)
    if torch.cuda.is_available():
        model = model.cuda()

    _DEFAULT_CONDS = copy.deepcopy(getattr(model, "_conds", None))
    _CACHED_MODEL = model
    print(f"[oolel_tts] Modèle chargé avec succès (CUDA: {torch.cuda.is_available()}, sr: {model.sr} Hz)")
    return model


def synthesize_text(
    text: str,
    reference_audio_path: Optional[str] = None,
    cfg_weight: float = 0.5,
    exaggeration: float = 0.2,
    temperature: float = 0.3,
) -> Tuple[np.ndarray, int, float]:
    """
    Génère l'audio wolof avec Oolel-Voices.
    Retourne : (tableau numpy float32, sample_rate, temps de calcul en secondes)
    """
    clean_text = (text or "").strip()
    if not clean_text:
        raise ValueError("Le texte à synthétiser est vide.")

    model = get_model()

    with _INFERENCE_LOCK:
        if reference_audio_path:
            ref_path = Path(reference_audio_path)
            if not ref_path.is_file():
                raise FileNotFoundError(f"Audio de référence introuvable : {ref_path}")
            prompt_arg = str(ref_path)
        else:
            # Restaure la voix par défaut intégrée (conds.pt)
            if _DEFAULT_CONDS is not None:
                model._conds = copy.deepcopy(_DEFAULT_CONDS)
            prompt_arg = None

        t0 = time.time()
        with torch.inference_mode():
            wav = model.generate(
                clean_text,
                audio_prompt_path=prompt_arg,
                cfg_weight=float(cfg_weight),
                exaggeration=float(exaggeration),
                temperature=float(temperature),
            )
        elapsed = time.time() - t0

    audio_arr = wav.squeeze().detach().cpu().numpy().astype(np.float32)
    return audio_arr, int(model.sr), elapsed


def synthesize_to_bytes(
    text: str,
    reference_audio_path: Optional[str] = None,
    cfg_weight: float = 0.5,
    exaggeration: float = 0.2,
    temperature: float = 0.3,
) -> Tuple[bytes, int, float, float]:
    """
    Synthétise le texte et retourne le WAV en mémoire.
    Retourne : (wav_bytes, sample_rate, duration_seconds, elapsed_seconds)
    """
    audio_arr, sample_rate, elapsed = synthesize_text(
        text=text,
        reference_audio_path=reference_audio_path,
        cfg_weight=cfg_weight,
        exaggeration=exaggeration,
        temperature=temperature,
    )

    buffer = io.BytesIO()
    sf.write(buffer, audio_arr, sample_rate, format="WAV")
    wav_bytes = buffer.getvalue()
    duration = len(audio_arr) / sample_rate
    return wav_bytes, sample_rate, duration, elapsed
