# ai-sdd-workflow

[![License: MIT](https://img.shields.io/badge/license-MIT-green)](./LICENSE)
[![Platform](https://img.shields.io/badge/platform-macOS%20%7C%20Linux-lightgrey)]()

AI駆動仕様駆動開発（AI-SDD）ワークフローを支援する Claude Code プラグインのマーケットプレイスリポジトリです。

A marketplace repository for Claude Code plugins supporting
AI-driven Specification-Driven Development (AI-SDD) workflow.

## 概要 / Overview

このリポジトリはプラグインの**カタログ（`.claude-plugin/marketplace.json`）**、配布用 zip を添付した
[GitHub Release](https://github.com/comcreate/ai-sdd-workflow/releases)、利用者向け文書（[`docs/`](docs/)）を持ちます。
プラグインの開発は非公開の本体リポジトリで行っています。
カタログの各エントリは `archive` ソースで、このリポジトリの GitHub Release に添付された配布用 zip を参照し、
`sha256` で内容を固定します。インストール時は zip をダウンロードして展開するだけなので、利用者の環境に git は不要です（Claude Code v2.1.224 以降が必要）。

This repository holds the **plugin catalog (`.claude-plugin/marketplace.json`)**, the
[GitHub Releases](https://github.com/comcreate/ai-sdd-workflow/releases) that carry the distribution zips, and the
user-facing documentation ([`docs/`](docs/)). The plugin is developed in a private main repository. Each catalog entry
uses an `archive` source that points to the distribution zip attached to a GitHub Release of this repository,
pinned by its `sha256`. Installation only downloads and extracts the zip, so git is not required on the user's machine (requires Claude Code v2.1.224 or later).

プラグインは、Vibe Coding問題を防ぎ、仕様書を真実の源として高品質な実装を実現します。

The plugin prevents Vibe Coding problems and achieves high-quality implementations using specifications as the
source of truth.

## 利用可能なプラグイン / Available Plugins

| プラグイン / Plugin | 言語 / Language      | 説明 / Description                                                                       | ドキュメント / Docs                                                                                      |
|:---------------|:-------------------|:---------------------------------------------------------------------------------------|:-------------------------------------------------------------------------------------------------------|
| `sdd-workflow` | 多言語 / Multilingual | AI-SDD ワークフローを支援する統合プラグイン（`SDD_LANG` で言語切替）/ Unified plugin supporting AI-SDD workflow | [docs/sdd-workflow](docs/sdd-workflow/README.md) |

## インストール / Installation

### マーケットプレイスを追加 / Add Marketplace

Claude Code で以下を実行 / Run the following in Claude Code:

```
/plugin marketplace add comcreate/ai-sdd-workflow
```

このリポジトリは `ToshikiImagawa` アカウントから `comcreate` 組織へ移りました。旧名 `ToshikiImagawa/ai-sdd-workflow` も GitHub のリダイレクトで引き続き使えますが、新しく導入する場合は上の名前を使ってください。

This repository moved from the `ToshikiImagawa` account to the `comcreate` organization. The old name `ToshikiImagawa/ai-sdd-workflow` keeps working through GitHub's redirect, but use the name above for new installs.

### プラグインをインストール / Install Plugin

```
/plugin install sdd-workflow@ai-sdd-workflow
```

言語は `.sdd-config.json` の `lang` フィールド（`en` / `ja`）で設定できます。
The language can be configured via the `lang` field (`en` / `ja`) in `.sdd-config.json`.

### インストール済みプラグインの更新 / Updating an Installed Plugin

すでに `sdd-workflow` をインストールしている場合は、キャッシュを更新してから Claude Code を再起動します。

If `sdd-workflow` is already installed, refresh the cache and then restart Claude Code.

```bash
claude plugin update sdd-workflow
```

再起動後、`session-start` フックが `.sdd/AI-SDD-PRINCIPLES.md` と `.claude/rules/ai-sdd-instructions.md` を
新しいバージョンに同期します。`CLAUDE.md` の AI-SDD セクションが古い場合は `.sdd/UPDATE_REQUIRED.md` が
書き出されるので、`/sdd-init` を実行してください。

After the restart, the `session-start` hook syncs `.sdd/AI-SDD-PRINCIPLES.md` and
`.claude/rules/ai-sdd-instructions.md` to the new version. If your `CLAUDE.md` AI-SDD section is outdated,
`.sdd/UPDATE_REQUIRED.md` is written — run `/sdd-init` to bring it up to date.

## v5.0.0 の破壊的変更 / Breaking Changes in v5.0.0

**v4.x からの更新には移行作業が必要です。** 主な変更は次の2点です。

**Updating from v4.x requires migration.** The two headline changes are:

- `specification/{feature-name}_design.md` は永続ドキュメントではなくなりました。技術設計書は
  `task/{ticket-number}/design-draft.md` の一時ドラフトになり、実装完了後に削除されます /
  `specification/{feature-name}_design.md` is no longer a persistent document. A technical design is now a
  temporary draft at `task/{ticket-number}/design-draft.md`, deleted after implementation
- 新しい `adr/` ディレクトリに、決定・理由・却下した代替案のみが `adr/{feature-name}.md`（追記専用）として
  永続化されます / A new `adr/` directory persists only the decisions, their rationale, and rejected
  alternatives in `adr/{feature-name}.md` (append-only)

既存の `specification/*_design.md` は**引き続き有効**で、削除を求められることはありません。移行は急ぐ必要が
なく、機能単位で進められます。破壊的変更の全一覧・移行手順・既知の制約はプラグイン README を参照してください。

Existing `specification/*_design.md` files **remain valid** and you are never asked to delete them. The
migration is not urgent and can be done feature by feature. For the full list of breaking changes, the
migration steps, and the known limitations, see the plugin README:

- [Migration from v4.x (English)](docs/sdd-workflow/README.md#migration-from-v4x)
- [v4.x からの移行（日本語）](docs/sdd-workflow/README.ja.md#v4x-からの移行)

## プラグイン詳細 / Plugin Details

プラグインの詳細・CHANGELOG・リリースは以下を参照してください。

For plugin details, the CHANGELOG, and releases, see:

- [sdd-workflow README](docs/sdd-workflow/README.md)
- [sdd-workflow README（日本語）](docs/sdd-workflow/README.ja.md)
- [CHANGELOG](docs/sdd-workflow/CHANGELOG.md)
- [CHANGELOG（日本語）](docs/sdd-workflow/CHANGELOG.ja.md)
- [Releases](https://github.com/comcreate/ai-sdd-workflow/releases)

## カタログの更新 / Updating the Catalog

本体リポジトリでリリースタグ `vX.Y.Z` が打たれると、本体リポジトリの release workflow が次のことを行います。

- このリポジトリに GitHub Release を作り、配布用 zip とその SHA-256 を添付する
- このリポジトリの `main` 向けに PR を作る。PR では次の 3 つを行う:
  - 検証済みの zip を展開して `plugins/<plugin-name>/` に置き直す
  - `marketplace.json` の `version` を上げ、`source` を相対パス `./plugins/<plugin-name>` にする
  - `docs/` 配下の文書を更新する

PR をマージすると、利用者に新しいバージョンが配布されます。

When a release tag `vX.Y.Z` is pushed in the main repository, its release workflow does the following:

- Creates a GitHub Release in this repository and attaches the distribution zip and its SHA-256.
- Opens a PR against `main` of this repository. The PR does three things:
  - Extracts the verified zip into `plugins/<plugin-name>/`.
  - Bumps `version` in `marketplace.json` and sets `source` to the relative path `./plugins/<plugin-name>`.
  - Updates the documents under `docs/`.

Merging that PR delivers the new version to users.

### プラグインを追加するとき / Adding a Plugin

1. プラグイン本体（`.claude-plugin/plugin.json` を含むディレクトリ）を `plugins/<plugin-name>/` に置きます。
2. `.claude-plugin/marketplace.json` の `plugins` 配列に、相対パスの `source` でエントリを追加します。
   `version` は `plugins/<plugin-name>/.claude-plugin/plugin.json` の `version` とそろえます。

`archive`（zip の URL）などの `source` は使えません。claude.ai の同期が受け付けないためです。CI でも、相対パスでない `source` はエラーになります。

1. Place the plugin itself (the directory containing `.claude-plugin/plugin.json`) at `plugins/<plugin-name>/`.
2. Add an entry with a relative-path `source` to the `plugins` array in `.claude-plugin/marketplace.json`.
   Keep `version` in line with `version` in `plugins/<plugin-name>/.claude-plugin/plugin.json`.

Do not use an `archive` (zip URL) or any other `source` type, because the claude.ai sync does not accept them. CI also rejects any `source` that is not a relative path.

```json
{
  "name": "<plugin-name>",
  "source": "./plugins/<plugin-name>",
  "description": "...",
  "version": "X.Y.Z"
}
```

追加後、ローカルで検証してから PR を作成します。CI でも同じ検証が実行されます。

After adding it, validate locally before opening a PR. CI runs the same checks.

```bash
claude plugin validate .
claude plugin validate plugins/<plugin-name>
```

## リポジトリ構成 / Repository Structure

```
ai-sdd-workflow/
├── .claude-plugin/
│   └── marketplace.json           # プラグインカタログ / Plugin catalog
├── .github/
│   └── workflows/
│       └── ci.yml                 # カタログとプラグインの検証 / Catalog and plugin validation
├── plugins/
│   └── sdd-workflow/              # 配布するプラグイン本体（リリースの zip を展開したもの） / Distributed plugin (extracted release zip)
├── docs/
│   └── sdd-workflow/              # プラグインの README・CHANGELOG（本体リポジトリから写したもの） / Plugin README and CHANGELOG (copied from the main repository)
├── LICENSE
└── README.md
```

## ライセンス / License

MIT License
