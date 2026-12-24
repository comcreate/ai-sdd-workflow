---
id: "prd-{feature-name}"
title: "{機能名}"
type: "prd"
status: "draft"
created: "YYYY-MM-DD"
updated: "YYYY-MM-DD"
depends-on: []
tags: []
category: ""
priority: "medium"
risk: "medium"
---

# Requirement（PRD・要件定義書）テンプレート

このドキュメントは `${SDD_REQUIREMENT_PATH}/` 配下の Requirement を作成する際のテンプレートです。
Requirement は **PRD（要求仕様書）と要件定義書を兼ねます**。ユーザー要求（UR）と、そこから導く要件
（機能要件・非機能要件・インターフェース要件・設計制約）をすべてこの 1 つの文書に集約します。
要件の定義を Specification に書き写しません（二重管理を避ける）。
ファイル名は `{機能名}.md` となります。

> **注意**: このテンプレートはプラグインのフォールバック用です。
> プロジェクトで使用する際は、プロジェクト構成に合わせてカスタマイズし、
> `${SDD_ROOT}/PRD_TEMPLATE.md` として保存してください。

## ID 体系

| 接頭辞 | 名前 | 段 | 内容 |
|-------|-----|---|-----|
| `UR_xxx` | ユーザー要求 | 要求 | ユーザーが達成したいこと（ユーザーの視点） |
| `FR_xxx` | 機能要件 | 要件 | システムが提供する機能 |
| `NFR_xxx` | 非機能要件 | 要件 | 品質（性能・セキュリティ・信頼性など）。測定できる目標値を持つ |
| `IR_xxx` | インターフェース要件 | 要件 | 他システム・利用者との接点に対する要件 |
| `DC_xxx` | 設計制約 | 要件 | 守らなければならない制約（技術選定の制約はここに置く） |

機能要件（FR）は要求（UR）から `derives` で派生させ、各 FR の「導出元」に UR を書きます。1 つの UR から複数の FR が出て構いません。
「導出元」を書くのは FR だけです。NFR / IR / DC には導出元を書きません（どの要求に効くかは要求図の `traces` で示します）。

```
UR_001 ──derives──> FR_001
       ──derives──> FR_002
NFR_001 ──traces──> FR_001
```

要件 ID は Specification（`SPEC_FR_001` など）と Design のトレーサビリティの起点になります。
ID は `FR_001` 形式（アンダースコア）に統一し、`FR-001` は使いません。

## 下流ドキュメントとの違い

| ドキュメント                                 | SDDフェーズ                 | 役割と焦点                                               | 抽象度      | 永続性                |
|----------------------------------------|-------------------------|-----------------------------------------------------|----------|--------------------|
| `requirement/*.md`（このファイル）              | **Specify（仕様化）**        | **「何を求めるか」「なぜ必要か」** - 要求（UR）と要件（FR / NFR / IR / DC）を定義。技術詳細は含めない| 最高（抽象的）  | **永続**             |
| `specification/{feature-name}_spec.md` | **Specify（仕様化）**        | **「どう動くか」「何を作るか」** - 要件 ID ごとに外から観測できる振る舞いを定義。「どうやって作るか」は含めない| 高（抽象的）   | **永続**             |
| `task/{ticket-number}/design-draft.md` | **Plan（計画/設計）**         | **「どのように実現するか」** - 1チケット分の具体的な技術設計                  | 中〜低（具体的） | **一時** - 実装完了後に削除  |
| `adr/{feature-name}.md`                | **Implement & Review**  | **「なぜそう決めたか」** - 決定・その理由・却下した代替案                    | 中        | **永続**（追記専用）       |

---

# {機能名} 要求仕様書 `<MUST>`

## 概要 `<MUST>`

このドキュメントの目的と対象範囲を簡潔に説明します。

## 背景・目的 `<MUST>`

