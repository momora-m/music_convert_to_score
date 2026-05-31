from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from music_convert_to_score.domain.exceptions import TranscriptionError
from music_convert_to_score.domain.models import MusicXmlArtifact
from music_convert_to_score.infrastructure.musescore_pdf import MuseScorePdfRenderer


def test_render_raises_when_musescore_missing(tmp_path: Path) -> None:
    xml = tmp_path / "a.musicxml"
    xml.write_text("<score-partwise/>", encoding="utf-8")

    with patch(
        "music_convert_to_score.infrastructure.musescore_pdf.find_musescore_cli",
        return_value=None,
    ):
        with pytest.raises(TranscriptionError, match="MuseScore CLI not found"):
            MuseScorePdfRenderer().render(MusicXmlArtifact(xml))


@patch("music_convert_to_score.infrastructure.musescore_pdf.subprocess.run")
@patch("music_convert_to_score.infrastructure.musescore_pdf.find_musescore_cli")
def test_render_invokes_musescore_cli(
    mock_find: MagicMock,
    mock_run: MagicMock,
    tmp_path: Path,
) -> None:
    mscore = tmp_path / "mscore"
    mscore.write_text("", encoding="utf-8")
    mock_find.return_value = mscore

    xml = tmp_path / "a.musicxml"
    xml.write_text("<score-partwise/>", encoding="utf-8")
    pdf = tmp_path / "a.pdf"

    def create_pdf(*_args, **_kwargs):
        pdf.write_bytes(b"%PDF-1.4")
        return MagicMock(returncode=0, stderr="")

    mock_run.side_effect = create_pdf

    artifact = MuseScorePdfRenderer().render(MusicXmlArtifact(xml))

    assert artifact.path == pdf
    mock_run.assert_called_once()
    args = mock_run.call_args[0][0]
    assert args[0] == str(mscore)
    assert args[1] == "-o"
    assert args[2] == str(pdf.resolve())
    assert args[3] == str(xml.resolve())
