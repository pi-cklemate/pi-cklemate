
import streamlit as st
import datetime as dt
import hmac
from supabase import create_client

st.set_page_config(
    page_title="ぴっくるメイト",
    page_icon="🏓",
    layout="centered"
)

# -------------------------
# 接続設定
# -------------------------
try:
    supabase = create_client(
        st.secrets["SUPABASE_URL"],
        st.secrets["SUPABASE_KEY"]
    )
    ADMIN_PASSWORD = st.secrets["ADMIN_PASSWORD"]
except Exception:
    st.error("接続設定を確認してください。Streamlit Secretsを確認してください。")
    st.stop()

# -------------------------
# デザイン
# -------------------------
st.markdown("""
<style>
.stApp {
    background-color: #123D32;
    color: #F5F1E6;
}
h1, h2, h3, p, label, .stMarkdown {
    color: #F5F1E6;
}
div.stButton > button {
    background: #D9C99A;
    color: #123D32;
    border-radius: 12px;
    border: none;
    font-weight: bold;
    width: 100%;
}
.card {
    background: #F5F1E6;
    color: #123D32;
    padding: 18px;
    border-radius: 14px;
    margin: 10px 0;
}
</style>
""", unsafe_allow_html=True)

# -------------------------
# 共通処理
# -------------------------
def get_events():
    return (
        supabase.table("events")
        .select("*")
        .order("event_date")
        .order("start_time")
        .execute().data or []
    )

def get_count(event_id):
    rows = (
        supabase.table("registrations")
        .select("participants")
        .eq("event_id", event_id)
        .eq("status", "参加")
        .execute().data or []
    )
    return sum(int(r["participants"]) for r in rows)

def show_error(e):
    st.error("処理に失敗しました。入力内容や設定を確認してください。")
    st.caption(str(e))

# -------------------------
# ヘッダー
# -------------------------
st.markdown(
    "<h1 style='text-align:center'>🏓 PICKLE MATE</h1>",
    unsafe_allow_html=True
)
st.markdown(
    "<p style='text-align:center'>KURUME PICKLEBALL COMMUNITY</p>",
    unsafe_allow_html=True
)
st.markdown(
    "<h3 style='text-align:center'>PLAY TOGETHER. HAVE FUN.</h3>",
    unsafe_allow_html=True
)
st.divider()

st.markdown("## 🌿 ぴっくるメイトへようこそ")
st.write("久留米で一緒にピックルボールを楽しむ仲間を募集しています！")
st.write("経験者・中級者歓迎。初めての方もお気軽にどうぞ。")

st.markdown("""
<div class="card">
<h3 style="color:#123D32">📍 活動場所</h3>
<p style="color:#123D32">久留米市北野体育館</p>
<h3 style="color:#123D32">👥 募集人数</h3>
<p style="color:#123D32">各回定員15名</p>
</div>
""", unsafe_allow_html=True)

# -------------------------
# データ取得
# -------------------------
try:
    events = get_events()
except Exception as e:
    show_error(e)
    st.stop()

open_events = [e for e in events if e.get("is_open")]

# -------------------------
# 開催スケジュール
# -------------------------
st.markdown("## 📅 開催スケジュール")

if not open_events:
    st.info("現在、受付中の開催予定はありません。")
else:
    for event in open_events:
        count = get_count(event["id"])
        capacity = int(event.get("capacity") or 15)
        remaining = max(0, capacity - count)

        st.markdown(f"""
        <div class="card">
        <h3 style="color:#123D32">
        🏓 {event['event_date']}
        </h3>
        <p style="color:#123D32">
        🕒 {event.get('start_time', '')} ～ {event.get('end_time', '')}
        </p>
        <p style="color:#123D32">
        📍 {event.get('location', '久留米市北野体育館')}
        </p>
        <p style="color:#123D32">
        👥 参加人数：{count} / {capacity}名
        </p>
        <p style="color:#123D32">
        残り募集枠：{remaining}名
        </p>
        <p style="color:#123D32">
        {event.get('description') or ''}
        </p>
        </div>
        """, unsafe_allow_html=True)

        if remaining == 0:
            st.warning("満員です")

