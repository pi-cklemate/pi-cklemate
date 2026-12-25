

import streamlit as st

st.set_page_config(

    page_title="ぴっくるメイト",

    page_icon="🏓",

    layout="centered"

)

st.markdown("""

<style>

.stApp {

    background-color: #123D32;

    color: #F5F1E6;

}

h1, h2, h3, p, label {

    color: #F5F1E6 !important;

}

div.stButton > button {

    background: #D9C99A;

    color: #123D32;

    border-radius: 12px;

    border: none;

    font-weight: bold;

    width: 100%;

    padding: 12px;

}

.card {

    background: #F5F1E6;

    color: #123D32;

    padding: 20px;

    border-radius: 16px;

    margin: 12px 0;

}

</style>

""", unsafe_allow_html=True)

st.markdown("<h1 style='text-align:center'>🏓 PICKLE MATE</h1>", unsafe_allow_html=True)

st.markdown("<p style='text-align:center'>KURUME PICKLEBALL COMMUNITY</p>", unsafe_allow_html=True)

st.markdown("<h3 style='text-align:center'>PLAY TOGETHER. HAVE FUN.</h3>", unsafe_allow_html=True)

st.divider()

st.markdown("## 🌿 ぴっくるメイトへようこそ")

st.write("久留米で一緒にピックルボールを楽しむ仲間を募集しています！")

st.write("経験者・中級者歓迎。初めての方もお気軽にどうぞ。")

st.markdown("""

<div class="card">

<h3 style="color:#123D32 !important">📍 活動場所</h3>

<p style="color:#123D32 !important">久留米市北野体育館</p>

<h3 style="color:#123D32 !important">👥 募集人数</h3>

<p style="color:#123D32 !important">各回10〜15名程度</p>

</div>

""", unsafe_allow_html=True)

st.markdown("## 🏓 参加申し込み")

with st.form("entry_form"):

    name = st.text_input("お名前")

    level = st.selectbox(

        "ピックルボール経験",

        ["初心者", "初級者", "中級者", "上級者"]

    )

    date = st.text_input("参加希望日（例：1月10日）")

    count = st.selectbox("参加人数", [1, 2, 3, 4])

    comment = st.text_area("メッセージ（任意）")

    submitted = st.form_submit_button("参加を申し込む")

    if submitted:

        if name and date:

            st.success("お申し込みありがとうございます！")

            st.info("現在はデモ版です。正式な受付機能は次の段階で設定します。")

        else:

            st.warning("お名前と参加希望日を入力してください。")

st.divider()

st.markdown(

    "<p style='text-align:center'>PICKLE MATE © KURUME</p>",

    unsafe_allow_html=True

)
