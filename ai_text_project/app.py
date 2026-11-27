import streamlit as st

import recipe_ai
import recipe_db

try:
    st.set_page_config(page_title="냉장고 레시피 추천 앱", page_icon="🍳")
    st.title("냉장고 재료 기반 레시피 추천 앱")

    # DB 초기화
    if "init_db" not in st.session_state:
        st.session_state.init_db = True
        recipe_db.init_db()

    st.header("1. 냉장고 재료 입력 및 AI 추천")

    fridge_input = st.text_input(
        "냉장고에 있는 재료를 입력하세요",
        placeholder="예) 계란, 김치, 밥, 대파",
    )

    if st.button("레시피 추천받기"):
        cleaned_ingredients = fridge_input.strip()
        if not cleaned_ingredients:
            st.warning("냉장고 재료를 입력해 주세요.")
        else:
            st.session_state.fridge_query = cleaned_ingredients

            with st.spinner("저장된 레시피를 읽고 추천하는 중..."):
                recs, used_db = recipe_ai.recommend_recipes(cleaned_ingredients, top_k=3)
                st.session_state.recommendations = recs
                st.session_state.used_db = used_db

            if not used_db:
                st.info("DB에 저장된 레시피가 없어 기본 샘플 레시피 기준으로 추천했습니다.")

    if "recommendations" in st.session_state and st.session_state.recommendations:
        st.subheader(f"추천 결과 (입력 재료: {st.session_state.fridge_query})")
        for idx, rec in enumerate(st.session_state.recommendations, start=1):
            source_tag = "저장 레시피" if rec.get("from_db") else "기본 샘플"
            title_text = f"{idx}. {rec['title']} [{rec['category']} · {source_tag}] — 매칭도 {rec['score']:.0%}"
            with st.expander(title_text, expanded=(idx == 1)):
                st.write(f"**필요 재료:** {rec['ingredients']}")
                st.write("**만드는 법:**")
                st.text(rec["steps"])

    st.divider()

    st.header("2. 레시피 저장")

    with st.form("recipe_form", clear_on_submit=True):
        title = st.text_input("레시피 이름", placeholder="예) 김치참치덮밥")
        ingredients = st.text_input("주요 재료", placeholder="예) 밥, 김치, 참치캔, 대파")
        category = st.selectbox("분류", ["밥/덮밥", "면/볶음", "반찬/찌개", "간단요리"])
        steps = st.text_area("조리 방법", placeholder="예) 1. 재료를 손질합니다.\n2. 팬에 볶아 완성합니다.")
        submitted = st.form_submit_button("저장")

    if submitted:
        clean_title = title.strip()
        clean_ingredients = ingredients.strip()
        clean_steps = steps.strip()

        if not clean_title or not clean_ingredients or not clean_steps:
            st.warning("레시피 이름, 주요 재료, 조리 방법을 모두 입력해 주세요.")
        else:
            recipe_db.save_recipe(clean_title, clean_ingredients, category, clean_steps)
            st.success(f"'{clean_title}' 레시피를 DB에 저장했습니다.")

except Exception as e:
    st.error(f"실행 중 오류가 발생했습니다: {e}")
    st.exception(e)
    print(f"에러 메시지: {e}")