# -------------------------
# 参加申し込み
# -------------------------
st.divider()
st.markdown("## 📝 参加申し込み")

if open_events:
    event_options = {
        f"{e['event_date']}｜{e.get('start_time', '')}～{e.get('end_time', '')}": e
        for e in open_events
    }

    selected_label = st.selectbox(
        "参加する開催日",
        list(event_options.keys())
    )
    selected_event = event_options[selected_label]

    with st.form("entry_form"):
        name = st.text_input("お名前")
        level = st.selectbox(
            "ピックルボール経験",
            ["初心者", "初級者", "中級者", "上級者"]
        )
        participants = st.selectbox(
            "参加人数",
            [1, 2, 3, 4]
        )
        comment = st.text_area("メッセージ（任意）")

        submitted = st.form_submit_button("参加を申し込む")

        if submitted:
            if not name.strip():
                st.warning("お名前を入力してください。")
            else:
                try:
                    result = supabase.rpc(
                        "register_for_event",
                        {
                            "p_event_id": selected_event["id"],
                            "p_name": name.strip(),
                            "p_level": level,
                            "p_participants": participants,
                            "p_comment": comment
                        }
                    ).execute().data

                    if isinstance(result, list) and result:
                        result = result[0]

                    if result and result.get("success"):
                        st.success("お申し込みが完了しました！")
                        st.write("以下のキャンセルコードを必ず保存してください。")
                        st.code(result["cancel_token"])
                        st.warning("このコードは他の人に見せないでください。")
                    else:
                        st.error(
                            (result or {}).get(
                                "message", "申し込みできませんでした。"
                            )
                        )
                except Exception as e:
                    show_error(e)
else:
    st.info("現在、申し込み可能な開催日はありません。")

# -------------------------
# キャンセル
# -------------------------
st.divider()
st.markdown("## 🎫 参加キャンセル")

with st.form("cancel_form"):
    cancel_token = st.text_input("キャンセルコード")
    cancel_submit = st.form_submit_button("参加をキャンセルする")

    if cancel_submit:
        try:
            token = cancel_token.strip()
            if not token:
                st.warning("キャンセルコードを入力してください。")
            else:
                result = (
                    supabase.table("registrations")
                    .update({"status": "キャンセル"})
                    .eq("cancel_token", token)
                    .eq("status", "参加")
                    .execute()
                )
                if result.data:
                    st.success("キャンセルが完了しました。")
                else:
                    st.error("コードが違うか、すでにキャンセルされています。")
        except Exception as e:
            show_error(e)

# -------------------------
# 口コミ
# -------------------------
st.divider()
st.markdown("## ⭐ 口コミ・ご感想")

with st.form("review_form"):
    review_name = st.text_input("お名前（ニックネーム可）")
    rating = st.select_slider("満足度", options=[1, 2, 3, 4, 5], value=5)
    review_comment = st.text_area("ご感想")
    review_submit = st.form_submit_button("口コミを送信")

    if review_submit:
        if not review_name.strip() or not review_comment.strip():
            st.warning("お名前とご感想を入力してください。")
        else:
            try:
                supabase.table("reviews").insert({
                    "name": review_name.strip(),
                    "rating": rating,
                    "comment": review_comment.strip()
                }).execute()
                st.success("口コミを受け付けました！")
            except Exception as e:
                show_error(e)

# -------------------------
# 管理者ページ
# -------------------------
st.divider()
st.markdown("## 🔐 管理者ページ")

if "admin_logged_in" not in st.session_state:
    st.session_state.admin_logged_in = False

if not st.session_state.admin_logged_in:
    with st.form("admin_login"):
        password = st.text_input("管理者パスワード", type="password")
        login = st.form_submit_button("ログイン")

        if login:
            if hmac.compare_digest(password, ADMIN_PASSWORD):
                st.session_state.admin_logged_in = True
                st.rerun()
            else:
                st.error("パスワードが違います。")

