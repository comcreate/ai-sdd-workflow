### Plugin Update Check

Codex では `AGENTS.md` の AI-SDD セクションを確認し、未設定または古い場合は `sdd-init` スキルを実行してください。以下の `UPDATE_REQUIRED.md` は Claude Code が使う `CLAUDE.md` の更新通知です。

**Before execution, check if `${SDD_ROOT}/UPDATE_REQUIRED.md` exists.**

If this file exists, the AI-SDD plugin needs to be updated. Display a warning to the user and prompt them to run the following command:

```
/sdd-init
```
