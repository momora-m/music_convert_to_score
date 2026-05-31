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
    PdfArtifact,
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


class FakePdfRenderer:
    def render(self, musicxml: MusicXmlArtifact) -> PdfArtifact:
        return PdfArtifact(musicxml.path.with_suffix(".pdf"))


def _job(*, write_musicxml: bool = True, write_pdf: bool = False) -> TranscriptionJob:
    return TranscriptionJob(
        audio=AudioSource(Path("in/song.mp3")),
        output=OutputDirectory(Path("out")),
        write_musicxml=write_musicxml,
        write_pdf=write_pdf,
    )


def test_execute_returns_only_midi_when_write_musicxml_is_false() -> None:
    midi = MidiArtifact(Path("out/song.mid"))
    use_case = TranscribeAudioToScore(FakeTranscriber([midi]), FakeExporter())

    result = use_case.execute(_job(write_musicxml=False))

    assert result.midi == (midi,)
    assert result.musicxml == ()
    assert result.pdf == ()


def test_execute_returns_midi_and_musicxml_when_write_musicxml_is_true() -> None:
    midi = MidiArtifact(Path("out/song.mid"))
    use_case = TranscribeAudioToScore(FakeTranscriber([midi]), FakeExporter())

    result = use_case.execute(_job(write_musicxml=True))

    assert result.midi == (midi,)
    assert result.musicxml == (MusicXmlArtifact(Path("out/song.musicxml")),)
    assert result.pdf == ()


def test_execute_returns_pdf_when_write_pdf_is_true() -> None:
    midi = MidiArtifact(Path("out/song.mid"))
    use_case = TranscribeAudioToScore(
        FakeTranscriber([midi]),
        FakeExporter(),
        FakePdfRenderer(),
    )

    result = use_case.execute(_job(write_pdf=True))

    xml = MusicXmlArtifact(Path("out/song.musicxml"))
    assert result.musicxml == (xml,)
    assert result.pdf == (PdfArtifact(Path("out/song.pdf")),)


def test_execute_raises_when_transcriber_returns_no_midi() -> None:
    use_case = TranscribeAudioToScore(FakeTranscriber([]), FakeExporter())

    with pytest.raises(TranscriptionError, match="No MIDI"):
        use_case.execute(_job(write_musicxml=False))


def test_execute_raises_when_write_pdf_without_renderer() -> None:
    midi = MidiArtifact(Path("out/song.mid"))
    use_case = TranscribeAudioToScore(FakeTranscriber([midi]), FakeExporter())

    with pytest.raises(TranscriptionError, match="PDF renderer"):
        use_case.execute(_job(write_pdf=True))
