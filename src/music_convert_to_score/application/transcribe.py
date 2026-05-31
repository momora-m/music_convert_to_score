from __future__ import annotations

from music_convert_to_score.domain.exceptions import TranscriptionError
from music_convert_to_score.domain.models import TranscriptionJob, TranscriptionResult
from music_convert_to_score.domain.ports import AudioTranscriber, ScoreExporter


class TranscribeAudioToScore:
    def __init__(
        self,
        transcriber: AudioTranscriber,
        exporter: ScoreExporter,
    ) -> None:
        self._transcriber = transcriber
        self._exporter = exporter

    def execute(self, job: TranscriptionJob) -> TranscriptionResult:
        midi_list = self._transcriber.transcribe(job)
        if not midi_list:
            raise TranscriptionError("No MIDI artifacts produced")

        musicxml_list = []
        if job.write_musicxml:
            for midi in midi_list:
                musicxml_list.append(self._exporter.export(midi))

        return TranscriptionResult(
            midi=tuple(midi_list),
            musicxml=tuple(musicxml_list),
        )
