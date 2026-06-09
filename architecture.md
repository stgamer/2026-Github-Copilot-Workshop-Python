# Webアプリケーションアーキテクチャ設計書

## 概要

ポモドーロタイマーの Webアプリケーションを Flask + HTML/CSS/JavaScript で実装するにあたって、**テスト容易性と保守性を重視した責務分離設計** を採用します。

---

## 1. 技術スタック

| レイヤー | 技術 | 用途 |
|---------|------|------|
| **バックエンド** | Flask | Webフレームワーク、API提供、ルーティング |
| **データベース** | SQLite | セッション履歴、設定値の永続化 |
| **フロントエンド** | HTML5, CSS3 | マークアップ、スタイリング |
| **フロントエンド** | JavaScript (Vanilla) | UI 制御、タイマーロジック |
| **テスト (Python)** | pytest | バックエンド単体テスト、統合テスト |
| **テスト (JS)** | Vitest / Jest | フロントエンド単体テスト |

---

## 2. アーキテクチャ全体図

```
┌─────────────────────────────────────────────────────────────────┐
│                         HTML/CSS/JavaScript                      │
│                                                                   │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  UI Components (タイマー表示、ボタン、進捗表示)              │  │
│  └──────────────────────────────────────────────────────────┘  │
│                              ▲                                    │
│                              │                                    │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  JavaScript Logic (app.js)                                │  │
│  │  - タイマー計算ロジック                                    │  │
│  │  - イベントハンドリング                                    │  │
│  └──────────────────────────────────────────────────────────┘  │
│                              │                                    │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  Pure Functions (timerLogic.js)                           │  │
│  │  - calculateRemainingSeconds()                            │  │
│  │  - getNextMode()                                          │  │
│  │  - shouldNotifyComplete()                                 │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              ▼ HTTP API
┌─────────────────────────────────────────────────────────────────┐
│                        Flask (Python)                            │
│                                                                   │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  routes/ (ルーティング層)                                 │  │
│  │  - timer_routes.py                                        │  │
│  │    POST /api/start, /api/pause, /api/reset               │  │
│  │    POST /api/complete                                     │  │
│  │    GET /api/history                                       │  │
│  └──────────────────────────────────────────────────────────┘  │
│                              ▼                                    │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  services/ (ビジネスロジック層)                            │  │
│  │  - timer_service.py                                       │  │
│  │    * tick()                                               │  │
│  │    * next_mode()                                          │  │
│  │    * is_finished()                                        │  │
│  │    * format_time()                                        │  │
│  └──────────────────────────────────────────────────────────┘  │
│                              ▼                                    │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  repositories/ (データアクセス層)                           │  │
│  │  - history_repo.py                                        │  │
│  │    * save_session()                                       │  │
│  │    * get_history()                                        │  │
│  │    * get_statistics()                                     │  │
│  └──────────────────────────────────────────────────────────┘  │
│                              ▼                                    │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  SQLite Database                                          │  │
│  │  - sessions テーブル                                      │  │
│  │  - settings テーブル                                      │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 3. ディレクトリ構成

```
1.pomodoro/
├── app.py                      # Flask アプリケーション本体
├── config.py                   # 設定値管理（定数、環境変数）
├── models.py                   # データモデル定義
├── routes/
│   └── timer_routes.py         # タイマーのルーティング定義
├── services/
│   └── timer_service.py        # タイマー制御ロジック
├── repositories/
│   └── history_repo.py         # SQLite とのデータアクセス
├── templates/
│   └── index.html              # UI テンプレート
├── static/
│   ├── css/
│   │   └── style.css           # スタイル定義
│   └── js/
│       ├── app.js              # メイン JavaScript（イベント処理、UI 制御）
│       └── timerLogic.js       # 計算ロジック（純粋関数）
├── tests/
│   ├── test_timer_service.py   # services/ のテスト
│   ├── test_routes.py          # routes/ のテスト
│   ├── test_history_repo.py    # repositories/ のテスト
│   └── test_timerLogic.js      # static/js/ のテスト
├── requirements.txt            # Python 依存関係
└── package.json (JSON)         # Node.js 依存関係（JavaScript テスト用）
```

---

## 4. 各レイヤーの責務と設計

### 4.1 ルーティング層 (routes/timer_routes.py)

**責務**: HTTP リクエスト/レスポンスの処理と入力検証

**提供するエンドポイント**:
- `GET /` → HTML 画面を表示
- `POST /api/start` → タイマー開始（ボディ: JSON）
- `POST /api/pause` → タイマー一時停止
- `POST /api/reset` → タイマーリセット
- `POST /api/complete` → セッション完了＆履歴保存
- `GET /api/history` → 履歴情報取得（クエリパラメータ: limit=10 等）

**責務の分離**:
- ルート関数はリクエスト/レスポンスのみ担当
- ビジネスロジックは `timer_service` に委譲
- データアクセスは `history_repo` に委譲

**例**:
```python
# routes/timer_routes.py
@bp.route('/api/complete', methods=['POST'])
def complete_session():
    data = request.json
    session_id = timer_service.complete_session(
        duration=data.get('duration'),
        mode=data.get('mode')
    )
    history_repo.save_session(session_id, data)
    return jsonify({'status': 'ok'}), 200
