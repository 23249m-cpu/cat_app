import streamlit as st
import pandas as pd
import gspread
from oauth2client.service_account import ServiceAccountCredentials
from datetime import datetime

# Google Sheets 認証
scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
creds = ServiceAccountCredentials.from_json_keyfile_name("your_credentials.json", scope)
client = gspread.authorize(creds)

# スプレッドシートを開く
sheet = client.open("猫ワクチン管理").sheet1

# データ読み込み
data = pd.DataFrame(sheet.get_all_records())

st.title("🐱 猫のワクチン管理アプリ")

# -------------------------------
# 🐾 新規追加フォーム
# -------------------------------
st.subheader("新しい猫の情報を追加")

with st.form("add_form"):
    col1, col2 = st.columns(2)
    foster_home = col1.text_input("預かり宅")
    cat_name = col2.text_input("猫の名前")
    gender = col1.selectbox("性別", ["オス", "メス"])
    rescue_date = col2.date_input("保護日")
    birthday = col1.date_input("誕生日")
    neutered = col2.selectbox("避妊/去勢", ["済", "未"])
    virus_check = col1.selectbox("ウイルスチェック", ["済", "未"])

    st.markdown("### ワクチン接種記録（1〜6回）")
    vaccine_inputs = []
    for i in range(1, 7):
        option = st.selectbox(f"{i}回目", ["未記入", "スキップ", "日付を選択"], key=f"vaccine_{i}")
        if option == "日付を選択":
            date = st.date_input(f"{i}回目の日付", key=f"vaccine_date_{i}")
            vaccine_inputs.append(date.strftime("%Y-%m-%d"))
        elif option == "スキップ":
            vaccine_inputs.append("スキップ")
        else:
            vaccine_inputs.append("")

    submitted = st.form_submit_button("追加する")
    if submitted:
        # 列順に合わせて構成（F列は空欄、I〜K, M, N, P, Q, S, T, V, W, Y, Z も空欄）
        new_row = [
            foster_home, cat_name, gender, rescue_date.strftime("%Y-%m-%d"),
            birthday.strftime("%Y-%m-%d"), "",  # F列（週齢）空欄
            neutered, virus_check
        ] + [""] * 3 + vaccine_inputs[0:1] + [""] * 2 + vaccine_inputs[1:2] + [""] * 2 + vaccine_inputs[2:3] + [""] * 2 + vaccine_inputs[3:4] + [""] * 2 + vaccine_inputs[4:5] + [""] * 2 + vaccine_inputs[5:6]

        sheet.append_row(new_row)
        st.success("新しい猫の情報を追加しました！")

# -------------------------------
# ✏️ 既存データの編集（指定列のみ）
# -------------------------------
st.subheader("既存データの編集")

for i, row in data.iterrows():
    with st.expander(f"{row['猫の名前']} の編集"):
        col1, col2 = st.columns(2)
        foster_home = col1.text_input("預かり宅", value=row["預かり宅"], key=f"edit_foster_{i}")
        cat_name = col2.text_input("猫の名前", value=row["猫の名前"], key=f"edit_name_{i}")
        gender = col1.selectbox("性別", ["オス", "メス"], index=["オス", "メス"].index(row["性別"]), key=f"edit_gender_{i}")
        rescue_date = col2.date_input("保護日", value=pd.to_datetime(row["保護日"]), key=f"edit_rescue_{i}")
        birthday = col1.date_input("誕生日", value=pd.to_datetime(row["誕生日"]), key=f"edit_birth_{i}")
        neutered = col2.selectbox("避妊/去勢", ["済", "未"], index=["済", "未"].index(row["避妊/去勢"]), key=f"edit_neuter_{i}")
        virus_check = col1.selectbox("ウイルスチェック", ["済", "未"], index=["済", "未"].index(row["ウイルスチェック"]), key=f"edit_virus_{i}")

        st.markdown("### ワクチン接種記録（1〜6回）")
        vaccine_updates = []
        for j in range(1, 7):
            current = row.get(f"{j}回目", "")
            option = st.selectbox(f"{j}回目", ["未記入", "スキップ", "日付を選択"], key=f"edit_vaccine_{i}_{j}")
            if option == "日付を選択":
                date = st.date_input(f"{j}回目の日付", value=pd.to_datetime(current) if current not in ["", "スキップ"] else datetime.today(), key=f"edit_date_{i}_{j}")
                vaccine_updates.append(date.strftime("%Y-%m-%d"))
            elif option == "スキップ":
                vaccine_updates.append("スキップ")
            else:
                vaccine_updates.append(current)

        if st.button("更新", key=f"update_{i}"):
            # 指定列だけを個別に更新（A, B, C, D, E, G, H, L, O, R, U, X, AA）
            sheet.update_cell(i+2, 1, foster_home)
            sheet.update_cell(i+2, 2, cat_name)
            sheet.update_cell(i+2, 3, gender)
            sheet.update_cell(i+2, 4, rescue_date.strftime("%Y-%m-%d"))
            sheet.update_cell(i+2, 5, birthday.strftime("%Y-%m-%d"))
            sheet.update_cell(i+2, 7, neutered)
            sheet.update_cell(i+2, 8, virus_check)
            sheet.update_cell(i+2, 12, vaccine_updates[0])  # L列
            sheet.update_cell(i+2, 15, vaccine_updates[1])  # O列
            sheet.update_cell(i+2, 18, vaccine_updates[2])  # R列
            sheet.update_cell(i+2, 21, vaccine_updates[3])  # U列
            sheet.update_cell(i+2, 24, vaccine_updates[4])  # X列
            sheet.update_cell(i+2, 27, vaccine_updates[5])  # AA列

            st.success(f"{cat_name} の情報を更新しました！")
