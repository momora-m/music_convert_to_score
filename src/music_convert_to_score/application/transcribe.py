from __future__ import annotations

from music_convert_to_score.domain.exceptions import TranscriptionError
from music_convert_to_score.domain.models import TranscriptionJob, TranscriptionResult
from music_convert_to_score.domain.ports import AudioTranscriber, ScoreExporter, ScorePdfRenderer


class TranscribeAudioToScore:
    def __init__(
        self,
        transcriber: AudioTranscriber,
        exporter: ScoreExporter,
        pdf_renderer: ScorePdfRenderer | None = None,
    ) -> None:
        self._transcriber = transcriber
        self._exporter = exporter
        self._pdf_renderer = pdf_renderer

    def execute(self, job: TranscriptionJob) -> TranscriptionResult:
        midi_list = self._transcriber.transcribe(job)
        if not midi_list:
            raise TranscriptionError("No MIDI artifacts produced")

        if job.write_pdf and self._pdf_renderer is None:
            raise TranscriptionError(
                "PDF renderer is not configured. Install MuseScore or omit --pdf."
            )

        need_musicxml = job.write_musicxml or job.write_pdf
        musicxml_list = []
        pdf_list = []

        if need_musicxml:
            for midi in midi_list:
                musicxml = self._exporter.export(midi)
                if job.write_musicxml:
                    musicxml_list.append(musicxml)
                if job.write_pdf:
                    pdf_list.append(self._pdf_renderer.render(musicxml))

        return TranscriptionResult(
            midi=tuple(midi_list),
            musicxml=tuple(musicxml_list),
            pdf=tuple(pdf_list),
        )
