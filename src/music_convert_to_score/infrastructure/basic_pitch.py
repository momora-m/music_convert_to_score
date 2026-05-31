from __future__ import annotations

from pathlib import Path

from basic_pitch import ICASSP_2022_MODEL_PATH
from basic_pitch.inference import predict_and_save

from music_convert_to_score.domain.exceptions import TranscriptionError
from music_convert_to_score.domain.models import MidiArtifact, TranscriptionJob
from music_convert_to_score.infrastructure.audio_formats import (
    OUTPUT_MIDI_SUFFIXES,
    validate_audio_suffix,
)


def _find_midi_files(directory: Path) -> list[Path]:
    return sorted(
        p
        for p in directory.iterdir()
        if p.is_file() and p.suffix.lower() in OUTPUT_MIDI_SUFFIXES
    )


class BasicPitchTranscriber:
    def transcribe(self, job: TranscriptionJob) -> list[MidiArtifact]:
        input_path = job.audio.path
        output_dir = job.output.path

        if not input_path.is_file():
            raise TranscriptionError(f"Input file not found: {input_path}")

        try:
            validate_audio_suffix(input_path)
        except ValueError as exc:
            raise TranscriptionError(str(exc)) from exc

        output_dir.mkdir(parents=True, exist_ok=True)

        kwargs: dict = {
            "audio_path_list": [str(input_path.resolve())],
            "output_directory": str(output_dir.resolve()),
            "save_midi": True,
            "sonify_midi": False,
            "save_model_outputs": False,
            "save_notes": False,
            "model_or_model_path": ICASSP_2022_MODEL_PATH,
        }
        params = job.params
        if params.onset_threshold is not None:
            kwargs["onset_threshold"] = params.onset_threshold
        if params.frame_threshold is not None:
            kwargs["frame_threshold"] = params.frame_threshold
        if params.minimum_note_length_ms is not None:
            kwargs["minimum_note_length"] = params.minimum_note_length_ms

        predict_and_save(**kwargs)

        midi_files = _find_midi_files(output_dir)
        if not midi_files:
            raise TranscriptionError(
                f"No MIDI files produced in {output_dir}. "
                "Check that ffmpeg is installed and the input is a supported audio format."
            )
        return [MidiArtifact(p) for p in midi_files]
