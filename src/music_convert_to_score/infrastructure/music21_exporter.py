from __future__ import annotations

from music21 import converter

from music_convert_to_score.domain.exceptions import TranscriptionError
from music_convert_to_score.domain.models import MidiArtifact, MusicXmlArtifact


class Music21ScoreExporter:
    def export(self, midi: MidiArtifact) -> MusicXmlArtifact:
        if not midi.path.is_file():
            raise TranscriptionError(f"MIDI file not found: {midi.path}")

        target = midi.path.with_suffix(".musicxml")
        target.parent.mkdir(parents=True, exist_ok=True)

        score = converter.parse(str(midi.path))
        score.write("musicxml", fp=str(target))
        return MusicXmlArtifact(target)