この機能が必要な理由（誰のどの課題を解くか）と、達成したい成果を書きます。子 PRD でも省きません。
親 PRD と同じ背景のときは「親 PRD（`index.md`）の背景を引き継ぐ」と明記し、この機能に固有の目的を 1〜2 文で足します。

## 現状の課題 `<RECOMMENDED>`

今どうなっていて、何が困っているかを書きます。数値や観測した事実があれば添えます。

## 成功指標 `<RECOMMENDED>`

この機能が成功したと判断する指標を、測定できる形で書きます（例: 完了までの手順数が 5 から 2 になる）。
個々の要件の合否は各要件の「受け入れ条件」に書き、ここには機能全体の成果指標だけを書きます。

## ステークホルダー・ペルソナ `<OPTIONAL>`

| 区分 | 名前 | 関心・期待 |
|----|----|----|
| 利用者 | {ペルソナ} | {何を達成したいか} |
| 関係者 | {役割} | {関心} |

## リリース範囲 `<OPTIONAL>`

初回リリースに含めるものと後続に回すものを書きます。優先度の根拠は 4.6 に書きます。

---

# 1. 要求図の読み方 `<OPTIONAL>`

読み手が SysML の要求図に慣れているときは省いて構いません。

| 区分 | 値 | 意味 |
|----|----|----|
| 要求タイプ | `requirement` / `functionalRequirement` / `performanceRequirement` / `interfaceRequirement` / `designConstraint` | 一般 / 機能要件（`FR_xxx`）/ 非機能要件（`NFR_xxx`）/ インターフェース要件（`IR_xxx`）/ 設計制約（`DC_xxx`） |
| リスク | `high` / `medium` / `low` | 高（ビジネスクリティカル・実装困難）/ 中（重要だが代替可能）/ 低（Nice to have） |
| 検証方法 | `analysis` / `test` / `demonstration` / `inspection` | 分析 / テスト / デモンストレーション / インスペクション（レビュー） |
| 関係 | `contains` / `derives` / `satisfies` / `verifies` / `refines` / `traces` | 包含 / 派生（UR → FR）/ 満足 / 検証 / 詳細化 / トレース |

---

# 2. 要求一覧 `<MUST>`

## 2.1. ユースケース図（概要） `<RECOMMENDED>`

主要機能とアクターの関係を示す概要図です。

```mermaid
graph TB
    subgraph "システム名"
        Actor1((アクター1))
        Actor2((アクター2))
        Func1[機能1]
        Func2[機能2]
        Func3[機能3]
    end

    Actor1 --- Func1
    Actor1 --- Func2
    Actor2 --- Func3
    Func1 -.->|"&lt;&lt;包含&gt;&gt;"| Func3
```

## 2.2. ユースケース図（詳細） `<OPTIONAL>`

### {機能カテゴリ1}

```mermaid
graph TB
    subgraph "機能カテゴリ1"
        Actor((アクター))
        UseCase1[ユースケース1]
        UseCase2[ユースケース2]

        subgraph "詳細"
            Detail1[詳細1]
            Detail2[詳細2]
        end
    end

    Actor --- UseCase1
    Actor --- UseCase2
    Detail1 -.->|"&lt;&lt;拡張&gt;&gt;"| UseCase1
    Detail2 -.->|"&lt;&lt;拡張&gt;&gt;"| UseCase1
```

## 2.3. 機能一覧（テキスト形式） `<MUST>`

- 機能カテゴリ1
    - サブ機能1-1
        - 詳細1-1-1
        - 詳細1-1-2
    - サブ機能1-2
- 機能カテゴリ2
    - サブ機能2-1

---

# 3. 要求図（SysML Requirements Diagram） `<MUST>`

## 3.1. 全体要求図