```

---

### 4.2 ビジネスロジック層 (services/timer_service.py)

**責務**: タイマー制御、モード管理、状態遷移の計算

**主要な関数**:
- `tick(current_seconds)` → 残り秒数を 1 秒進める
- `is_finished(remaining_seconds)` → タイマー終了判定
- `next_mode(current_mode)` → 次のモード（Work → Short Break → Work...）を返す
- `format_time(seconds)` → "MM:SS" 形式にフォーマット
- `should_notify_complete(remaining_seconds)` → 通知条件判定

**設計ポイント**:
- **無状態関数**: サービスはセッション情報を保持しない（ステートレス）
- **入力値は呼び出し側から渡す**: 計算に必要な値を全て引数で受け取る
- **戻り値は計算結果のみ**: 副作用がない純粋関数
- **設定値は `config.py` から読む**: タイマー秒数、モード定義等

**メリット**:
- テストが簡単（入力値を指定して出力を検証するだけ）
- Flask の外でも再利用可能
- 並行実行でも問題なし

**例**:
```python
# services/timer_service.py
def tick(remaining_seconds: int) -> int:
    """残り秒数を1秒減らす"""
    if remaining_seconds > 0:
        return remaining_seconds - 1
    return 0

def is_finished(remaining_seconds: int) -> bool:
    """タイマー終了判定"""
    return remaining_seconds == 0

def next_mode(current_mode: str) -> str:
    """次のモード遷移"""
    if current_mode == 'work':
        return 'short_break'
    elif current_mode == 'short_break':
        return 'work'
    return 'work'
```

---

### 4.3 データアクセス層 (repositories/history_repo.py)

**責務**: SQLite との通信、CRUD 操作の実装

**主要な関数**:
- `save_session(session_data: dict)` → セッション履歴を DB に保存
- `get_history(limit: int = 100)` → 履歴一覧取得
- `get_statistics(days: int = 7)` → 過去N日の統計取得
- `delete_session(session_id: str)` → セッション削除（オプション）

**設計ポイント**:
- **インターフェース化**: リポジトリの操作を統一インターフェースに
- **テスト時にモック可能**: 単体テストで実 DB ではなくメモリ内実装に差し替え
- **例外処理**: DB エラーは呼び出し側へ伝播させる

**例**:
```python
# repositories/history_repo.py
class HistoryRepository:
    def save_session(self, session_data: dict) -> str:
        """セッションを DB に保存"""
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO sessions (start_time, duration, mode) VALUES (?, ?, ?)',
            (session_data['start_time'], session_data['duration'], session_data['mode'])
        )
        conn.commit()
        session_id = cursor.lastrowid
        conn.close()
        return session_id

    def get_history(self, limit: int = 100) -> list:
        """履歴を取得"""
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM sessions LIMIT ?', (limit,))
        rows = cursor.fetchall()
        conn.close()
        return rows
