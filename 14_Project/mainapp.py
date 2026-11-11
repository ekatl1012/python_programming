import streamlit as st
import jo_un_api
import jo_un_db
import pandas as pd

st.set_page_config(page_title="소소한 참견", page_icon="📰")
st.title("소소한 참견 📰")

jo_un_db.init_db()

if "current_advice" not in st.session_state:
    st.session_state.current_advice = ""

if st.button("🎲 새로운 조언 받기"):
    advice = jo_un_api.get_joun()
    if advice:
        st.session_state.current_advice = advice
    else:
        st.warning("조언을 가져오지 못했습니다. 다시 시도해주세요.")

if st.session_state.current_advice:
    st.info(f"💡 {st.session_state.current_advice}")
    if st.button("💾 이 조언 저장하기"):
        jo_un_db.save_joun(st.session_state.current_advice)
        st.success("보관함에 저장되었습니다.")

st.divider()

st.subheader("🗃️ 저장된 조언 보관함")
saved_rows = jo_un_db.load_joun()

if saved_rows:
    for idx, item in enumerate(saved_rows, 1):
        st.write(f"**{idx}.** {item}")
else:
    st.caption("아직 저장된 조언이 없습니다.")


try:
    COLUMNS = ["ID", "TITLE", "AUTHOR", "TAG", "LIKES"]

    api_data = jo_un_api.get_rest_api_data()

    if api_data:
        st.divider()
        df = pd.DataFrame(api_data)
        
        df.columns = [str(col).upper() for col in df.columns]
        existing_cols = [col for col in COLUMNS if col in df.columns]
        
        st.dataframe(df[existing_cols], hide_index=True, use_container_width=True)
    else:
        st.info("API 데이터를 가져오지 못했습니다.")

except Exception as e:
    st.error("데이터를 처리하는 중 문제가 발생했습니다.")
    print(f"에러 메시지: {e}")