```mermaid
requirementDiagram
    requirement SystemRequirement {
        id: REQ_001
        text: "システム全体の要求"
        risk: high
        verifymethod: demonstration
    }

    requirement CoreFunctionality {
        id: REQ_002
        text: "コア機能要件"
        risk: high
        verifymethod: demonstration
    }

    requirement Architecture {
        id: REQ_003
        text: "アーキテクチャ要求"
        risk: high
        verifymethod: inspection
    }

    requirement Quality {
        id: REQ_004
        text: "品質要求（非機能要件）"
        risk: high
        verifymethod: test
    }

    functionalRequirement Function1 {
        id: FR_001
        text: "機能要件1の説明"
        risk: high
        verifymethod: test
    }

    functionalRequirement Function2 {
        id: FR_002
        text: "機能要件2の説明"
        risk: medium
        verifymethod: test
    }

    performanceRequirement Performance1 {
        id: NFR_001
        text: "非機能要件1（例: 性能 — p95 応答時間 X ms 以内）"
        risk: high
        verifymethod: test
    }

    interfaceRequirement Interface1 {
        id: IR_001
        text: "インターフェース要件1"
        risk: high
        verifymethod: inspection
    }

    designConstraint Constraint1 {
        id: DC_001
        text: "設計制約1"
        risk: high
        verifymethod: inspection
    }

    SystemRequirement - contains -> CoreFunctionality
    SystemRequirement - contains -> Architecture
    SystemRequirement - contains -> Quality
    CoreFunctionality - contains -> Function1
    CoreFunctionality - contains -> Function2
    Quality - contains -> Performance1
    Architecture - contains -> Interface1
    Architecture - contains -> Constraint1
    Function1 - traces -> Interface1
    Performance1 - traces -> Function1
```

## 3.2. 主要サブシステム詳細図 `<OPTIONAL>`

### {サブシステム名}

```mermaid
requirementDiagram
    requirement Subsystem {
        id: REQ_002
        text: "サブシステムの要求"
        risk: high
        verifymethod: demonstration
    }

    functionalRequirement SubFunction1 {
        id: FR_001_01
        text: "サブ機能1"
        risk: high
        verifymethod: test
    }

    functionalRequirement SubFunction2 {
        id: FR_001_02
        text: "サブ機能2"
        risk: medium
        verifymethod: test
    }

    Subsystem - contains -> SubFunction1
    Subsystem - contains -> SubFunction2
```

---

# 4. 要求と要件の詳細説明 `<MUST>`

各要件（FR / NFR / IR / DC）は、**受け入れ条件**（その要件を満たしたと言える合否判定基準）を持ちます。
受け入れ条件は「要件を満たしたか」を判定する 1〜3 行の基準です。Specification の受け入れ基準
（Given / When / Then で書く、振る舞いの具体シナリオ）とは別物で、後者は要件 ID に対応する仕様の側に書きます。

## 4.1. ユーザー要求 `<MUST>`

ユーザーの視点で、何を達成したいかを書きます。機能要件（FR）はここから派生させます。
子 PRD で親 PRD の UR と同じものは、「親 PRD `index.md` の UR_00x を引き継ぐ」と明記します（節は省きません）。

### UR_001: {ユーザー要求名}

{ユーザーが達成したいこと}

## 4.2. 機能要件

### FR_001: {機能要件名}

**導出元:** UR_001

{機能の詳細な説明}

**含まれる機能:**

- FR_001_01: {サブ機能1}
- FR_001_02: {サブ機能2}

**受け入れ条件:** {合否を判定できる基準。例: 登録した内容が一覧に 1 秒以内に表示される}

**検証方法:** テストによる検証

### FR_002: {機能要件名}

**導出元:** UR_001

{機能の詳細な説明}

**受け入れ条件:** {合否を判定できる基準}

**検証方法:** テストによる検証

## 4.3. 非機能要件 `<MUST>`

該当する非機能要件がないときは「該当なし」と理由を書きます（節は省きません）。

