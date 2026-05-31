from pathlib import Path
from unittest.mock import MagicMock, patch

from music_convert_to_score.domain.models import MidiArtifact, MusicXmlArtifact, TranscriptionResult
from music_convert_to_score.interfaces import cli


@patch.object(cli, "TranscribeAudioToScore")
def test_main_prints_artifacts_and_returns_zero(mock_use_case_cls: MagicMock, tmp_path: Path) -> None:
    midi = tmp_path / "out" / "song.mid"
    xml = tmp_path / "out" / "song.musicxml"
    mock_use_case_cls.return_value.execute.return_value = TranscriptionResult(
        midi=(MidiArtifact(midi),),
        musicxml=(MusicXmlArtifact(xml),),
    )

    audio = tmp_path / "in.mp3"
    audio.write_bytes(b"x")
    out = tmp_path / "out"

    code = cli.main([str(audio), "-o", str(out)])

    assert code == 0
    mock_use_case_cls.return_value.execute.assert_called_once()
