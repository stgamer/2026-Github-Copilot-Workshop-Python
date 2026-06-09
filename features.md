# ポモドーロタイマー Webアプリケーション - 機能一覧

## 概要

このドキュメントは、`architecture.md` で設計したポモドーロタイマー Webアプリケーションの実装に必要な機能を、Phase 単位で整理したものです。

---

## Phase 1: MVP（最小限の実用プロダクト）

### 目標
ブラウザでタイマーが動作し、基本的なカウントダウンができる状態

### 1.1 プロジェクト初期セットアップ

- [ ] `requirements.txt` の作成
  - Flask
  - その他必要な依存関係の記載
- [ ] `config.py` の作成
  - タイマー時間定数の定義（作業時間、休憩時間等）
  - モード定義
  - DB パスの定義
- [ ] `models.py` の作成
  - Session データモデル
  - その他必要なデータモデル
- [ ] `app.py` の作成
  - Flask アプリケーションの初期化
  - Blueprint 登録
  - エラーハンドリング基本設定

### 1.2 バックエンド: ルーティング層

- [ ] `routes/timer_routes.py` の作成
  - `GET /` → index.html を表示
  - `POST /api/start` → タイマー開始レスポンス
  - `POST /api/pause` → タイマー一時停止レスポンス
  - `POST /api/reset` → タイマーリセットレスポンス
  - エラーレスポンス（400, 500 等）の実装

### 1.3 バックエンド: ビジネスロジック層

- [ ] `services/timer_service.py` の作成
  - `tick(remaining_seconds)` 関数
    - 残り秒数を 1 秒減らす
    - 0 以下にならないようクリップ
  - `is_finished(remaining_seconds)` 関数
    - タイマー終了判定
  - `next_mode(current_mode)` 関数
    - モード遷移ロジック（Work → Short Break → Work...）
  - `format_time(seconds)` 関数
    - 秒数を "MM:SS" 形式にフォーマット
  - `get_initial_duration(mode)` 関数
    - モードから初期秒数を取得

### 1.4 フロントエンド: UI

- [ ] `templates/index.html` の作成
  - タイマー表示エリア（数字）
  - モード表示エリア（Work / Short Break 等）
  - コントロールボタン（Start, Pause, Reset）
  - 進捗表示エリア（円形 or バー）
  - 基本的なレイアウト構造

- [ ] `static/css/style.css` の作成
  - タイマー数字のスタイル
  - ボタンのスタイル
  - レイアウト（Flexbox / Grid）
  - レスポンシブデザイン（モバイル対応基本）
  - 色の定義（背景、文字、ボタン色）

### 1.5 フロントエンド: ロジック

- [ ] `static/js/timerLogic.js` の作成（純粋関数）
  - `calculateRemainingSeconds(startTime, currentTime, initialDuration)` 関数
    - 経過時間からタイマー残り秒数を計算
  - `formatTime(seconds)` 関数
    - 秒を "MM:SS" に整形
  - `getNextMode(currentMode)` 関数
    - 次のモードを計算

- [ ] `static/js/app.js` の作成（メインロジック）
  - グローバル変数の定義
    - `timerStartTime`
    - `timerDuration`
    - `currentMode`
    - `isRunning`
  - Start ボタンのクリックハンドラ
    - `/api/start` に POST リクエスト
    - `setInterval()` でタイマー開始
  - Pause ボタンのクリックハンドラ
    - `/api/pause` に POST リクエスト
    - `clearInterval()` でタイマー停止
  - Reset ボタンのクリックハンドラ
    - `/api/reset` に POST リクエスト
    - タイマーをリセット
  - UI 更新関数
    - 画面のタイマー数字を更新
    - モード表示を更新
    - ボタンの有効/無効を切り替え

### 1.6 テスト: バックエンド

- [ ] `tests/test_timer_service.py` の作成
  - `test_tick_decreases_seconds()` → tick() で秒数が減ること
  - `test_tick_does_not_go_negative()` → tick() が負の値にならないこと
  - `test_is_finished_at_zero()` → is_finished(0) が True を返すこと
  - `test_is_finished_at_positive()` → is_finished(1) が False を返すこと
  - `test_next_mode_work_to_break()` → work モードが short_break に遷移すること
  - `test_next_mode_break_to_work()` → short_break モードが work に遷移すること
  - `test_format_time_minutes_seconds()` → 秒を正しく "MM:SS" に整形すること

- [ ] `tests/test_routes.py` の作成
  - `test_get_index_returns_html()` → GET / が 200 を返すこと
  - `test_post_start_returns_ok()` → POST /api/start が 200 を返すこと
  - `test_post_start_returns_json_with_duration()` → レスポンスに `remaining_seconds` が含まれること

### 1.7 ドキュメント