<!--
カテゴリ: 性能(Performance) / セキュリティ(Security) / 信頼性(Reliability) / 拡張性(Scalability) / ユーザビリティ(Usability) / 保守性(Maintainability) / 互換性(Compatibility)
目標値は第三者が合否判定できる形で書く（単位付きの数値、または版・レベル付きの標準名）。
レベルと例は shared/references/nfr_checklist.md を参照。
-->

### NFR_001: {非機能要件名}（カテゴリ: {性能 など}）

{詳細な説明と目標値（負荷・環境条件と測定方法を含む）}

**受け入れ条件:** {目標値と測定条件で書いた合否基準}

**検証方法:** テストによる検証

## 4.4. インターフェース要件 `<OPTIONAL>`

### IR_001: {インターフェース要件名}

{インターフェース要件の詳細な説明}

**受け入れ条件:** {合否を判定できる基準}

**検証方法:** インスペクションによる検証

## 4.5. 設計制約 `<OPTIONAL>`

### DC_001: {設計制約名}

{設計制約の詳細な説明。技術選定の制約はここに置く（理由と代替案は ADR）}

**受け入れ条件:** {制約を守っていると判定できる基準}

**検証方法:** インスペクションによる検証

## 4.6. 優先度（MoSCoW） `<MUST>`

要件ごとに優先度と根拠を書きます（Specification には優先度・根拠を書きません）。Must / Should / Could / Won't のいずれかを付けます。front matter の `priority` は PRD 全体の優先度であり、この表の代わりにはなりません。

| 要件 ID | 優先度 | 理由 |
|-------|-------|------|
| FR_001 | Must | {理由} |

---

# 5. 制約事項 `<MUST>`

## 5.1. 技術的制約

- 技術的な制約

## 5.2. ビジネス的制約

- ビジネス的な制約（スケジュール、予算など）

---

# 6. 前提条件 `<OPTIONAL>`

- この機能が動作するための前提
- 依存する他システム・機能

---

# 7. スコープ外 `<OPTIONAL>`

以下は本PRDのスコープ外とします：

- この機能に含まれないこと
- 将来的に検討する可能性があるが、今回は対象外

---

# 8. 用語集 `<RECOMMENDED>`

> **注意**: 用語集が大きくなる場合は、別ファイル（`glossary.md`）として管理することを推奨します。

| 用語   | 定義   |
|------|------|
| [用語] | [定義] |

---

# 子 PRD の追加規則（親 PRD がある場合） `<OPTIONAL>`

> 生成側の作り方の規則で、PRD の中身ではありません。親 PRD を持つ子 PRD はこの規則に必ず従いますが、この節（規則・この引用）自体は PRD に出力しません。出力するのは結果（親由来の ID・外部参照ノード・親子対応表）だけです。

カテゴリの `index.md`（親 PRD）の下に置く子 PRD は、上の必須節（背景・目的 / ユーザー要求 / 機能要件 / 非機能要件 / 制約事項 / 優先度）を省きません。
親と同じ内容は「親 PRD の UR_00x を引き継ぐ」と 1 行で明記してよく、この場合も節は置きます。

1. **要求図に親とのつながりを引く**: 親の UR / NFR / DC を外部参照ノードとして要求図に載せ、`FR - derives -> UR`、`制約 - traces -> 要求` の線を引く。本文の記述だけにしない。
2. **子の ID は親の ID から作り、参照はファイル名つき**: 子 PRD の ID は、詳細化している親の要求 ID に `_NN`（同じ親の下で一意な 2 桁の連番）を付けた形にする（例: 親 `FR_006` の子は `FR_006_01`）。サブ要求はさらに `_NN` を付ける（`FR_006_01_01`）。子の要求の種別（UR / FR / NFR / IR / DC）は変えない。親に同じ種別の対応する要求がないときは、詳細化している親要求の番号を借りる（例: 親 `FR_006` を詳細化する非機能要件は `NFR_006_01`）。連番は同じ接頭辞の中で一意にし、どの親を詳細化しているかは親子対応表に必ず書く。ファイルをまたぐ参照は必ず `index.md#FR_006` のようにファイル名と ID を併記する。
3. **親子対応表を置く**: 子の要求が親のどの要求に対応するかを表にする。

