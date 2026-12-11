# Codex での AI-SDD スキル実行

- プラグインルートは、読み込んだ `skills/<name>/SKILL.md` の3階層上です。手順中の `${CLAUDE_PLUGIN_ROOT}` は、このディレクトリの絶対パスに置き換えてください。
- `${CLAUDE_PROJECT_DIR}` はプロジェクトルートです。`SDD_*` はプロジェクトの `.sdd-config.json` から解決します。`root` の既定値は `.sdd`、`lang` は `en`、`directories` の既定値は `requirement`、`specification`、`adr`、`task`、`laws` です。`SDD_*_PATH` は `root` と各ディレクトリ名を結合したパスです。ユーザーが設定を変更したら読み直してください。シェルコマンドでは必要なパスを引用符で囲んで渡してください。
- コンテキストの受け渡しにはヘルパーの出力と、各スキルが示す `<root>/.cache/` 配下の生成ファイルを使ってください。Codex のシェル呼び出しをまたぐ値は、後続コマンドで明示的に渡します。`index` が有効で `<root>/.cache/index.md` が存在する場合は、スキルのインデックス参照手順を使ってください。
- スキルの呼び出しでは、対象の `SKILL.md` を読み、ユーザーの入力を `$ARGUMENTS` として扱います。名前付き引数と動的コンテキスト展開 `!` は、ユーザーの入力と上記の設定から解決してください。`disable-model-invocation: true` のスキルは、ユーザーの明示的な指定か、ユーザーが指定したスキルからの呼び出しに従って実行してください。
- `Read`、`Glob`、`Grep`、`Bash`、`Write`、`Edit` には Codex の読み取り、検索、シェル、編集ツールを使います。スキルの作業範囲と事前確認の指示に従い、Codex の権限設定に沿って実行してください。
- `AskUserQuestion` には Codex の質問機能か会話を使います。タスク管理と Plan モードには、セッションで使える Codex の機能を使ってください。対応する機能が使えない場合は、作業項目を会話で管理し、承認が必要な編集はユーザーの返答を待ってください。
- エージェントへの委任を指示されたら、プラグインの `agents/<name>.md` にある役割、手順、出力形式を引き継いでください。Codex で委任を使える場合は許可範囲内で委任し、使えない場合は、次の「分離が必須の工程」を除いて、現在のセッションで同じ観点を適用してください。
  - 分離が必須の工程: 既存のレビュー 6 エージェント（`spec-reviewer`・`prd-reviewer`・`cross-prd-reviewer`・`front-matter-reviewer`・`requirement-analyzer`・`clarification-assistant`）、`readiness-reviewer`、`impl-reviewer`、`implementer`（実装）、`context: fork` で動かす 3 件の検査（`doc-consistency-checker`・`run-checklist`・`constitution-validate`）。
  - これらは、新しい文脈（サブエージェントまたは fork）を作れないとき、現在のセッションで代行しません。止まって、実行しなかったと報告し、ユーザーに実行方法（サブエージェントを起動できる環境で実行する）を確認してください。`--ci` ではエラー終了します。詳しくは `${CLAUDE_PLUGIN_ROOT}/shared/references/fresh_context_principle.md` を参照してください。
- `CLAUDE.md` の AI-SDD セクション設定は、Codex の初期化手順で `AGENTS.md` に適用します。`.sdd-config.json` がない場合は `sdd-init` から始めてください。
