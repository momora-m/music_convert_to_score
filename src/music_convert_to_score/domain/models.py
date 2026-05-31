from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class AudioSource:
    path: Path


@dataclass(frozen=True)
class OutputDirectory:
    path: Path


@dataclass(frozen=True)
class TranscriptionParams:
    onset_threshold: float | None = None
    frame_threshold: float | None = None
    minimum_note_length_ms: float | None = None


@dataclass(frozen=True)
class MidiArtifact:
    path: Path


@dataclass(frozen=True)
class MusicXmlArtifact:
    path: Path


@dataclass(frozen=True)
class PdfArtifact:
    path: Path


@dataclass(frozen=True)
class TranscriptionJob:
    audio: AudioSource
    output: OutputDirectory
    params: TranscriptionParams = field(default_factory=TranscriptionParams)
    write_musicxml: bool = True
    write_pdf: bool = False


@dataclass(frozen=True)
class TranscriptionResult:
    midi: tuple[MidiArtifact, ...]
    musicxml: tuple[MusicXmlArtifact, ...]
    pdf: tuple[PdfArtifact, ...] = ()