- [ ] README.md の更新
  - 開発環境構築手順
  - ローカル実行手順
  - テスト実行手順

---

## Phase 2: 履歴・統計機能

### 目標
セッション完了時に履歴を保存し、統計情報が表示できる状態

### 2.1 バックエンド: データベース

- [ ] SQLite スキーマの定義
  - `sessions` テーブル
    - `id` (INTEGER PRIMARY KEY)
    - `start_time` (DATETIME)
    - `duration` (INTEGER) ← 実際にかかった秒数
    - `mode` (TEXT) ← work / short_break / long_break
    - `completed` (BOOLEAN)
  - `settings` テーブル（将来の拡張用）
    - `key` (TEXT)
    - `value` (TEXT)

### 2.2 バックエンド: データアクセス層

- [ ] `repositories/history_repo.py` の作成
  - `save_session(session_data)` 関数
    - セッション情報を DB に保存
    - 成功時に session_id を返す
    - DB エラー時は例外を raise
  - `get_history(limit=100)` 関数
    - 最新の履歴を limit 件取得
    - リストで返す
  - `get_statistics(days=7)` 関数
    - 過去 N 日間の完了数、総時間を計算
    - 辞書で返す
  - `initialize_db()` 関数
    - DB スキーマを初期化（テーブル作成）
    - アプリケーション起動時に実行

### 2.3 バックエンド: ルーティング拡張

- [ ] `routes/timer_routes.py` に新規エンドポイント追加
  - `POST /api/complete`
    - リクエストボディ: `{ duration, mode }`
    - セッション完了と履歴保存を実行
    - レスポンス: `{ next_mode, next_duration }`
  - `GET /api/history`
    - クエリパラメータ: `limit=100` (オプション)
    - 履歴一覧を JSON で返す
  - `GET /api/statistics`
    - クエリパラメータ: `days=7` (オプション)
    - 統計情報を JSON で返す

### 2.4 フロントエンド: ロジック拡張

- [ ] `static/js/app.js` に処理追加
  - タイマー終了時に自動的に `/api/complete` を呼ぶ
  - レスポンスから次のモード、次の秒数を取得
  - 自動で次のタイマーを開始（または表示を更新）
  - セッション完了の通知表示

### 2.5 フロントエンド: UI 拡張

- [ ] `templates/index.html` に要素追加
  - 履歴エリア
    - 最新のセッション情報を表示
  - 統計エリア
    - 本日の完了数
    - 今週の総時間

- [ ] `static/css/style.css` に新規スタイル追加
  - 履歴エリアのスタイル
  - 統計エリアのスタイル

### 2.6 テスト: 追加

- [ ] `tests/test_history_repo.py` の作成
  - `test_save_session()` → セッションが保存されること
  - `test_get_history()` → 履歴が正しく取得されること
  - `test_get_statistics()` → 統計が正しく計算されること

- [ ] `tests/test_routes.py` に新規テスト追加
  - `test_post_complete_returns_next_mode()` → `POST /api/complete` が正しくレスポンスを返すこと
  - `test_get_history_returns_list()` → `GET /api/history` がリストを返すこと
  - `test_get_statistics_returns_dict()` → `GET /api/statistics` が辞書を返すこと

---

## Phase 3: 設定・カスタマイズ機能

### 目標
タイマー時間や通知をカスタマイズできる状態

### 3.1 フロントエンド: 設定パネル UI

- [ ] `templates/index.html` に設定パネルを追加
  - 設定ボタン（歯車アイコン等）
  - モーダルまたはサイドバー形式の設定画面
  - 設定項目
    - 作業時間（デフォルト: 25 分）
    - 短休憩時間（デフォルト: 5 分）
    - 長休憩時間（デフォルト: 15 分）
    - 長休憩の頻度（4 サイクル後等）

- [ ] `static/css/style.css` に設定パネルのスタイル追加

### 3.2 フロントエンド: 設定管理

- [ ] `static/js/timerLogic.js` に関数追加
  - `calculateCustomDuration(mode, customSettings)` 関数
    - カスタム設定に基づいて秒数を計算

- [ ] `static/js/app.js` に処理追加
  - 設定パネルの表示/非表示切り替え
  - 設定値の入力ハンドラ
  - ローカルストレージへの保存/読み込み
  - 設定値からタイマー秒数を更新

### 3.3 バックエンド: 設定保存（オプション）

- [ ] `repositories/history_repo.py` に関数追加
  - `save_settings(settings_dict)` 関数
  - `get_settings()` 関数

- [ ] `routes/timer_routes.py` にエンドポイント追加
  - `GET /api/settings`
  - `POST /api/settings`

### 3.4 テスト

- [ ] `tests/test_timerLogic.js` の作成（JavaScript）
  - `test_calculateCustomDuration()` → カスタム秒数が正しく計算されること
  - `test_formatTime()` → 秒が正しく整形されること

