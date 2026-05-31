# music_convert_to_score

MP3などの音声を、ピアノ向けの譜面として、編集しやすい **MIDI / MusicXML** に変換する CLI です。

[Spotify Basic Pitch](https://github.com/spotify/basic-pitch) で転写し、[music21](https://web.mit.edu/music21/) で MusicXML を出力します。出力の品質調整や限界については [docs/EVAL_NOTES.md](docs/EVAL_NOTES.md) を参照してください。

## ライセンス

| 対象 | ライセンス |
|------|------------|
| 本リポジトリのコード | MIT（[pyproject.toml](pyproject.toml)） |
| Basic Pitch（モデル・ライブラリ） | [Apache-2.0](https://github.com/spotify/basic-pitch/blob/main/LICENSE) |

初回の転写実行時に Basic Pitch のモデルウェイトがダウンロードされます。

## 開発環境

システムの Python やグローバル `pip` は使わず、**mise** でツールを入れ、**uv** でプロジェクト直下の `.venv` だけを使います。

| 役割 | ツール |
|------|--------|
| Python 3.11 / uv / ffmpeg | [mise](https://mise.jdx.dev/)（[`.mise.toml`](.mise.toml)） |
| 依存のインストール | [uv](https://docs.astral.sh/uv/) + `uv.lock` |

**前提**

- [mise](https://mise.jdx.dev/getting-started.html) が入っていること
- シェルで `mise activate` が有効であること

**初回セットアップ**

```bash
cd /path/to/music_convert_to_score
mise trust    # 初回のみ
chmod +x scripts/setup.sh scripts/run.sh
./scripts/setup.sh
```

Python は **3.11 固定**です（Basic Pitch / TensorFlow の制約。3.12 は非対応）。

依存の lock 更新・脆弱性監査の詳細は [docs/SUPPLY_CHAIN.md](docs/SUPPLY_CHAIN.md)。実装方針・TDD は [AGENTS.md](AGENTS.md)。

## 使い方

プロジェクトディレクトリで mise が有効な状態で実行します。

```bash
cd /path/to/music_convert_to_score

# MP3 など → output/*.mid と output/*.musicxml
./scripts/run.sh path/to/song.mp3 -o output

# MusicXML を出さず MIDI のみ
./scripts/run.sh path/to/song.mp3 -o output --midi-only

# PDF も出力（要 MuseScore CLI）
./scripts/run.sh path/to/song.mp3 -o output --pdf

# 誤検出が多いとき（閾値を上げる例）
./scripts/run.sh path/to/song.mp3 -o output --onset-threshold 0.6 --frame-threshold 0.4
```

`uv` から直接呼ぶ場合:

```bash
mise exec -- uv run music-convert-to-score path/to/song.mp3 -o output
```

### 対応する拡張子

**入力（音声）** — [Basic Pitch](https://github.com/spotify/basic-pitch) がサポートする形式。拡張子は**小文字・大文字どちらでも可**（例: `.MP3`）。

| 拡張子 |
|--------|
| `.mp3` |
| `.wav` |
| `.flac` |
| `.ogg` |
| `.m4a` |

上記以外（例: `.aac`, `.wma`）は CLI がエラーで止めます。別形式は事前に変換してください。

**出力**（`-o` で指定したディレクトリ）

| 種類 | 拡張子 | 備考 |
|------|--------|------|
| MIDI | `.mid` | 常に生成 |
| MusicXML | `.musicxml` | 既定で生成（`--midi-only` で省略） |
| PDF | `.pdf` | `--pdf` 指定時（MuseScore CLI が必要） |

**PDF 出力の前提**

- [MuseScore](https://musescore.org/) 4 などをインストールし、`mscore` / `mscore4` が PATH にあること  
  （macOS では `/Applications/MuseScore 4.app/.../mscore` も自動検出します）
- 別の場所にある場合: `MUSESCORE_CLI=/path/to/mscore ./scripts/run.sh ... --pdf`

MusicXML は [MuseScore](https://musescore.org/) で開いて編集することもできます。
