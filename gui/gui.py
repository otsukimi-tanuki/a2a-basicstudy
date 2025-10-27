import streamlit as st
import requests

ORCHESTRATOR_PDF_URL = "http://localhost:8000/process_pdf"

st.set_page_config(page_title="PDF Auto-Summary → EN Report → Box", layout="centered")

st.title("📌 PDF 自動要約・英語レポート作成ツール")
st.caption("Summarizer → Translator → Box Upload をワンボタンで。")

uploaded_file = st.file_uploader("PDFファイルを選択", type=["pdf"])
note = st.text_input("任意メモ（英訳前に先頭へ付与）", "")

run = st.button("実行")

if run:
    if not uploaded_file:
        st.warning("PDFを選択してください。")
    else:
        with st.spinner("処理中..."):
            files = {"file": (uploaded_file.name, uploaded_file.getvalue(), "application/pdf")}
            data = {"note": note}
            try:
                res = requests.post(ORCHESTRATOR_PDF_URL, files=files, data=data, timeout=300)
                res.raise_for_status()
                payload = res.json()

                st.success("完了！")
                st.subheader("📝 日本語要約（Summarizer）")
                st.code(payload.get("summary", ""), language="markdown")

                st.subheader("🌎 英語レポート（Translator）")
                st.code(payload.get("translated", ""), language="markdown")

                st.subheader("📦 Box アップロード結果")
                box = payload.get("box", {})
                st.json(box)

            except requests.RequestException as e:
                st.error(f"エラー: {e}")
