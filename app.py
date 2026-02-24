import streamlit as st
from google import genai
from google.genai import types
import os
import time
import tempfile

# ── Page config ─────────────────────────────────────────────
st.set_page_config(
    page_title="音声スコアリング",
    page_icon="🎙️",
    layout="wide",
)

# ── Custom CSS ───────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@300;400;500;700&family=DM+Mono:wght@400;500&display=swap');

html, body, [class*="css"] {
    font-family: 'Noto Sans JP', sans-serif;
}

/* Background */
.stApp {
    background: #0d0f14;
    color: #e8eaf0;
}

/* Header */
.hero {
    text-align: center;
    padding: 3rem 1rem 2rem;
    border-bottom: 1px solid #1e2230;
    margin-bottom: 2rem;
}
.hero h1 {
    font-size: 2.4rem;
    font-weight: 700;
    letter-spacing: -0.5px;
    background: linear-gradient(135deg, #7eb8f7 0%, #a78bfa 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 0.4rem;
}
.hero p {
    color: #6b7280;
    font-size: 0.95rem;
    font-weight: 300;
}

/* Cards */
.card {
    background: #13151c;
    border: 1px solid #1e2230;
    border-radius: 12px;
    padding: 1.5rem;
    margin-bottom: 1.2rem;
}

/* Score badge */
.score-badge {
    display: inline-block;
    font-family: 'DM Mono', monospace;
    font-size: 3rem;
    font-weight: 500;
    color: #7eb8f7;
    line-height: 1;
}
.score-label {
    font-size: 0.75rem;
    color: #6b7280;
    text-transform: uppercase;
    letter-spacing: 2px;
    margin-top: 0.25rem;
}

/* Category row */
.cat-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 0.6rem 0;
    border-bottom: 1px solid #1e2230;
    font-size: 0.9rem;
}
.cat-row:last-child { border-bottom: none; }
.cat-name { color: #c9cdd6; }
.cat-score {
    font-family: 'DM Mono', monospace;
    color: #a78bfa;
    font-size: 1rem;
}

/* Transcript box */
.transcript-box {
    background: #0a0c10;
    border: 1px solid #1e2230;
    border-radius: 8px;
    padding: 1.2rem 1.5rem;
    font-size: 0.88rem;
    line-height: 1.9;
    color: #bcc3d0;
    max-height: 420px;
    overflow-y: auto;
    white-space: pre-wrap;
    font-family: 'DM Mono', monospace;
}

/* Streamlit overrides */
.stButton > button {
    background: linear-gradient(135deg, #3b6fd4, #7c3aed);
    color: white;
    border: none;
    border-radius: 8px;
    padding: 0.6rem 2rem;
    font-family: 'Noto Sans JP', sans-serif;
    font-weight: 500;
    width: 100%;
    transition: opacity 0.2s;
}
.stButton > button:hover { opacity: 0.85; }

div[data-testid="stFileUploader"] {
    background: #13151c;
    border: 1px dashed #2d3348;
    border-radius: 12px;
    padding: 1rem;
}

.stProgress > div > div { background: linear-gradient(90deg, #3b6fd4, #a78bfa); }

.stDownloadButton > button {
    background: #1e2230 !important;
    color: #7eb8f7 !important;
    border: 1px solid #2d3348 !important;
    border-radius: 8px !important;
    width: 100% !important;
}
.stDownloadButton > button:hover { background: #252a3a !important; }

.stAlert { border-radius: 8px; }

h2, h3 { color: #c9cdd6 !important; font-weight: 500 !important; }

section-title {
    font-size: 0.7rem;
    text-transform: uppercase;
    letter-spacing: 3px;
    color: #4b5268;
    margin-bottom: 0.8rem;
    display: block;
}
</style>
""", unsafe_allow_html=True)

# ── Hero ─────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
    <h1>🎙️ 音声スコアリング</h1>
    <p>音声ファイルをアップロードして、文字起こしとコミュニケーション評価を取得</p>
</div>
""", unsafe_allow_html=True)


# ── Sidebar: API Key ─────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="padding: 0.5rem 0 1.2rem;">
        <div style="font-size:0.7rem; text-transform:uppercase; letter-spacing:3px; color:#4b5268; margin-bottom:0.8rem;">設定</div>
        <div style="font-size:1.1rem; font-weight:600; color:#c9cdd6; margin-bottom:0.3rem;">🔑 API キー</div>
        <div style="font-size:0.8rem; color:#6b7280;">Gemini API キーを入力してください</div>
    </div>
    """, unsafe_allow_html=True)

    api_key_input = st.text_input(
        "Gemini API Key",
        type="password",
        placeholder="AIzaSy...",
        label_visibility="collapsed",
        key="api_key_input"
    )

    if api_key_input:
        st.markdown("""
        <div style="display:flex; align-items:center; gap:6px; color:#4ade80; font-size:0.82rem; margin-top:0.5rem;">
            ✅ APIキーが設定されました
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div style="display:flex; align-items:center; gap:6px; color:#f87171; font-size:0.82rem; margin-top:0.5rem;">
            ⚠️ APIキーを入力してください
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<hr style='border-color:#1e2230; margin:1.5rem 0;'>", unsafe_allow_html=True)
    st.markdown("""
    <div style="font-size:0.75rem; color:#4b5268; line-height:1.7;">
        APIキーは <a href="https://aistudio.google.com/apikey" target="_blank" style="color:#7eb8f7;">Google AI Studio</a> で取得できます。<br><br>
        キーはブラウザのセッション内のみで使用され、保存されません。
    </div>
    """, unsafe_allow_html=True)

GEMINI_API_KEY = api_key_input


# ── Helpers ──────────────────────────────────────────────────

def transcribe_audio(file_bytes: bytes, filename: str) -> str:
    client = genai.Client(api_key=GEMINI_API_KEY)

    with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as tmp:
        tmp.write(file_bytes)
        tmp_path = tmp.name

    try:
        with open(tmp_path, "rb") as f:
            uploaded_file = client.files.upload(
                file=f,
                config=types.UploadFileConfig(
                    display_name=filename,
                    mime_type="audio/mpeg"
                )
            )

        # Wait for processing
        while uploaded_file.state.name == "PROCESSING":
            time.sleep(4)
            uploaded_file = client.files.get(name=uploaded_file.name)

        if uploaded_file.state.name == "FAILED":
            raise ValueError("ファイルの処理に失敗しました。")

        prompt = """音声ファイル全体を正確に文字起こしてください。
- すべての発言を含める
- 適切な句読点を付ける
- 読みやすい段落形式でフォーマットする
- 複数の話者がいる場合は「Speaker 1:」「Speaker 2:」のようにラベルを付ける
- 要約せず、完全な逐語的文字起こしを提供する"""

        response = client.models.generate_content(
            model="gemini-2.0-flash",
            contents=[
                prompt,
                types.Part.from_uri(
                    file_uri=uploaded_file.uri,
                    mime_type=uploaded_file.mime_type
                )
            ]
        )

        client.files.delete(name=uploaded_file.name)
        return response.text

    finally:
        os.unlink(tmp_path)


def score_transcript(transcript: str) -> str:
    si_text = """あなたはコミュニケーション効果の評価者です。

あなたの役割は、ユーザーの入力を要約することではなく、分析・評価し、スコアを付けることです。

以下の5つのカテゴリで評価してください：
1. 論理的構造
2. 明瞭さ・簡潔さ
3. 説得力
4. 具体性・解像度
5. トーン・対象適合性
各カテゴリについて：
1〜5のスコアを付ける
1 = 非常に弱い
3 = 標準的／許容範囲
5 = 非常に優れている
以下を必ず示してください：
・スコア
・短い評価理由
・具体的で建設的な改善アドバイス
---
出力構造（必ずこの順序で出力）
総合スコア（1〜5）
コミュニケーション全体の質を総合的に評価した単一のスコア。
---
詳細スコア
各カテゴリごとに：
カテゴリ名 — スコア（X/5）
短い評価理由
実践的で具体的な改善提案
---
評価詳細
回答内容について簡潔な要約を記載：
・主張／コアメッセージ
・良い点（強み）
・課題点（弱み・不足）
・最優先の改善提案
---
重要ルール
冒頭で要約しない
必ずスコアから開始する
要約は「評価詳細」にのみ含める
明示的に依頼されない限り全文を書き直さない
改善提案は具体的・実用的・行動可能であること
評価者として中立・客観的・専門的なトーンを維持する
不必要に冗長にならない"""

    # Use Gemini API directly with system instruction for scoring
    client = genai.Client(api_key=GEMINI_API_KEY)

    response = client.models.generate_content(
        model="gemini-2.0-flash",
        contents=[types.Content(
            role="user",
            parts=[types.Part.from_text(text=transcript)]
        )],
        config=types.GenerateContentConfig(
            temperature=1,
            top_p=1,
            max_output_tokens=8000,
            system_instruction=[types.Part.from_text(text=si_text)],
        )
    )

    return response.text


# ── UI Layout ────────────────────────────────────────────────
col_left, col_right = st.columns([1, 1.6], gap="large")

with col_left:
    st.markdown('<span class="section-title">入力</span>', unsafe_allow_html=True)

    uploaded = st.file_uploader(
        "音声ファイルをアップロード（MP3）",
        type=["mp3", "wav", "flac", "m4a"],
        label_visibility="collapsed"
    )

    if uploaded:
        st.markdown(f"""
        <div class="card" style="padding:1rem;">
            <div style="font-size:0.8rem; color:#6b7280; margin-bottom:4px;">ファイル名</div>
            <div style="font-size:0.95rem; color:#c9cdd6;">{uploaded.name}</div>
            <div style="font-size:0.8rem; color:#6b7280; margin-top:8px;">サイズ</div>
            <div style="font-size:0.95rem; color:#c9cdd6;">{uploaded.size / (1024*1024):.1f} MB</div>
        </div>
        """, unsafe_allow_html=True)

        st.audio(uploaded)

        if not GEMINI_API_KEY:
            st.warning("⚠️ サイドバーにAPIキーを入力してください")
            run_btn = False
        else:
            run_btn = st.button("🚀 文字起こし＆スコアリング開始")
    else:
        st.markdown("""
        <div class="card" style="text-align:center; padding:2.5rem 1rem; color:#4b5268;">
            <div style="font-size:2rem;">🎵</div>
            <div style="font-size:0.85rem; margin-top:0.5rem;">MP3ファイルをドロップ、または選択</div>
        </div>
        """, unsafe_allow_html=True)
        run_btn = False


with col_right:
    st.markdown('<span class="section-title">結果</span>', unsafe_allow_html=True)

    if uploaded and run_btn:
        file_bytes = uploaded.read()

        # ── Step 1: Transcribe ────────────────────────────
        with st.spinner("🎙️ 文字起こし中..."):
            try:
                transcript = transcribe_audio(file_bytes, uploaded.name)
                st.session_state["transcript"] = transcript
                st.session_state["filename"]   = uploaded.name
            except Exception as e:
                st.error(f"文字起こしエラー: {e}")
                st.stop()

        # ── Step 2: Score ─────────────────────────────────
        with st.spinner("📊 スコアリング中..."):
            try:
                score_result = score_transcript(transcript)
                st.session_state["score_result"] = score_result
            except Exception as e:
                st.error(f"スコアリングエラー: {e}")
                st.stop()

    # ── Display results if available ──────────────────────
    if "transcript" in st.session_state and "score_result" in st.session_state:
        transcript   = st.session_state["transcript"]
        score_result = st.session_state["score_result"]

        tab1, tab2 = st.tabs(["📊 スコア", "📝 文字起こし"])

        with tab1:
            import re
            score_match = re.search(r'総合スコア[^\d]*([1-5](?:\.\d)?)', score_result)
            if not score_match:
                score_match = re.search(r'(?:^|\n)\s*([1-5](?:\.\d)?)\s*(?:/\s*5)?', score_result)
            overall_score = score_match.group(1) if score_match else "—"

            st.markdown(f"""
            <div class="card">
                <div class="score-label">総合スコア</div>
                <div class="score-badge">{overall_score}</div>
                <div class="score-label" style="margin-top:0.3rem;">/ 5</div>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("**詳細評価**")
            st.markdown(score_result)

            st.download_button(
                label="⬇️ スコアレポートをダウンロード (.txt)",
                data=score_result,
                file_name=f"score_{st.session_state.get('filename','audio')}.txt",
                mime="text/plain"
            )

        with tab2:
            st.markdown(f'<div class="transcript-box">{transcript}</div>', unsafe_allow_html=True)

            col_dl1, col_dl2 = st.columns(2)
            with col_dl1:
                st.download_button(
                    label="⬇️ TXTでダウンロード",
                    data=transcript,
                    file_name=f"transcript_{st.session_state.get('filename','audio')}.txt",
                    mime="text/plain"
                )
            with col_dl2:
                st.download_button(
                    label="⬇️ MDでダウンロード",
                    data=f"# 文字起こし\n\n{transcript}",
                    file_name=f"transcript_{st.session_state.get('filename','audio')}.md",
                    mime="text/markdown"
                )
    else:
        st.markdown("""
        <div class="card" style="text-align:center; padding:3rem 1rem; color:#4b5268;">
            <div style="font-size:2rem;">📋</div>
            <div style="font-size:0.85rem; margin-top:0.5rem;">音声ファイルをアップロードして開始してください</div>
        </div>
        """, unsafe_allow_html=True)


# ── Footer ───────────────────────────────────────────────────
st.markdown("""
<hr style="border-color:#1e2230; margin-top:3rem;">
<div style="text-align:center; color:#4b5268; font-size:0.75rem; padding-bottom:1rem;">
    Powered by Google Gemini API
</div>
""", unsafe_allow_html=True)
