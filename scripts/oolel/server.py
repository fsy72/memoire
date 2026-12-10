"""
Serveur API FastAPI pour la synthèse vocale Wolof (soynade-research/Oolel-Voices).
Expose les endpoints REST (/api/health, /api/samples, /api/synthesize, /api/synthesize-json)
avec support du clonage vocal optionnel via audio de référence.
"""

from __future__ import annotations

import base64
import os
import tempfile
from pathlib import Path
from typing import Optional

import torch
from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from oolel_tts import DEFAULT_MODEL_DIR, get_model, synthesize_to_bytes

app = FastAPI(
    title="Oolel-Voices Wolof TTS API",
    description="API de synthèse vocale et clonage vocal wolof basée sur soynade-research/Oolel-Voices",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["X-Inference-Time", "X-Audio-Duration", "Content-Disposition"],
)


class SynthesizeRequest(BaseModel):
    text: str = Field(..., description="Texte en wolof à vocaliser")
    cfg_weight: float = Field(0.5, ge=0.0, le=1.0, description="Poids CFG (fidélité)")
    exaggeration: float = Field(0.2, ge=0.0, le=1.0, description="Expressivité émotionnelle")
    temperature: float = Field(0.3, ge=0.05, le=1.5, description="Température d'échantillonnage")


SAMPLE_PHRASES = [
    {
        "wolof": "Salaamalekum, na nga def?",
        "french": "Bonjour, comment vas-tu ?",
        "category": "Saluer",
    },
    {
        "wolof": "Suba ñun ñépp nañu dajé fii ci école bi, bu soobee Yàlla.",
        "french": "Demain, nous nous réunirons ici à l'école si Dieu le veut.",
        "category": "Quotidien",
    },
    {
        "wolof": "Jërëjëf ci liggéey bu rafet bi.",
        "french": "Merci pour ce beau travail.",
        "category": "Remercier",
    },
]


_LOAD_ERROR: Optional[str] = None
_IS_LOADING: bool = True


@app.on_event("startup")
def startup_event():
    """Précharge Oolel-Voices au démarrage du serveur."""
    global _LOAD_ERROR, _IS_LOADING
    _IS_LOADING = True
    try:
        get_model()
        _LOAD_ERROR = None
        print("[API] Oolel-Voices préchargé avec succès.")
    except Exception as e:
        _LOAD_ERROR = str(e)
        print(f"[API] Erreur lors du chargement d'Oolel-Voices : {e}")
    finally:
        _IS_LOADING = False


@app.get("/api/health")
def health():
    """Vérifie l'état de l'API et du modèle Oolel-Voices."""
    is_cuda = torch.cuda.is_available()
    loaded = False
    sample_rate = 22050
    error_msg = _LOAD_ERROR

    if not _IS_LOADING and _LOAD_ERROR is None:
        try:
            model = get_model()
            loaded = True
            sample_rate = int(model.sr)
        except Exception as e:
            error_msg = str(e)

    status = "ready" if loaded else ("loading" if _IS_LOADING else "error")

    return {
        "status": status,
        "model": "soynade-research/Oolel-Voices",
        "architecture": "T3 + S3Gen (Oolel-Voices)",
        "device": "cuda" if is_cuda else "cpu",
        "sample_rate": sample_rate,
        "model_exists": Path(DEFAULT_MODEL_DIR).exists(),
        "supports_voice_cloning": True,
        **({"error": error_msg} if error_msg else {}),
    }


@app.get("/api/samples")
def get_samples():
    """Retourne des phrases d'exemples en wolof."""
    return SAMPLE_PHRASES