| 子 PRD の要求 | 親 PRD の要求 | 関係 |
|-------------|-------------|-----|
| FR_006_01 | `index.md#FR_006` | derives |

4. **包含の向き**: ユースケース図の `<<包含>>` は、基本のユースケースから、含まれるユースケースへ矢印を向ける。
5. **技術詳細は書かない**: 語の一覧ではなく内容で判定する。要求の文は、利用者に見え、かつやり方を 1 つに決めていないときだけ PRD に残す（`prd-review` §4 の 2 つの問い）。振る舞いの規則は spec へ、作り方は design draft へ、プロジェクト全体の原則は CONSTITUTION.md へ置く。

---

# セクション必須度の凡例

> 作成時の補助です。生成する PRD には出力しません。

| マーク             | 意味 | 説明                 |
|-----------------|----|--------------------|
| `<MUST>`        | 必須 | すべてのPRDで必ず記載してください |
| `<RECOMMENDED>` | 推奨 | 可能な限り記載することを推奨します  |
| `<OPTIONAL>`    | 任意 | 必要に応じて記載してください     |

---

# ガイドライン

> 作成時の補助です。生成する PRD には出力しません。

## 含めるべき内容

- ✅ 概要と目的・現状の課題・成功指標
- ✅ ユースケース図（概要・詳細）
- ✅ SysML要求図（requirementDiagram構文）
- ✅ 要求（UR）と要件（機能要件、非機能要件、インターフェース要件、設計制約）の詳細説明と、要件ごとの受け入れ条件
- ✅ ID 体系と UR から要件への派生
- ✅ 要求間の関係（contains, derives, satisfies, verifies, refines, traces）
- ✅ 制約事項・前提条件
- ✅ スコープ外の明示
- ✅ 用語集

## 含めないべき内容（→ Spec / Design Doc へ）

- ❌ 技術的な実装詳細
- ❌ アーキテクチャ・モジュール構成
- ❌ 技術スタックの選定
- ❌ API定義・型定義
- ❌ データベーススキーマ
- ❌ `prd-review` §4 の 2 つの問い（利用者に見えない／やり方を 1 つに決めている）を満たさない文。使う語は問わず、同節の表に従って spec・design draft・CONSTITUTION.md へ送る

## 新規要件追加時の下流伝播チェックリスト

新規要件 ID（FR/PR/IR/DC 等）の追加・リネーム時に以下をすべて満たすこと：

- [ ] PRD 内の ID が昇順（`XX_001`, `XX_002`, ...）を保っている
- [ ] spec のトレーサビリティ表（要件 ID と仕様 ID の対応表）に対応行を追加した（仕様 ID は `SPEC_` + 要件 ID）
- [ ] design のトレーサビリティ表に対応行を追加した
- [ ] ID 命名規約（プロジェクトで定義した規則。例: `FR_001`）を守っている
- [ ] requirement-analyzer エージェントを実行して整合確認した
- [ ] 3 層（PRD / spec / design）のトレース行が同一 PR に含まれている

---

# プロジェクトへのカスタマイズ指針

このテンプレートをプロジェクト用にカスタマイズする際は、以下の項目を更新してください：

1. **要求IDの命名規則**: プロジェクトの規約に合わせる（REQ/FR/PR/IR/DC以外のプレフィックスを使う場合）
2. **リスクレベルの分類**: プロジェクトのリスク評価基準に合わせる
3. **検証方法の分類**: プロジェクトの検証プロセスに合わせる
4. **ユースケース図のスタイル**: プロジェクトのアクター・機能構成に合わせる
5. **用語集の管理方法**: 別ファイル管理にするか、PRD内に含めるか決定する

---

**この Requirement は、AIエージェントが仕様化（Specify）フェーズで参照する、要求と要件の真実の源となります。**