if st.session_state.admin_logged_in:
    st.success("管理者としてログイン中")

    if st.button("ログアウト"):
        st.session_state.admin_logged_in = False
        st.rerun()

    # 開催日追加
    st.markdown("### 📅 開催日を追加")

    with st.form("add_event"):
        new_date = st.date_input("開催日", value=dt.date.today())
        new_start = st.time_input(
            "開始時間", value=dt.time(10, 0)
        )
        new_end = st.time_input(
            "終了時間", value=dt.time(12, 0)
        )
        new_location = st.text_input(
            "場所", value="久留米市北野体育館"
        )
        new_capacity = st.number_input(
            "定員", min_value=1, max_value=100, value=15
        )
        new_description = st.text_input("説明")
        add_submit = st.form_submit_button("開催日を登録")

        if add_submit:
            try:
                supabase.table("events").insert({
                    "event_date": str(new_date),
                    "start_time": new_start.strftime("%H:%M:%S"),
                    "end_time": new_end.strftime("%H:%M:%S"),
                    "location": new_location,
                    "capacity": new_capacity,
                    "description": new_description,
                    "is_open": True
                }).execute()
                st.success("開催日を登録しました。")
                st.rerun()
            except Exception as e:
                show_error(e)

    # 開催日編集・削除
    st.markdown("### 🛠️ 開催日の管理")

    if events:
        event_labels = {
            f"{e['event_date']}｜{e['id']}": e for e in events
        }
        chosen = st.selectbox(
            "編集する開催日",
            list(event_labels.keys())
        )
        target = event_labels[chosen]

        with st.form("edit_event"):
            edit_date = st.date_input(
                "開催日",
                value=dt.date.fromisoformat(str(target["event_date"])[:10])
            )
            edit_start = st.text_input(
                "開始時間", value=str(target.get("start_time") or "")
            )
            edit_end = st.text_input(
                "終了時間", value=str(target.get("end_time") or "")
            )
            edit_location = st.text_input(
                "場所", value=target.get("location") or ""
            )
            edit_capacity = st.number_input(
                "定員", min_value=1, max_value=100,
                value=int(target.get("capacity") or 15)
            )
            edit_description = st.text_input(
                "説明", value=target.get("description") or ""
            )
            edit_open = st.checkbox(
                "受付を開く", value=bool(target.get("is_open"))
            )
            edit_submit = st.form_submit_button("変更を保存")

            if edit_submit:
                try:
                    supabase.table("events").update({
                        "event_date": str(edit_date),
                        "start_time": edit_start,
                        "end_time": edit_end,
                        "location": edit_location,
                        "capacity": edit_capacity,
                        "description": edit_description,
                        "is_open": edit_open
                    }).eq("id", target["id"]).execute()
                    st.success("変更しました。")
                    st.rerun()
                except Exception as e:
                    show_error(e)

        if st.button("この開催日を削除"):
            try:
                supabase.table("events").delete().eq(
                    "id", target["id"]
                ).execute()
                st.success("開催日を削除しました。")
                st.rerun()
            except Exception as e:
                st.error("参加登録がある開催日は削除できない場合があります。")
                show_error(e)

    # 参加者管理
    st.markdown("### 👥 参加者一覧")

    if events:
        participant_event = st.selectbox(
            "参加者を確認する開催日",
            events,
            format_func=lambda e: str(e["event_date"]),
            key="participant_event"
        )

        try:
            registrations = (
                supabase.table("registrations")
                .select("*")
                .eq("event_id", participant_event["id"])
                .order("created_at")
                .execute().data or []
            )

            if registrations:
                for r in registrations:
                    st.write(
                        f"**{r['name']}**｜{r['level']}｜"
                        f"{r['participants']}名｜{r['status']}"
                    )
                    if r.get("comment"):
                        st.caption(r["comment"])

                    if r["status"] == "参加":
                        if st.button(
                            f"{r['name']}さんをキャンセル扱いにする",
                            key=f"cancel_admin_{r['id']}"
                        ):
                            supabase.table("registrations").update({
                                "status": "キャンセル"
                            }).eq("id", r["id"]).execute()
                            st.rerun()
            else:
                st.info("参加者はいません。")
        except Exception as e:
            show_error(e)

st.markdown("---")
st.markdown(
    "<p style='text-align:center'>PICKLE MATE © KURUME</p>",
    unsafe_allow_html=True
)