async def _parse_synthesize_input(request: Request) -> tuple[SynthesizeRequest, Optional[str]]:
    """Extrait les paramètres JSON ou multipart/form-data (avec audio de référence optionnel)."""
    content_type = request.headers.get("content-type", "")
    temp_ref_path: Optional[str] = None

    if "multipart/form-data" in content_type:
        form = await request.form()
        text = str(form.get("text") or "")
        cfg_weight = float(form.get("cfg_weight") or 0.5)
        exaggeration = float(form.get("exaggeration") or 0.2)
        temperature = float(form.get("temperature") or 0.3)

        upload = form.get("reference_audio")
        if upload is not None and hasattr(upload, "read"):
            data = await upload.read()
            if data:
                suffix = Path(getattr(upload, "filename", "") or "ref.wav").suffix or ".wav"
                with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
                    tmp.write(data)
                    temp_ref_path = tmp.name

        req = SynthesizeRequest(
            text=text,
            cfg_weight=cfg_weight,
            exaggeration=exaggeration,
            temperature=temperature,
        )
        return req, temp_ref_path

    try:
        payload = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Corps de requête JSON ou multipart invalide.")

    return SynthesizeRequest(**payload), None


@app.post("/api/synthesize")
async def synthesize_audio(request: Request):
    """
    Génère un flux audio WAV avec Oolel-Voices.
    Accepte JSON ou multipart/form-data (pour fournir un audio de référence optionnel).
    """
    req, temp_ref_path = await _parse_synthesize_input(request)
    try:
        clean_text = req.text.strip()
        if not clean_text:
            raise HTTPException(status_code=400, detail="Veuillez fournir un texte wolof non vide.")

        try:
            wav_bytes, sample_rate, duration, elapsed = synthesize_to_bytes(
                text=clean_text,
                reference_audio_path=temp_ref_path,
                cfg_weight=req.cfg_weight,
                exaggeration=req.exaggeration,
                temperature=req.temperature,
            )
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Erreur de synthèse Oolel-Voices : {e}")

        headers = {
            "Content-Type": "audio/wav",
            "Content-Disposition": 'inline; filename="synthese_oolel_wolof.wav"',
            "X-Inference-Time": f"{elapsed:.3f}",
            "X-Audio-Duration": f"{duration:.3f}",
        }
        return Response(content=wav_bytes, media_type="audio/wav", headers=headers)
    finally:
        if temp_ref_path and os.path.exists(temp_ref_path):
            try:
                os.remove(temp_ref_path)
            except OSError:
                pass


@app.post("/api/synthesize-json")
async def synthesize_audio_json(request: Request):
    """Génère l'audio et le retourne encodé en base64 dans un objet JSON."""
    req, temp_ref_path = await _parse_synthesize_input(request)
    try:
        clean_text = req.text.strip()
        if not clean_text:
            raise HTTPException(status_code=400, detail="Veuillez fournir un texte wolof non vide.")

        try:
            wav_bytes, sample_rate, duration, elapsed = synthesize_to_bytes(
                text=clean_text,
                reference_audio_path=temp_ref_path,
                cfg_weight=req.cfg_weight,
                exaggeration=req.exaggeration,
                temperature=req.temperature,
            )
            b64_audio = base64.b64encode(wav_bytes).decode("utf-8")
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Erreur de synthèse Oolel-Voices : {e}")

        return {
            "text": req.text,
            "sample_rate": sample_rate,
            "duration": round(duration, 3),
            "inference_time": round(elapsed, 3),
            "audio_base64": f"data:audio/wav;base64,{b64_audio}",
        }
    finally:
        if temp_ref_path and os.path.exists(temp_ref_path):
            try:
                os.remove(temp_ref_path)
            except OSError:
                pass


@app.get("/")
def root():
    """Point d'entrée racine de l'API Oolel-Voices."""
    return {
        "name": "Oolel-Voices Wolof TTS API",
        "status": "online",
        "license": "AGPL-3.0",
        "documentation": "/docs",
        "endpoints": {
            "health": "/api/health",
            "samples": "/api/samples",
            "synthesize": "POST /api/synthesize",
            "synthesize_json": "POST /api/synthesize-json",
        },
    }


if __name__ == "__main__":
    import uvicorn

    port = int(os.environ.get("PORT", 8001))
    print(f"Lancement du serveur Oolel-Voices TTS sur http://localhost:{port}")
    uvicorn.run("server:app", host="0.0.0.0", port=port, reload=False)