```

---

### 4.4 フロントエンド (HTML/CSS/JavaScript)

#### 4.4.1 UI層 (index.html + style.css)

**責務**: ユーザーインターフェース表示

**主要要素**:
- タイマー数字表示
- 現在のモード表示（Work / Short Break / Long Break）
- コントロールボタン（Start, Pause, Reset）
- 進捗表示（円形プログレス or バー）
- 履歴エリア
- 設定パネル（オプション）

**特徴**:
- モックの画面設計に従う
- レスポンシブデザイン対応
- ダークテーマ/ライトテーマ対応（オプション）

---

#### 4.4.2 ロジック層 (app.js + timerLogic.js)

**app.js** (イベント処理・UI 制御):
- ボタンクリック時のハンドラ
- サーバー API 呼び出し
- UI 更新処理
- WebSocket / Fetch でサーバーと通信

**timerLogic.js** (純粋関数):
- `calculateRemainingSeconds(startTime, currentTime, duration)` → 残り秒数を計算
- `getNextMode(currentMode)` → 次のモード遷移
- `shouldNotifyComplete(remainingSeconds)` → 通知条件判定
- `formatTime(seconds)` → "MM:SS" に整形

**設計ポイント**:
- **timerLogic.js は DOM に依存しない**: 計算ロジックだけを記述
- **app.js は DOM 操作とサーバー通信を担当**: UI 更新とビジネスロジックの分離

**メリット**:
- `timerLogic.js` を Vitest でテスト可能
- app.js のバグと計算バグを分離
- 将来、フレームワーク(React/Vue)移行時に timerLogic.js を再利用可能

**例**:
```javascript
// static/js/timerLogic.js
function calculateRemainingSeconds(startTime, currentTime, initialDuration) {
  const elapsedSeconds = Math.floor((currentTime - startTime) / 1000);
  const remaining = initialDuration - elapsedSeconds;
  return Math.max(0, remaining);
}

