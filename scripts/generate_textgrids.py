"""Crée des TextGrid Praat pré-remplis pour le corpus TTS wolof.

Les frontières des mots et des segments sont des estimations proportionnelles :
elles servent à accélérer l'annotation manuelle dans Praat, pas à constituer
un alignement forcé validé. La tier ``phones_provisoires`` applique une G2P
orthographique volontairement transparente ; toute frontière et toute valeur
IPA doivent être contrôlées sur le signal.

Exemple :
    python generate_textgrids.py --manifest corpus_prototype/manifest.csv
"""

from __future__ import annotations

import argparse
import csv
import re
import wave
from pathlib import Path


# Les graphèmes multicaractères doivent être analysés avant les caractères seuls.
GRAPHEMES = ("ng", "nj", "nt", "nd", "mb", "mp", "nk", "nc", "ñ", "ŋ", "ë", "ó")
IPA = {
    "a": "a", "e": "e", "ë": "ə", "i": "i", "o": "o", "ó": "ɔ", "u": "u",
    "b": "b", "c": "t͡ʃ", "d": "d", "f": "f", "g": "g", "j": "d͡ʒ",
    "k": "k", "l": "l", "m": "m", "n": "n", "ñ": "ɲ", "ŋ": "ŋ", "p": "p",
    "q": "q", "r": "r", "s": "s", "t": "t", "w": "w", "x": "x", "y": "j",
    "h": "h", "v": "v", "z": "z", "ng": "ŋ", "nj": "ɲd͡ʒ", "nt": "nt",
    "nd": "nd", "mb": "mb", "mp": "mp", "nk": "ŋk", "nc": "ɲt͡ʃ",
}
WORD_RE = re.compile(r"[A-Za-zÀ-ÖØ-öø-ÿÑñŊŋËëÓó]+(?:[-'][A-Za-zÀ-ÖØ-öø-ÿÑñŊŋËëÓó]+)*")


def repair_mojibake(value: str) -> str:
    """Répare uniquement les chaînes UTF-8 lues accidentellement en latin-1."""
    if "Ã" not in value and "Â" not in value:
        return value
    try:
        return value.encode("latin-1").decode("utf-8")
    except UnicodeError:
        return value


def graphemes(word: str) -> list[str]:
    clean = word.lower().replace("-", "").replace("'", "")
    result, index = [], 0
    while index < len(clean):
        match = next((g for g in GRAPHEMES if clean.startswith(g, index)), None)
        result.append(match or clean[index])
        index += len(match or clean[index])
    return result


def intervals_for_words(text: str, duration: float) -> list[tuple[float, float, str]]:
    words = WORD_RE.findall(text)
    if not words:
        return [(0.0, duration, "")]
    weights = [max(1, len(graphemes(word))) for word in words]
    total = sum(weights)
    start, intervals = 0.0, []
    for number, (word, weight) in enumerate(zip(words, weights)):
        end = duration if number == len(words) - 1 else start + duration * weight / total
        intervals.append((start, end, word))
        start = end
    return intervals


def phoneme_intervals(words: list[tuple[float, float, str]]) -> list[tuple[float, float, str]]:
    intervals = []
    for start, end, word in words:
        units = graphemes(word)
        for number, unit in enumerate(units):
            unit_start = start + (end - start) * number / len(units)
            unit_end = end if number == len(units) - 1 else start + (end - start) * (number + 1) / len(units)
            intervals.append((unit_start, unit_end, IPA.get(unit, f"?{unit}")))
    return intervals


def q(text: str) -> str:
    return text.replace('"', '""').replace("\n", " ")


def tier(name: str, xmax: float, intervals: list[tuple[float, float, str]], index: int) -> list[str]:
    lines = [f"    item [{index}]:", '        class = "IntervalTier"', f'        name = "{name}"', "        xmin = 0", f"        xmax = {xmax:.6f}", f"        intervals: size = {len(intervals)}"]
    for number, (start, end, label) in enumerate(intervals, 1):
        lines.extend((f"        intervals [{number}]:", f"            xmin = {start:.6f}", f"            xmax = {end:.6f}", f'            text = "{q(label)}"'))
    return lines


def textgrid(text: str, duration: float) -> str:
    words = intervals_for_words(text, duration)
    phones = phoneme_intervals(words)
    review = [(0.0, duration, "A_VERIFIER : frontières et IPA provisoires")]
    lines = ['File type = "ooTextFile"', 'Object class = "TextGrid"', "", "xmin = 0", f"xmax = {duration:.6f}", "tiers? <exists>", "size = 4", "item []:"]
    lines += tier("transcription", duration, [(0.0, duration, text)], 1)
    lines += tier("mots_estimes", duration, words, 2)
    lines += tier("phones_provisoires", duration, phones, 3)
    lines += tier("controle_manuel", duration, review, 4)
    return "\n".join(lines) + "\n"


def wav_duration(path: Path) -> float:
    with wave.open(str(path), "rb") as wav:
        return wav.getnframes() / wav.getframerate()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=Path("corpus_prototype/manifest.csv"))
    parser.add_argument("--audio-dir", type=Path, default=None)
    parser.add_argument("--output-dir", type=Path, default=Path("corpus_prototype/textgrids_pre_remplis"))
    parser.add_argument("--overwrite", action="store_true", help="Remplace les TextGrid existants.")
    args = parser.parse_args()
    audio_dir = args.audio_dir or args.manifest.parent / "audio"
    args.output_dir.mkdir(parents=True, exist_ok=True)
    created = skipped = missing = 0
    with args.manifest.open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            filename = row["fichier_audio"]
            sound = audio_dir / filename
            output = args.output_dir / (Path(filename).stem + ".TextGrid")
            if not sound.exists():
                missing += 1
                continue
            if output.exists() and not args.overwrite:
                skipped += 1
                continue
            duration = wav_duration(sound)
            text = repair_mojibake(row["texte"]).strip()
            output.write_text(textgrid(text, duration), encoding="utf-8")
            created += 1
    print(f"TextGrid créés : {created}; ignorés : {skipped}; audio manquants : {missing}")
    print(f"Dossier : {args.output_dir}")


if __name__ == "__main__":
    main()
