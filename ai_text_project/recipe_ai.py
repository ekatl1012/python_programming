
import numpy as np
import streamlit as st
import torch
from transformers import AutoModel, AutoTokenizer

import recipe_db

MODEL_NAME = "jhgan/ko-sroberta-multitask"

DEFAULT_RECIPES = [
    {
        "title": "계란 김치볶음밥",
        "ingredients": "밥, 김치, 계란, 대파, 식용유, 참기름",
        "category": "밥/덮밥",
        "steps": "1. 김치와 대파를 잘게 썰어요.\n2. 기름을 두르고 김치·대파를 볶은 뒤 밥을 넣고 볶아요.\n3. 계란을 넣어 볶고 참기름으로 마무리해요.",
    },
    {
        "title": "명란 아보카도 덮밥",
        "ingredients": "밥, 명란젓, 아보카도, 계란, 김가루, 참기름, 통깨",
        "category": "밥/덮밥",
        "steps": "1. 아보카도는 슬라이스하고 명란젓은 껍질을 발라 준비해요.\n2. 따뜻한 밥 위에 아보카도, 명란젓, 계란 노른자나 프라이를 올려요.\n3. 참기름, 통깨, 김가루를 곁들여 비벼 먹어요.",
    },
    {
        "title": "연어 아보카도 밥",
        "ingredients": "밥, 연어, 아보카도, 간장, 와사비, 양파, 참기름",
        "category": "밥/덮밥",
        "steps": "1. 연어와 아보카도를 한입 크기로 썰고 양파는 얇게 채 썰어요.\n2. 밥 위에 연어, 아보카도, 양파를 차례로 올려요.\n3. 간장과 와사비, 참기름을 살짝 뿌려 먹어요.",
    },
    {
        "title": "참치마요 덮밥",
        "ingredients": "밥, 참치캔, 마요네즈, 계란, 간장, 김가루",
        "category": "밥/덮밥",
        "steps": "1. 따뜻한 밥 위에 계란프라이나 스크램블을 올려요.\n2. 기름 뺀 참치에 마요네즈와 간장 약간을 섞어 올려요.\n3. 김가루를 뿌려 비벼 먹어요.",
    },
    {
        "title": "스팸 계란덮밥",
        "ingredients": "밥, 스팸, 계란, 양파, 대파, 간장, 설탕",
        "category": "밥/덮밥",
        "steps": "1. 스팸, 양파, 대파를 잘게 썰어 팬에 볶아요.\n2. 간장·설탕·물을 살짝 넣어 졸인 뒤 풀어둔 계란을 부어요.\n3. 계란이 반숙으로 익으면 밥 위에 올려요.",
    },
    {
        "title": "소고기 버섯 덮밥",
        "ingredients": "밥, 소고기, 양송이버섯 또는 표고버섯, 양파, 간장, 설탕, 참기름",
        "category": "밥/덮밥",
        "steps": "1. 소고기와 버섯, 양파를 한입 크기로 썰어요.\n2. 팬에 양파와 버섯을 먼저 볶다 소고기를 넣고 익혀요.\n3. 간장과 설탕으로 간을 맞춘 뒤 밥 위에 올려요.",
    },
    {
        "title": "닭가슴살 깻잎 볶음밥",
        "ingredients": "밥, 닭가슴살, 깻잎, 계란, 간장, 참기름",
        "category": "밥/덮밥",
        "steps": "1. 닭가슴살은 잘게 썰어 익히고 깻잎은 채 썰어요.\n2. 팬에 계란과 밥, 닭가슴살을 함께 볶다가 간장으로 간해요.\n3. 불을 끄고 깻잎과 참기름을 넣어 섞어요.",
    },
    {
        "title": "베이컨 김치 치즈덮밥",
        "ingredients": "밥, 베이컨, 김치, 모짜렐라치즈 또는 슬라이스치즈, 대파",
        "category": "밥/덮밥",
        "steps": "1. 베이컨과 김치, 대파를 잘게 썰어 팬에 볶아요.\n2. 밥을 넣고 볶은 뒤 위에 치즈를 올려 뚜껑을 덮어 녹여요.",
    },
    {
        "title": "간장계란밥(에그간장밥)",
        "ingredients": "밥, 계란, 간장, 참기름, 깨소금, 대파",
        "category": "밥/덮밥",
        "steps": "1. 따뜻한 밥 위에 계란프라이를 올려요.\n2. 간장과 참기름을 두르고 깨소금이나 송송 썬 대파를 올려 비벼 먹어요.",
    },
    {
        "title": "새우 계란 볶음밥",
        "ingredients": "밥, 칵테일새우 또는 새우, 계란, 대파, 당근, 소금, 후추",
        "category": "밥/덮밥",
        "steps": "1. 새우와 당근, 대파를 잘게 썰어요.\n2. 대파 향을 내며 새우와 당근을 볶다가 계란과 밥을 넣어 볶아요.\n3. 소금과 후추로 간을 맞춰요.",
    },
    {
        "title": "연어알/명란 버터간장밥",
        "ingredients": "밥, 명란젓, 버터, 간장, 계란 노른자, 김가루",
        "category": "밥/덮밥",
        "steps": "1. 뜨거운 밥에 버터 한 조각과 간장 약간을 넣어 녹여요.\n2. 명란젓과 계란 노른자, 김가루를 올려 섞어 먹어요.",
    },
    {
        "title": "제육/돼지고기 덮밥",
        "ingredients": "밥, 돼지고기, 양파, 대파, 고추장, 간장, 설탕, 다진마늘",
        "category": "밥/덮밥",
        "steps": "1. 고추장, 간장, 설탕, 다진마늘로 양념장을 만들어요.\n2. 돼지고기와 양파, 대파를 양념장에 재워 볶은 뒤 밥 위에 올려요.",
    },
    {
        "title": "참치 두부조림",
        "ingredients": "두부, 참치캔, 양파, 대파, 간장, 고춧가루, 다진마늘",
        "category": "반찬/찌개",
        "steps": "1. 두부와 채소를 썰고 팬에 두부를 깔아요.\n2. 양파, 대파, 기름 뺀 참치와 양념장을 넣고 자작하게 졸여요.",
    },
    {
        "title": "스팸 감자볶음",
        "ingredients": "감자, 스팸, 양파, 소금, 후추, 식용유",
        "category": "반찬/찌개",
        "steps": "1. 감자, 스팸, 양파를 먹기 좋게 썰어요.\n2. 감자를 먼저 볶다 스팸과 양파를 넣고 소금·후추로 간을 해요.",
    },
    {
        "title": "계란찜",
        "ingredients": "계란, 물, 새우젓 또는 소금, 대파, 참기름",
        "category": "반찬/찌개",
        "steps": "1. 계란을 풀고 물과 간을 맞춘 뒤 체에 한 번 걸러요.\n2. 뚝배기나 내열용기에 붓고 약불에서 뚜껑을 덮어 익혀요.\n3. 다진 대파와 참기름을 올려 마무리해요.",
    },
    {
        "title": "두부 계란부침",
        "ingredients": "두부, 계란, 소금, 후추, 식용유, 간장",
        "category": "반찬/찌개",
        "steps": "1. 두부는 물기를 빼고 얇게 썰어 소금·후추 간을 해요.\n2. 계란물에 두부를 적셔 달군 팬에 앞뒤로 노릇하게 부쳐요.\n3. 양념간장을 곁들여 먹어요.",
    },
    {
        "title": "참치김치찌개",
        "ingredients": "김치, 참치캔, 두부, 대파, 고춧가루, 다진마늘, 물",
        "category": "반찬/찌개",
        "steps": "1. 냄비에 김치와 참치 기름을 넣고 달달 볶아요.\n2. 물과 다진마늘, 고춧가루를 넣고 끓이다 두부와 대파를 넣어요.",
    },
    {
        "title": "애호박 계란볶음",
        "ingredients": "애호박, 계란, 양파, 새우젓 또는 소금, 다진마늘, 참기름",
        "category": "반찬/찌개",
        "steps": "1. 애호박과 양파를 반달 모양으로 썰어요.\n2. 팬에 애호박과 양파, 다진마늘을 볶다 풀어둔 계란을 둘러 익혀요.\n3. 새우젓이나 소금으로 간하고 참기름을 살짝 뿌려요.",
    },
    {
        "title": "어묵 감자조림",
        "ingredients": "어묵, 감자, 양파, 간장, 설탕 또는 올리고당, 다진마늘, 물",
        "category": "반찬/찌개",
        "steps": "1. 감자와 어묵, 양파를 한입 크기로 썰어요.\n2. 감자를 먼저 볶다 물과 간장, 설탕을 넣고 끓여요.\n3. 감자가 익으면 어묵과 양파를 넣고 국물이 줄어들 때까지 졸여요.",
    },
    {
        "title": "소고기 미역국",
        "ingredients": "소고기, 건미역, 국간장, 다진마늘, 참기름, 물",
        "category": "반찬/찌개",
        "steps": "1. 불린 미역과 소고기를 참기름에 함께 볶아요.\n2. 물을 붓고 끓이다 국간장과 다진마늘로 간을 맞춰 푹 끓여요.",
    },
    {
        "title": "된장찌개",
        "ingredients": "된장, 두부, 애호박, 양파, 대파, 청양고추 또는 고춧가루, 물",
        "category": "반찬/찌개",
        "steps": "1. 물에 된장을 풀고 두부, 애호박, 양파를 넣어 끓여요.\n2. 한소끔 끓으면 대파와 고추(또는 고춧가루)를 넣어 마무리해요.",
    },
    {
        "title": "시금치/콩나물 무침",
        "ingredients": "시금치 또는 콩나물, 국간장 또는 소금, 다진마늘, 참기름, 깨소금",
        "category": "반찬/찌개",
        "steps": "1. 시금치나 콩나물을 끓는 물에 데쳐 찬물에 헹군 뒤 물기를 꼭 짜요.\n2. 국간장(또는 소금), 다진마늘, 참기름, 깨소금을 넣고 조물조물 무쳐요.",
    },
    {
        "title": "오이무침",
        "ingredients": "오이, 양파, 고춧가루, 식초, 설탕 또는 올리고당, 간장, 통깨",
        "category": "반찬/찌개",
        "steps": "1. 오이와 양파를 얇게 썰어 소금에 살짝 절였다 물기를 빼요.\n2. 고춧가루, 식초, 설탕, 간장, 통깨를 넣고 새콤달콤하게 무쳐요.",
    },
    {
        "title": "어묵볶음",
        "ingredients": "어묵, 양파, 대파, 간장, 설탕 또는 올리고당, 다진마늘, 참기름",
        "category": "반찬/찌개",
        "steps": "1. 어묵과 양파, 대파를 먹기 좋은 크기로 썰어요.\n2. 팬에 기름을 두르고 다진마늘과 양파, 어묵을 볶아요.\n3. 간장과 단맛 양념을 넣고 볶다 참기름으로 마무리해요.",
    },
    {
        "title": "간장계란볶음면",
        "ingredients": "라면사리 또는 국수, 계란, 대파, 간장, 설탕, 참기름",
        "category": "면/볶음",
        "steps": "1. 면을 삶아 물기를 빼고 대파를 송송 썰어요.\n2. 팬에 대파 향을 내며 볶다가 계란 스크램블을 만들어요.\n3. 면과 간장·설탕·참기름을 넣고 빠르게 볶아내요.",
    },
    {
        "title": "토마토 계란볶음",
        "ingredients": "토마토, 계란, 대파, 소금, 후추, 굴소스 또는 케첩",
        "category": "면/볶음",
        "steps": "1. 토마토는 한입 크기로 썰고 계란은 소금을 약간 넣어 풀어요.\n2. 계란을 먼저 스크램블해 덜어낸 뒤 토마토와 대파를 볶아요.\n3. 계란을 다시 넣고 소금·후추·굴소스(또는 케첩)로 간해요.",
    },
    {
        "title": "명란 마요 파스타/면",
        "ingredients": "파스타면 또는 소면, 명란젓, 마요네즈, 올리브오일, 김가루",
        "category": "면/볶음",
        "steps": "1. 면을 삶아 건진 뒤 올리브오일과 마요네즈를 섞어 버무려요.\n2. 껍질을 발라낸 명란젓을 넣고 고루 섞어요.\n3. 그릇에 담고 김가루를 뿌려 완성해요.",
    },
    {
        "title": "베이컨 크림/마요 볶음면",
        "ingredients": "파스타면 또는 우동면, 베이컨, 양파, 버섯, 우유 또는 마요네즈, 후추",
        "category": "면/볶음",
        "steps": "1. 베이컨과 양파, 버섯을 썰어 팬에 볶아요.\n2. 삶은 면과 우유(또는 마요네즈)를 넣고 자작하게 볶다가 후추로 간해요.",
    },
    {
        "title": "양배추 계란볶음",
        "ingredients": "양배추, 계란, 간장 또는 굴소스, 식용유, 참기름",
        "category": "면/볶음",
        "steps": "1. 양배추를 먹기 좋게 썰고 계란은 스크램블해 둬요.\n2. 양배추를 센 불에 빠르게 볶다가 계란과 간장(또는 굴소스)을 넣어요.\n3. 참기름을 둘러 마무리해요.",
    },
    {
        "title": "간장비빔국수/소면",
        "ingredients": "소면, 오이 또는 양배추, 계란, 간장, 참기름, 설탕, 깨소금",
        "category": "면/볶음",
        "steps": "1. 소면을 삶아 찬물에 헹군 뒤 물기를 빼요.\n2. 간장, 참기름, 설탕, 깨소금을 섞은 양념장에 면을 비벼요.\n3. 채 썬 채소와 삶은 계란을 올려 먹어요.",
    },
    {
        "title": "김치볶음우동/면",
        "ingredients": "우동면 또는 라면사리, 김치, 대파, 간장, 설탕, 참기름",
        "category": "면/볶음",
        "steps": "1. 김치와 대파를 썰어 팬에 볶아요.\n2. 면과 간장, 설탕을 넣고 함께 볶다가 참기름을 둘러요.",
    },
    {
        "title": "버섯 들기름 볶음면",
        "ingredients": "소면 또는 파스타면, 표고버섯 또는 느타리버섯, 들기름, 간장, 김가루",
        "category": "면/볶음",
        "steps": "1. 버섯을 찢거나 썰어 들기름에 볶아 간장으로 간해요.\n2. 삶은 면을 넣고 들기름과 함께 볶은 뒤 김가루를 올려요.",
    },
    {
        "title": "새우 알리오올리오/오일파스타",
        "ingredients": "파스타면, 새우, 마늘, 올리브오일, 소금, 후추, 페퍼론치노 또는 고춧가루",
        "category": "면/볶음",
        "steps": "1. 파스타면을 삶고 마늘은 편 썰어요.\n2. 올리브오일에 마늘과 새우를 볶다가 면과 면수를 조금 넣어 유화시켜요.\n3. 소금과 후추로 간을 맞춰요.",
    },
    {
        "title": "불닭/매콤 크림 볶음면",
        "ingredients": "볶음면 또는 라면, 우유, 모짜렐라치즈 또는 슬라이스치즈, 소시지 또는 베이컨",
        "category": "면/볶음",
        "steps": "1. 면을 익힌 뒤 우유와 소스를 넣고 자작하게 졸여요.\n2. 소시지나 베이컨을 넣고 치즈를 올려 녹여 먹어요.",
    },
    {
        "title": "치즈 계란토스트",
        "ingredients": "식빵, 계란, 슬라이스치즈, 양배추, 버터 또는 식용유, 케첩",
        "category": "간단요리",
        "steps": "1. 식빵을 노릇하게 굽고 계란과 채 썬 양배추를 부쳐요.\n2. 식빵 위에 계란부침과 치즈를 올리고 케첩을 살짝 뿌려요.\n3. 남은 식빵을 덮어 반으로 잘라 먹어요.",
    },
    {
        "title": "연어 크래커/샌드 핑거푸드",
        "ingredients": "연어, 크림치즈 또는 아보카도, 식빵 또는 크래커, 레몬즙, 후추",
        "category": "간단요리",
        "steps": "1. 식빵이나 크래커 위에 크림치즈나 으깬 아보카도를 발라요.\n2. 연어를 올리고 후추와 레몬즙(있다면)을 살짝 뿌려요.",
    },
    {
        "title": "치즈 감자전",
        "ingredients": "감자, 모짜렐라치즈 또는 슬라이스치즈, 소금, 식용유",
        "category": "간단요리",
        "steps": "1. 감자를 강판에 갈거나 잘게 다져 물기를 살짝 빼고 소금 간을 해요.\n2. 팬에 감자반죽을 얇게 펴고 치즈를 올린 뒤 반죽을 조금 더 덮어요.\n3. 앞뒤로 노릇하고 바삭하게 구워내요.",
    },
    {
        "title": "간장버터 떡볶이/구이",
        "ingredients": "떡국떡 또는 가래떡, 버터, 간장, 설탕 또는 꿀, 김가루",
        "category": "간단요리",
        "steps": "1. 떡을 물에 살짝 불려 물기를 빼요.\n2. 팬에 버터를 녹이고 떡을 구운 뒤 간장과 설탕(또는 꿀)을 넣어 윤기 나게 볶아요.\n3. 김가루를 뿌려 먹어요.",
    },
    {
        "title": "아보카도 계란 샌드위치",
        "ingredients": "식빵, 아보카도, 계란, 마요네즈, 소금, 후추",
        "category": "간단요리",
        "steps": "1. 삶은 계란과 아보카도를 볼에 넣고 으깨요.\n2. 마요네즈, 소금, 후추를 넣어 섞은 뒤 식빵 사이에 채워 넣어요.",
    },
    {
        "title": "참치마요 크래커/주먹밥",
        "ingredients": "밥 또는 크래커, 참치캔, 마요네즈, 김가루, 단무지 또는 오이",
        "category": "간단요리",
        "steps": "1. 기름 뺀 참치에 마요네즈와 잘게 다진 단무지(또는 오이)를 섞어요.\n2. 크래커 위에 올리거나 밥과 김가루를 섞어 한입 크기로 뭉쳐요.",
    },
    {
        "title": "계란말이",
        "ingredients": "계란, 대파 또는 당근, 소금, 식용유",
        "category": "간단요리",
        "steps": "1. 계란을 풀고 잘게 다진 채소와 소금을 넣어 섞어요.\n2. 약불 팬에 계란물을 얇게 펴 바르며 돌돌 말아 익혀요.",
    },
    {
        "title": "소세지/스팸 야채볶음",
        "ingredients": "비엔나소시지 또는 스팸, 양파, 피망 또는 파프리카, 케첩, 굴소스, 식용유",
        "category": "간단요리",
        "steps": "1. 소시지와 채소를 한입 크기로 썰어요.\n2. 팬에 채소와 소시지를 볶다가 케첩과 굴소스를 살짝 넣어 윤기 나게 볶아요.",
    },
    {
        "title": "고구마 치즈구이/에어프라이어 간식",
        "ingredients": "고구마, 모짜렐라치즈, 꿀 또는 설탕, 파슬리 또는 시나몬",
        "category": "간단요리",
        "steps": "1. 고구마를 먹기 좋게 썰어 익힌 뒤 으깨거나 그대로 준비해요.\n2. 치즈와 꿀(또는 설탕)을 올리고 치즈가 노릇하게 녹을 때까지 구워요.",
    },
    {
        "title": "두부김치",
        "ingredients": "두부, 신김치, 돼지고기 또는 참치캔, 설탕, 참기름, 깨소금",
        "category": "간단요리",
        "steps": "1. 두부는 데치거나 부쳐 접시에 둘러 담아요.\n2. 김치와 고기(또는 참치)를 설탕·참기름을 넣고 볶아 두부 가운데에 올려요.",
    },
    {
        "title": "달걀프라이 김치전",
        "ingredients": "김치, 부침가루 또는 밀가루, 물, 계란, 식용유",
        "category": "간단요리",
        "steps": "1. 잘게 썬 김치에 부침가루와 물을 넣어 반죽을 만들어요.\n2. 팬에 반죽을 부치고 위에 계란을 깨뜨려 올려 앞뒤로 노릇하게 부쳐요.",
    },
    {
        "title": "스팸 김밥/꼬마김밥",
        "ingredients": "밥, 김, 스팸, 계란, 단무지, 시금치 또는 당근, 참기름",
        "category": "간단요리",
        "steps": "1. 스팸과 계란지단, 채소를 준비하고 밥에 참기름과 소금으로 간해요.\n2. 김 위에 밥과 속재료를 올려 돌돌 말고 한입 크기로 썰어요.",
    },
    {
        "title": "닭가슴살 샐러드",
        "ingredients": "닭가슴살, 양상추 또는 샐러드채소, 토마토, 계란, 올리브오일 또는 드레싱",
        "category": "간단요리",
        "steps": "1. 샐러드채소와 토마토를 씻어 먹기 좋게 썰어요.\n2. 익힌 닭가슴살과 삶은 계란을 올리고 드레싱을 뿌려요.",
    },
    {
        "title": "콘치즈 계란구이",
        "ingredients": "옥수수콘, 모짜렐라치즈, 계란, 마요네즈, 설탕, 후추",
        "category": "간단요리",
        "steps": "1. 물기를 뺀 옥수수콘에 마요네즈, 설탕 약간, 후추를 섞어요.\n2. 계란과 치즈를 더해 팬이나 내열용기에서 노릇하게 익혀요.",
    },
    {
        "title": "떡국/만두국",
        "ingredients": "떡국떡 또는 만두, 계란, 대파, 국간장, 다진마늘, 육수 또는 물",
        "category": "간단요리",
        "steps": "1. 육수(또는 물)가 끓으면 떡과 만두를 넣고 익혀요.\n2. 국간장과 다진마늘로 간을 맞춘 뒤 풀어둔 계란과 대파를 넣어 마무리해요.",
    },
    {
        "title": "바나나/사과 요거트 볼",
        "ingredients": "플레인요거트, 바나나 또는 사과, 그래놀라 또는 견과류, 꿀",
        "category": "간단요리",
        "steps": "1. 그릇에 요거트를 담고 썬 과일을 올려요.\n2. 견과류(또는 그래놀라)와 꿀을 살짝 뿌려 완성해요.",
    },
]