function formatTime(seconds) {
  const minutes = Math.floor(seconds / 60);
  const secs = seconds % 60;
  return `${minutes.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
}

// static/js/app.js
document.getElementById('startBtn').addEventListener('click', async () => {
  const response = await fetch('/api/start', { method: 'POST' });
  const data = await response.json();
  renderTimer(data.remaining_seconds);
});
```

---

## 5. データフロー

### 5.1 タイマー開始フロー

```
1. ユーザー → Start ボタンをクリック
   ↓
2. JavaScript → fetch('/api/start') を実行
   ↓
3. Flask (routes) → POST /api/start ハンドラ
   ↓
4. Services → timer_service.start() で初期化
   ↓
5. Response → JSON: { remaining_seconds: 1500, mode: 'work' }
   ↓
6. JavaScript → setInterval() でローカルカウントダウン開始
   ↓
7. UI → "25:00" → "24:59" → ... を表示
```

### 5.2 セッション完了フロー

```
1. タイマーが 0:00 に到達
   ↓
2. JavaScript → fetch('/api/complete', { mode: 'work', duration: 1500 })
   ↓
3. Flask (routes) → POST /api/complete ハンドラ
   ↓
4. Services → timer_service.next_mode() で次のモード計算
   ↓
5. Repositories → history_repo.save_session() で履歴を DB に保存
   ↓
6. Response → JSON: { next_mode: 'short_break', next_duration: 300 }
   ↓
7. JavaScript → UI を更新、新しいモードでタイマー開始
```

---

## 6. テスト戦略

### 6.1 Python 側テスト (pytest)

**テスト対象**:

1. **services/timer_service.py**
   - tick() 関数のテスト
   - is_finished() の判定テスト
   - next_mode() の遷移テスト
   - format_time() の整形テスト

   ```python
   def test_tick_decreases_seconds():
       result = timer_service.tick(100)
       assert result == 99
   
   def test_is_finished_when_zero():
       assert timer_service.is_finished(0) == True
       assert timer_service.is_finished(1) == False
   
   def test_next_mode_work_to_break():
       assert timer_service.next_mode('work') == 'short_break'
   ```

2. **repositories/history_repo.py**
   - save_session() のテスト
   - get_history() のテスト
   - 異常系（DB エラー等）のテスト

   ```python
   def test_save_session():
       data = { 'start_time': '2026-06-09T10:00:00', 'duration': 1500, 'mode': 'work' }
       session_id = history_repo.save_session(data)
       assert session_id is not None
   ```

3. **routes/timer_routes.py**
   - HTTP ステータスコードの検証
   - レスポンス JSON のスキーマ検証
   - 入力検証（不正な値を送信した場合）

   ```python
   def test_post_start_returns_ok(client):
       response = client.post('/api/start')
       assert response.status_code == 200
       assert 'remaining_seconds' in response.json
   ```

### 6.2 JavaScript 側テスト (Vitest / Jest)

**テスト対象**:

1. **static/js/timerLogic.js**
   - 残り秒数計算
   - 時間フォーマット
   - モード遷移

   ```javascript
   describe('timerLogic', () => {
     test('calculateRemainingSeconds', () => {
       const remaining = calculateRemainingSeconds(0, 100000, 1500);
       expect(remaining).toBeLessThanOrEqual(1500);
     });
   
     test('formatTime', () => {
       expect(formatTime(65)).toBe('01:05');
       expect(formatTime(0)).toBe('00:00');
     });
   });
   ```

### 6.3 統合テスト

**テスト対象**:
- Flask サーバー起動 → JavaScript でリクエスト → レスポンス検証
- セッション保存後、履歴が正しく取得できるか

---

## 7. 外部システムとの連携

### 7.1 通知機能（将来の拡張）

**JavaScript 側**:
- ブラウザの Notification API を使用
- Audio API で音声再生

**Python 側**:
- サーバー側での条件判定は必要なし（クライアント側で判定）

### 7.2 設定保存（将来の拡張）

**ローカルストレージ** (クライアント側):
- localStorage でクライアント設定を保存
- サーバーとは同期しない（シングルユーザー前提）

**サーバー側** (オプション):
- Flask のセッション機能で設定を保存
- `/api/settings` エンドポイントで取得/更新

---

## 8. 開発フロー

### 8.1 段階的実装順序

1. **Phase 1: MVP**
   - routes/timer_routes.py（GET / のみ）
   - templates/index.html（静的 HTML）
   - static/css/style.css（基本スタイル）

2. **Phase 2: ロジック実装**
   - services/timer_service.py
   - static/js/timerLogic.js（純粋関数）
   - static/js/app.js（タイマー開始・停止）

3. **Phase 3: 履歴機能**
   - models.py（データモデル定義）
   - repositories/history_repo.py
   - POST /api/complete エンドポイント
   - GET /api/history エンドポイント

4. **Phase 4: テスト充実**
   - pytest で services/ と repositories/ をテスト
   - Vitest で static/js/ をテスト
   - 統合テストで全体動作確認

### 8.2 ローカル開発環境構築

```bash
# Python 環境
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# JavaScript 環境（テスト用）
npm install
npm test

# Flask サーバー起動
flask run

# ブラウザで http://localhost:5000 にアクセス
```

---

## 9. 設計上の重要なポイント

### 9.1 責務の分離がテスト容易性を実現

- **services/** のロジックが DOM や DB に依存しない → 単体テスト容易
- **repositories/** が DB アクセスに特化 → モック可能
- **routes/** が HTTP 処理に特化 → リクエスト/レスポンス検証に集中

### 9.2 フロントエンド側の純粋関数化

- **timerLogic.js** の計算ロジックが DOM 非依存 → テスト可能
- **app.js** が UI 更新に専念 → バグ原因を絞れる

### 9.3 クライアント側でタイマー計算

- ブラウザの `setInterval()` でタイマーを駆動 → サーバー負荷低減
- サーバーは起動・停止・完了のタイミングのみ処理 → スケーラビリティ向上

### 9.4 ステートレス設計

- Flask はリクエストごとに独立した処理を実行 → 並行アクセス対応
- 設定値はクライアント側で保持 → サーバーメモリ節約

---

## 10. 今後の拡張性

この設計は、以下の機能追加を想定しています。

- **通知機能**: Notification API + Audio API
- **設定パネル**: タイマー秒数・モードのカスタマイズ
- **ダークモード**: CSS 変数で切り替え
- **複数ユーザー対応**: 認証機能の追加
- **統計ダッシュボード**: 履歴の可視化
- **モバイル対応**: レスポンシブデザイン
- **フレームワーク移行**: React/Vue への移行時に timerLogic.js は再利用可能

---

## 11. まとめ

このアーキテクチャの要点：

| 項目 | 設計 | メリット |
|------|------|---------|
| **責務分離** | ルーティング / ロジック / データアクセス | テストが容易、保守しやすい |
| **ステートレス** | 計算ロジックに状態を保持しない | 並行実行対応、予測可能 |
| **クライアント側制御** | setInterval() でタイマー駆動 | サーバー負荷低減、UI 反応速い |
| **純粋関数化** | timerLogic.js の計算ロジック分離 | 単体テスト容易、再利用可能 |
| **段階的実装** | MVP → ロジック → 履歴 → テスト | リスク分散、早期フィードバック |

