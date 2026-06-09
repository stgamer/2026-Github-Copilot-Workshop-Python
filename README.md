ワークショップの手順：https://moulongzhang.github.io/2025-Github-Copilot-Workshop/github-copilot-workshop/#0

## Pomodoro Timer (Step 1)

実装場所：`1.pomodoro/`

### セットアップ

```bash
cd 1.pomodoro
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### ローカル起動

```bash
cd 1.pomodoro
flask --app app run --debug
```

ブラウザで `http://127.0.0.1:5000` を開くと、ポモドーロタイマー画面が表示されます。

### テスト

```bash
cd 1.pomodoro
pytest -q
```
