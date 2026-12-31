"""Ultron's voice: a deep Edge neural voice plus a metallic, layered effect.

Used by the desktop app, the HUD (/v1/ultron/speak) and Telegram voice notes.
ponytail: plain numpy/scipy filters (comb + doubling + ring mod), no DSP library.
Tune with ULTRON_VOICE / ULTRON_PITCH / ULTRON_FX (0 = clean, 1 = default, 2 = heavy).
"""

from __future__ import annotations

import asyncio
import functools
import io
import os
import re
import threading

import numpy as np

from ultron import languages

VOICE = os.environ.get("ULTRON_VOICE", "en-US-ChristopherNeural")
PITCH = os.environ.get("ULTRON_PITCH", "-12Hz")
RATE = os.environ.get("ULTRON_RATE", "-6%")
def is_hindi(text: str) -> bool:
    return False


def fx(audio: np.ndarray, sr: int, amount: float | None = None) -> np.ndarray:
    """Metallic resonance + a second, slightly late voice + a faint digital buzz."""
    from scipy.signal import butter, lfilter

    k = float(os.environ.get("ULTRON_FX", "1")) if amount is None else amount
    x = audio.mean(axis=1) if audio.ndim > 1 else audio
    x = x.astype(np.float32)
    if k <= 0:
        return x
    d = int(sr * 0.0085)  # ~118 Hz comb = hollow metal-mask ring
    a = np.zeros(d + 1)
    a[0], a[d] = 1.0, -0.5
    comb = lfilter([1.0], a, x)
    late = np.concatenate([np.zeros(int(sr * 0.021), np.float32), x])[
        : len(x)
    ]  # layered "many voices"
    b, a2 = butter(2, 260 / (sr / 2))
    low = lfilter(b, a2, x)
    t = np.arange(len(x)) / sr
    ring = x * np.sin(2 * np.pi * 46 * t)
    y = x + k * (0.32 * comb + 0.28 * late + 0.55 * low + 0.12 * ring)
    peak = float(np.max(np.abs(y))) or 1.0
    return (y / peak * 0.9).astype(np.float32)


def trim(audio: np.ndarray, sr: int) -> np.ndarray:
    """Cut the silence around a sentence down to a breath: Edge adds about a second,
    which was heard as Ultron being slow, before and between its sentences."""
    loud = np.flatnonzero(
        np.abs(audio if audio.ndim == 1 else audio.mean(axis=1)) > 0.01
    )
    if not len(loud):
        return audio
    return audio[max(0, loud[0] - int(sr * 0.03)) : loud[-1] + int(sr * 0.2)]


def warm() -> None:
    """Import the voice libraries in the background so the first reply isn't late.

    scipy.signal alone took ~40 s to import on a busy PC, and the HUD waited on
    it before speaking the first sentence after every server start.
    """

    def load() -> None:
        import edge_tts  # noqa: F401
        import scipy.signal  # noqa: F401
        import soundfile  # noqa: F401

    threading.Thread(target=load, name="ultron-voice-warm", daemon=True).start()


def synth(text: str, voice: str | None = None, *, tone: str = "ultron") -> tuple[np.ndarray, int]:
    """Text -> (mono float32 audio with the Ultron effect, sample rate). Needs internet
    (Edge TTS), about a second: short lines it says often ("Done.") are kept."""
    from pathlib import Path
    import hashlib
    voice = "en-US-ChristopherNeural"
    if tone=="anger":
        tone="metal"
    if tone=="zark":
        tone="zarq"
    index=hashlib.sha256((tone+"|"+text.strip()).encode()).hexdigest()
    clip=Path(__file__).parent/"zarq_audio"/(index+".wav")
    if clip.is_file():
        import soundfile as sf
        return sf.read(str(clip),dtype="float32")
    if tone in ("zarq","shadow","anger","soft","joy"):
        return _styled(text, voice, tone) if len(text)<=150 else _synth(text,voice,tone)
    if len(text) <= 60:
        return _short(text, voice)
    return _synth(text, voice)


@functools.lru_cache(maxsize=64)
def _short(text: str, voice: str | None) -> tuple[np.ndarray, int]:
    audio, sr = _synth(text, voice)
    audio.flags.writeable = False  # shared by every later caller
    return audio, sr


@functools.lru_cache(maxsize=36)
def _styled(text,voice,tone):
    wave,sr=_synth(text,voice,tone)
    wave.flags.writeable=False
    return wave,sr


def _synth(text: str, voice: str | None, tone="ultron") -> tuple[np.ndarray, int]:
    import edge_tts
    import soundfile as sf

    pitch,rate,amount={
        "zarq":("+2Hz","+1%",0.24),"joy":("+7Hz","+5%",0.18),
        "shadow":("-19Hz","-19%",1.42),"anger":("-11Hz","+3%",1.24),
        "soft":("-1Hz","-8%",0.15)
    }.get(tone,(PITCH,RATE,None))
    speaker=voice or VOICE
    if tone in ("zarq","joy","soft"):
        speaker="en-US-BrianNeural"
    async def grab() -> bytes:
        buf = b""
        async for chunk in edge_tts.Communicate(
            text,
            speaker,
            rate=rate,
            pitch=pitch,
        ).stream():
            if chunk["type"] == "audio":
                buf += chunk["data"]
        return buf

    data, sr = sf.read(io.BytesIO(asyncio.run(grab())), dtype="float32")
    y=fx(trim(data, sr),sr,amount)
    if tone=="shadow":
        lag=int(.135*sr)
        y=(np.pad(y,(0,lag))*.78 + np.pad(y,(lag,0))*.15).astype(np.float32)
    return y,sr


def wav_bytes(
    audio: np.ndarray, sr: int, fmt: str = "WAV", subtype: str | None = None
) -> bytes:
    import soundfile as sf

    out = io.BytesIO()
    sf.write(out, audio, sr, format=fmt, subtype=subtype)
    return out.getvalue()


if __name__ == "__main__":
    import sys

    sr = 24000
    tone = np.sin(2 * np.pi * 220 * np.arange(sr) / sr).astype(np.float32) * 0.5
    y = fx(tone, sr)
    assert (
        y.shape == tone.shape and np.max(np.abs(y)) <= 0.91 and not np.allclose(y, tone)
    )
    assert np.allclose(fx(tone, sr, 0), tone)
    print("ultron fx ok")
    if len(sys.argv) > 1:  # python -m ultron.ultron_voice out.wav "text"
        a, r = synth(
            sys.argv[2] if len(sys.argv) > 2 else "I am Zark. How can I help?"
        )
        open(sys.argv[1], "wb").write(wav_bytes(a, r))
        print("wrote", sys.argv[1])
