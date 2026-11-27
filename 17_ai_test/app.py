# 재활용 쓰레기 분류하기 (Streamlit 웹 화면)

import os
import streamlit as st
from PIL import Image
from transformers import pipeline

# ===========================================================
#  1. 모델 불러오기
#  - ai.py 에서 파인 튜닝하고 저장한 재활용 쓰레기 분류 모델을 불러옴
# ===========================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
save_dir = os.path.join(BASE_DIR, "model")


@st.cache_resource                              # 모델을 한 번만 불러서 계속 재사용
def load_classifier():
    return pipeline("image-classification", model=save_dir)


# ===========================================================
#  2. 화면 만들기
# ===========================================================

st.title("♻️ 재활용 쓰레기 분류기")
st.write("사진을 올리면 박스 / 캔 / 유리병 / 플라스틱병 중 무엇인지 알려줘요.")

classifier = load_classifier()

uploaded = st.file_uploader("재활용 쓰레기 사진", type=["jpg", "jpeg", "png"])

if uploaded is not None:
    image = Image.open(uploaded).convert("RGB")     # 흑백, 투명 사진도 RGB 로 통일
    st.image(image, caption=uploaded.name, width=320)

    with st.spinner("분류하는 중..."):
        results = classifier(image, top_k=None)     # [{'label': '캔', 'score': 0.91}, ...] 점수 높은 순

    best = results[0]                               # 점수가 가장 높은 종류
    st.success(f"분류 결과 : **{best['label']}** ({best['score']:.0%})")

    # 종류별 확률 보여주기
    st.subheader("종류별 확률")
    for result in results:
        st.progress(result["score"], text=f"{result['label']}  {result['score']:.0%}")
