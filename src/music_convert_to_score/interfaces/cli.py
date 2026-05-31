"""CLI: argparse → TranscriptionJob → TranscribeAudioToScore."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from music_convert_to_score import __version__
from music_convert_to_score.application.transcribe import TranscribeAudioToScore
from music_convert_to_score.domain.exceptions import TranscriptionError
from music_convert_to_score.domain.models import (
    AudioSource,
    OutputDirectory,
    TranscriptionJob,
    TranscriptionParams,
)
from music_convert_to_score.infrastructure.audio_formats import supported_audio_suffixes_display
from music_convert_to_score.infrastructure.basic_pitch import BasicPitchTranscriber
from music_convert_to_score.infrastructure.music21_exporter import Music21ScoreExporter
from music_convert_to_score.infrastructure.musescore_pdf import MuseScorePdfRenderer


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="music-convert-to-score",
        description=(
            "Transcribe MP3/audio to MIDI (Basic Pitch) and optionally MusicXML "
            "for piano-oriented sheet music workflows."
        ),
    )
    parser.add_argument(
        "input",
        type=Path,
        help=f"Input audio file ({supported_audio_suffixes_display()})",
    )
    parser.add_argument(
        "-o",
        "--output-dir",
        type=Path,
        default=Path("output"),
        help="Directory for MIDI and MusicXML outputs (default: output)",
    )
    parser.add_argument(
        "--midi-only",
        action="store_true",
        help="Skip MusicXML and PDF export",
    )
    parser.add_argument(
        "--pdf",
        action="store_true",
        help="Export PDF sheet music via MuseScore CLI (requires MusicXML step)",
    )
    parser.add_argument(
        "--onset-threshold",
        type=float,
        default=None,
        help="Basic Pitch onset threshold (higher = fewer notes)",
    )
    parser.add_argument(
        "--frame-threshold",
        type=float,
        default=None,
        help="Basic Pitch frame threshold (higher = fewer notes)",
    )
    parser.add_argument(
        "--minimum-note-length-ms",
        type=float,
        default=None,
        help="Drop notes shorter than this length in milliseconds",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    return parser


def job_from_namespace(args: argparse.Namespace) -> TranscriptionJob:
    return TranscriptionJob(
        audio=AudioSource(args.input),
        output=OutputDirectory(args.output_dir),
        params=TranscriptionParams(
            onset_threshold=args.onset_threshold,
            frame_threshold=args.frame_threshold,
            minimum_note_length_ms=args.minimum_note_length_ms,
        ),
        write_musicxml=not args.midi_only,
        write_pdf=args.pdf,
    )


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.midi_only and args.pdf:
        print("Error: --pdf cannot be used with --midi-only", file=sys.stderr)
        return 1

    job = job_from_namespace(args)
    pdf_renderer = MuseScorePdfRenderer() if job.write_pdf else None
    use_case = TranscribeAudioToScore(
        BasicPitchTranscriber(),
        Music21ScoreExporter(),
        pdf_renderer,
    )

    try:
        result = use_case.execute(job)
    except TranscriptionError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print(f"Output directory: {job.output.path.resolve()}")
    for midi in result.midi:
        print(f"  MIDI:      {midi.path.resolve()}")
    for xml in result.musicxml:
        print(f"  MusicXML:  {xml.path.resolve()}")
    for pdf in result.pdf:
        print(f"  PDF:       {pdf.path.resolve()}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
