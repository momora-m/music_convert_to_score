"""Input/output formats aligned with Basic Pitch + this CLI."""

from __future__ import annotations

from pathlib import Path

# Basic Pitch / librosa documented codecs (lowercase suffix including dot).
SUPPORTED_AUDIO_SUFFIXES: frozenset[str] = frozenset(
    {".mp3", ".ogg", ".wav", ".flac", ".m4a"}
)

OUTPUT_MIDI_SUFFIXES: frozenset[str] = frozenset({".mid", ".midi"})
OUTPUT_MUSICXML_SUFFIX = ".musicxml"
OUTPUT_PDF_SUFFIX = ".pdf"


def supported_audio_suffixes_display() -> str:
    return ", ".join(sorted(SUPPORTED_AUDIO_SUFFIXES))


def validate_audio_suffix(path: Path) -> None:
    suffix = path.suffix.lower()
    if suffix not in SUPPORTED_AUDIO_SUFFIXES:
        raise ValueError(
            f"Unsupported audio extension {suffix!r}. "
            f"Supported: {supported_audio_suffixes_display()}"
        )
