from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from music_convert_to_score.domain.exceptions import TranscriptionError
from music_convert_to_score.domain.models import (
    AudioSource,
    MidiArtifact,
    OutputDirectory,
    TranscriptionJob,
)
from music_convert_to_score.infrastructure.basic_pitch import BasicPitchTranscriber


def _job(audio: Path, output: Path) -> TranscriptionJob:
    return TranscriptionJob(
        audio=AudioSource(audio),
        output=OutputDirectory(output),
    )


def test_transcribe_raises_when_extension_unsupported(tmp_path: Path) -> None:
    audio = tmp_path / "song.aac"
    audio.write_bytes(b"fake")
    with pytest.raises(TranscriptionError, match="Unsupported audio extension"):
        BasicPitchTranscriber().transcribe(_job(audio, tmp_path / "out"))


def test_transcribe_raises_when_input_missing(tmp_path: Path) -> None:
    with pytest.raises(TranscriptionError, match="not found"):
        BasicPitchTranscriber().transcribe(
            _job(tmp_path / "missing.mp3", tmp_path / "out"),
        )


@patch("music_convert_to_score.infrastructure.basic_pitch.predict_and_save")
def test_transcribe_returns_midi_artifacts(mock_predict: MagicMock, tmp_path: Path) -> None:
    audio = tmp_path / "song.mp3"
    audio.write_bytes(b"fake")
    out = tmp_path / "out"
    out.mkdir()
    (out / "song.mid").write_bytes(b"MThd")

    artifacts = BasicPitchTranscriber().transcribe(_job(audio, out))

    assert artifacts == [MidiArtifact(out / "song.mid")]
    mock_predict.assert_called_once()
