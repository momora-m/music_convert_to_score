"""Application layer: TranscribeAudioToScore (TDD)."""

from pathlib import Path

import pytest

from music_convert_to_score.application.transcribe import TranscribeAudioToScore
from music_convert_to_score.domain.exceptions import TranscriptionError
from music_convert_to_score.domain.models import (
    AudioSource,
    MidiArtifact,
    MusicXmlArtifact,
    OutputDirectory,
    TranscriptionJob,
)


class FakeTranscriber:
    def __init__(self, midi: list[MidiArtifact]) -> None:
        self._midi = midi

    def transcribe(self, job: TranscriptionJob) -> list[MidiArtifact]:
        return self._midi


class FakeExporter:
    def export(self, midi: MidiArtifact) -> MusicXmlArtifact:
        return MusicXmlArtifact(midi.path.with_suffix(".musicxml"))


def _job(*, write_musicxml: bool) -> TranscriptionJob:
    return TranscriptionJob(
        audio=AudioSource(Path("in/song.mp3")),
        output=OutputDirectory(Path("out")),
        write_musicxml=write_musicxml,
    )


def test_execute_returns_only_midi_when_write_musicxml_is_false() -> None:
    midi = MidiArtifact(Path("out/song.mid"))
    use_case = TranscribeAudioToScore(FakeTranscriber([midi]), FakeExporter())

    result = use_case.execute(_job(write_musicxml=False))

    assert result.midi == (midi,)
    assert result.musicxml == ()


def test_execute_returns_midi_and_musicxml_when_write_musicxml_is_true() -> None:
    midi = MidiArtifact(Path("out/song.mid"))
    use_case = TranscribeAudioToScore(FakeTranscriber([midi]), FakeExporter())

    result = use_case.execute(_job(write_musicxml=True))

    assert result.midi == (midi,)
    assert result.musicxml == (MusicXmlArtifact(Path("out/song.musicxml")),)


def test_execute_raises_when_transcriber_returns_no_midi() -> None:
    use_case = TranscribeAudioToScore(FakeTranscriber([]), FakeExporter())

    with pytest.raises(TranscriptionError, match="No MIDI"):
        use_case.execute(_job(write_musicxml=False))
