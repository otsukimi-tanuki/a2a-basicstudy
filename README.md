# A2A Multi-Agent (Summarize JP → Translate EN → Upload to Box)

日本語の PDF を GUI からアップロードし、
Orchestrator が各 Agent（Summarizer → Translator → Box Upload）を順に呼んで英語レポートを作成・保存するサンプルプロジェクトです。

## 概要
- アーキテクチャ: Agent-to-Agent (A2A)。各 Agent は独立した FastAPI サーバで提供。
- ワークフロー: GUI（Streamlit） → Orchestrator → Summarizer → Translator → Box Upload
- 出力ファイル名のフォーマット: `YYYYMMDD_HHMMSS_report.txt`

## コンポーネントと役割
- `orchestrator/orchestrator.py` — GUI からのリクエストを受け取り、各 Agent を順に呼び出す制御ロジック。
- `summarizer_agent/summarizer.py` — 日本語テキスト（または PDF）を受け取り要約を返すサービス。
- `translator_agent/translator.py` — 日本語要約を英語に翻訳して返すサービス。
- `box_agent/box_uploader.py` — ファイルを Box（クラウドストレージ）へ保存するサービス。
- `gui/gui.py` — Streamlit による簡易 GUI。
- `sample_docs/sample.pdf` — テスト用サンプル PDF。

## API 入出力（設計例）
- Summarizer (POST /summarize)
	- Request: `{ "text": "..." }` または multipart/form-data で PDF
	- Response: `{ "summary": "日本語の要約テキスト" }`

- Translator (POST /translate)
	- Request: `{ "text": "日本語テキスト" }`
	- Response: `{ "translation": "English translation" }`

- Box Uploader (POST /upload)
	- Request: multipart/form-data または `{ "filename": "...", "content": "..." }`
	- Response: `{ "status": "uploaded", "file": "YYYYMMDD_HHMMSS_report.txt", "url": "...optional..." }`

- Orchestrator (POST /run)
	- Request: multipart/form-data (file=pdf)
	- Response: `{ "status": "ok", "file": "YYYYMMDD_HHMMSS_report.txt", "url": "..." }`

実装上の注意: ここで示した契約はサンプルです。実装に合わせてエンドポイントや入力形式（JSON / multipart）を統一してください。

## セットアップ（Windows / PowerShell 推奨）
1. Python 仮想環境の作成と有効化
```powershell
cd c:\1_devfold\a2a-basicstudy
python -m venv .venv
.\.venv\Scripts\Activate.ps1   # PowerShell 用
```

2. 依存関係のインストール
```powershell
pip install -r requirements.txt
```

## プロジェクト構成
multi_agent_system/
├── orchestrator/
│   └── orchestrator.py
├── summarizer_agent/
│   └── summarizer.py
├── translator_agent/
│   └── translator.py
├── box_agent/
│   └── box_uploader.py
├── gui/
│   └── gui.py
├── sample_docs/
│   └── sample.pdf
├── requirements.txt
└── README.md
