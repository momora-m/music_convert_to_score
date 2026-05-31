from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

from music_convert_to_score.domain.exceptions import TranscriptionError
from music_convert_to_score.domain.models import MusicXmlArtifact, PdfArtifact

MUSESCORE_CLI_ENV = "MUSESCORE_CLI"


def find_musescore_cli() -> Path | None:
    override = os.environ.get(MUSESCORE_CLI_ENV)
    if override:
        path = Path(override)
        return path if path.is_file() else None

    for name in ("mscore4", "mscore"):
        found = shutil.which(name)
        if found:
            return Path(found)

    applications = Path("/Applications")
    if applications.is_dir():
        for app_mscore in sorted(applications.glob("MuseScore*.app/Contents/MacOS/mscore")):
            if app_mscore.is_file():
                return app_mscore

    return None


class MuseScorePdfRenderer:
    def render(self, musicxml: MusicXmlArtifact) -> PdfArtifact:
        if not musicxml.path.is_file():
            raise TranscriptionError(f"MusicXML file not found: {musicxml.path}")

        mscore = find_musescore_cli()
        if mscore is None:
            raise TranscriptionError(
                "MuseScore CLI not found. Install MuseScore 4, or set "
                f"{MUSESCORE_CLI_ENV} to the mscore executable path."
            )

        pdf_path = musicxml.path.with_suffix(".pdf")
        pdf_path.parent.mkdir(parents=True, exist_ok=True)

        completed = subprocess.run(
            [str(mscore), "-o", str(pdf_path.resolve()), str(musicxml.path.resolve())],
            check=False,
            capture_output=True,
            text=True,
        )
        if completed.returncode != 0:
            stderr = (completed.stderr or "").strip()
            raise TranscriptionError(
                f"MuseScore failed to export PDF (exit {completed.returncode}). {stderr}"
            )

        if not pdf_path.is_file():
            raise TranscriptionError(f"PDF was not created: {pdf_path}")

        return PdfArtifact(pdf_path)