@st.cache_resource(show_spinner="Hugging Face 레시피 추천 모델 불러오는 중...")
def get_model_and_tokenizer():
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
    model = AutoModel.from_pretrained(MODEL_NAME)
    model.eval()
    return tokenizer, model


def _encode_texts(texts):
    tokenizer, model = get_model_and_tokenizer()
    encoded = tokenizer(
        texts,
        padding=True,
        truncation=True,
        max_length=256,
        return_tensors="pt",
    )
    with torch.no_grad():
        output = model(**encoded)
        token_embeddings = output.last_hidden_state
        attention_mask = encoded["attention_mask"].unsqueeze(-1).expand(token_embeddings.size()).float()
        summed = torch.sum(token_embeddings * attention_mask, dim=1)
        counts = torch.clamp(attention_mask.sum(dim=1), min=1e-9)
        embeddings = summed / counts
        embeddings = torch.nn.functional.normalize(embeddings, p=2, dim=1)
    return embeddings.cpu().numpy().astype(np.float32)


def _load_candidate_recipes():
    """DB에 저장된 레시피를 읽어서 추천 후보 리스트로 변환"""
    rows = recipe_db.load_recipes()
    if not rows:
        return [dict(item, from_db=False) for item in DEFAULT_RECIPES], False

    candidates = []
    for row in rows:
        candidates.append({
            "id": row[0],
            "title": row[1],
            "ingredients": row[2],
            "category": row[3],
            "steps": row[4],
            "from_db": True,
        })
    return candidates, True



def recommend_recipes(fridge_ingredients, top_k=3):
    candidates, used_db = _load_candidate_recipes()

    query_text = f"냉장고 재료: {fridge_ingredients.strip()} (간단하게 끼니를 때울 수 있는 레시피)"
    doc_texts = [
        f"요리명: {c['title']} / 재료: {c['ingredients']} / 분류: {c['category']}"
        for c in candidates
    ]

    query_vec = _encode_texts([query_text])[0].astype(np.float32)
    doc_vecs = _encode_texts(doc_texts).astype(np.float32)

    scores = np.dot(doc_vecs, query_vec)
    ranked_indices = np.argsort(scores)[::-1][:top_k]

    recommendations = []
    for idx in ranked_indices:
        raw_score = float(scores[idx])
        match_score = max(0.0, min(1.0, (raw_score + 1.0) / 2.0))
        item = dict(candidates[idx])
        item["score"] = match_score
        recommendations.append(item)

    return recommendations, used_db