---

## Phase 4: 通知・サウンド機能

### 目標
タイマー完了時に通知と音声を出す状態

### 4.1 フロントエンド: ブラウザ通知

- [ ] `static/js/app.js` に処理追加
  - ブラウザ Notification API を使用
  - タイマー完了時に通知を表示
    - タイトル: "Pomodoro Timer"
    - メッセージ: "Work session completed!" 等

### 4.2 フロントエンド: 音声再生

- [ ] 効果音ファイルの準備
  - `static/audio/complete.mp3` 等

- [ ] `static/js/app.js` に処理追加
  - Audio API を使用して音声再生
  - 設定で音声のオン/オフを切り替え

### 4.3 テスト

- [ ] 通知と音声のテスト（マニュアルテスト）

---

## Phase 5: UI/UX 改善

### 目標
ユーザー体験を向上させた完成版

### 5.1 UI 拡張

- [ ] ダークモード / ライトモード対応
  - CSS 変数の使用
  - OS 設定に応じた自動切り替え（オプション）

- [ ] キーボードショートカット対応
  - Space キー: Start/Pause 切り替え
  - R キー: Reset

- [ ] アニメーション追加
  - タイマー数字の変更時のアニメーション
  - ボタンのホバーエフェクト
  - モード切り替え時のトランジション

### 5.2 レスポンシブデザイン

- [ ] モバイル対応の調整
  - タッチ対応ボタンの拡大
  - 画面サイズに応じた レイアウト調整

### 5.3 アクセシビリティ

- [ ] ARIA ラベルの追加
- [ ] キーボードナビゲーション対応
- [ ] コントラスト比の確認

### 5.4 パフォーマンス

- [ ] JavaScript の最適化
- [ ] CSS の最適化
- [ ] 画像の最適化（あれば）

---

## Phase 6: 統合テスト・品質保証

### 目標
アプリケーション全体の動作が正常であることを確認

### 6.1 統合テスト

- [ ] `tests/test_integration.py` の作成
  - タイマー開始 → 完了 → 履歴保存 の一連のフロー
  - DB の整合性確認
  - API レスポンスの検証

### 6.2 E2E テスト（オプション）

- [ ] Playwright または Selenium でブラウザ操作テスト
  - UI ボタンをクリック
  - タイマーが動作すること
  - 履歴が表示されること

### 6.3 パフォーマンステスト（オプション）

- [ ] ローカルストレージがいっぱいになった場合の動作
- [ ] 大量の履歴がある場合のページロード時間

### 6.4 マニュアルテスト

- [ ] ブラウザ互換性テスト（Chrome, Firefox, Safari 等）
- [ ] モバイルブラウザでのテスト
- [ ] 通知と音声の確認

---

## 実装チェックリスト（まとめ）

### Phase 1: MVP
- [ ] プロジェクト初期セットアップ
- [ ] Flask ルーティング基本
- [ ] タイマーロジック (services/)
- [ ] フロントエンド UI
- [ ] 基本テスト

**ゴール**: ブラウザでタイマーが動作

### Phase 2: 履歴・統計
- [ ] データベース設計・実装
- [ ] リポジトリ層実装
- [ ] API エンドポイント追加
- [ ] UI 拡張（履歴・統計表示）
- [ ] テスト追加

**ゴール**: セッション履歴が保存・表示される

### Phase 3: 設定
- [ ] 設定パネル UI
- [ ] ローカルストレージ連携
- [ ] カスタムタイマー秒数対応
- [ ] テスト追加

**ゴール**: ユーザーがタイマー時間をカスタマイズできる

### Phase 4: 通知・音声
- [ ] ブラウザ通知実装
- [ ] 音声再生実装
- [ ] マニュアルテスト

**ゴール**: 完了時に通知と音声が鳴る

### Phase 5: UI/UX 改善
- [ ] ダークモード対応
- [ ] キーボードショートカット
- [ ] アニメーション追加
- [ ] レスポンシブ調整
- [ ] アクセシビリティ対応

**ゴール**: 完成度の高い UI/UX

### Phase 6: 品質保証
- [ ] 統合テスト
- [ ] E2E テスト（オプション）
- [ ] ブラウザ互換性テスト
- [ ] パフォーマンステスト

**ゴール**: 本番環境へのリリース準備完了

---

## 優先度の指標

### 必須（Core）
- Phase 1 全て
- Phase 2 全て

### 推奨（Important）
- Phase 3, 4 の基本機能

### 拡張（Nice to Have）
- Phase 5 の UI/UX 改善
- Phase 6 の E2E テスト

---

## 次のステップ

1. 本ドキュメントをチェックリストとして使用
2. Phase 1 から順番に実装
3. 各 Phase ごとにローカルテスト実施
4. Phase 完了ごとにドキュメント更新

