# 依存関係・供給チェーン

開発者向け。README の開発環境節から参照。

## コマンド一覧

| 目的 | コマンド |
|------|----------|
| 初回セットアップ・日常インストール | `./scripts/setup.sh` |
| `pyproject.toml` を変えて lock を更新 | `./scripts/lock-deps.sh` |
| 監査のみ | `./scripts/audit-deps.sh` |

## setup.sh

1. `mise install` … Python 3.11 / uv / ffmpeg
2. `./scripts/audit-deps.sh` … OSV 監査（既定: **CRITICAL のみ**で中断、`AUDIT_FAIL_SEVERITY`）
3. `uv sync --frozen` … `uv.lock` をそのまま `.venv` に反映

## lock-deps.sh

1. `uv lock --exclude-newer` … PyPI 公開から **7 日未満**（`STABILITY_DAYS`、既定 7）の版は候補外
2. `./scripts/audit-deps.sh`

7 日ルールは **lock 更新時のみ**有効。`setup.sh` は既存 `uv.lock` を frozen で入れるだけ。

## 監査

- ラッパー: `scripts/lib/audit_policy.py`（OSV API + CVSS / GitHub severity）
- HIGH/MEDIUM は `[warn]` のみ。既定は CRITICAL 以上で exit 1
- 閾値変更: `AUDIT_FAIL_SEVERITY=HIGH ./scripts/setup.sh`
- 生ログ: `mise exec -- uv audit --locked`

`uv.lock` をコミットすると他環境でも同じ依存バージョンで再現できる。
