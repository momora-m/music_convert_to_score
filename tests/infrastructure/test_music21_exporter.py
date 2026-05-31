from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from music_convert_to_score.domain.exceptions import TranscriptionError
from music_convert_to_score.domain.models import MidiArtifact, MusicXmlArtifact
from music_convert_to_score.infrastructure.music21_exporter import Music21ScoreExporter


def test_export_raises_when_midi_missing(tmp_path: Path) -> None:
    with pytest.raises(TranscriptionError, match="not found"):
        Music21ScoreExporter().export(MidiArtifact(tmp_path / "a.mid"))


@patch("music_convert_to_score.infrastructure.music21_exporter.converter.parse")
def test_export_writes_musicxml(mock_parse: MagicMock, tmp_path: Path) -> None:
    midi = tmp_path / "a.mid"
    midi.write_bytes(b"MThd")
    score = MagicMock()
    mock_parse.return_value = score

    artifact = Music21ScoreExporter().export(MidiArtifact(midi))

    assert artifact == MusicXmlArtifact(tmp_path / "a.musicxml")
    score.write.assert_called_once_with("musicxml", fp=str(tmp_path / "a.musicxml"))
