from __future__ import annotations

from typing import Protocol

from music_convert_to_score.domain.models import (
    MidiArtifact,
    MusicXmlArtifact,
    PdfArtifact,
    TranscriptionJob,
)


class AudioTranscriber(Protocol):
    def transcribe(self, job: TranscriptionJob) -> list[MidiArtifact]: ...


class ScoreExporter(Protocol):
    def export(self, midi: MidiArtifact) -> MusicXmlArtifact: ...


class ScorePdfRenderer(Protocol):
    def render(self, musicxml: MusicXmlArtifact) -> PdfArtifact: ...
