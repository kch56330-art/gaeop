#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""꿀템 추천 상품 모음 페이지 빌더 → gaeop-repo/picks/"""
import html
import os
import shutil
from PIL import Image

ROOT = "/workspace"
OUT = os.path.join(ROOT, "gaeop-repo/picks")
IMG = os.path.join(OUT, "img")
os.makedirs(IMG, exist_ok=True)

# (slug, 이름, 카테고리, 할인율(정수 또는 None), 판매가, 정가(int 또는 None), 배지문구, 배송, 링크, 원본이미지)
CU = [
    ("closetbox", "아쿠아던 스틸프레임 패브릭 리빙박스 전면투명창 접이식 이불 옷 대용량 수납함, 그레이, 2개 (66L)", "생활·주방", 26, 10590, 14390, None, "무료배송",
     "https://link.coupang.com/a/jEepgX9WPQ", "work/shorts-20261221-closet/product_imgs/p1.png"),
    ("xmasball", "크리스마스 워터볼 스노우볼 산타 트리 무드등 (8.9 x 4.1 x 14.6 cm, 1개)", "겨울·패션", 69, 5690, 18900, None, "로켓배송",
     "https://link.coupang.com/a/jD8rW2Q0GG", "work/shorts-20261221-morning/coupang/1-xmasball.png"),
    ("velvetblanket", "MANTU 사계절용 밀크 벨벳 극세사 담요", "생활·주방", 68, 8500, 26730, None, "일반배송",
     "https://link.coupang.com/a/jD8tEkd4Fw", "work/shorts-20261221-morning/coupang/2-blanket.png"),
    ("acvsoda", "클룹 애사비소다 오리지널 탄산음료, 500ml, 12개", "먹거리", 68, 11200, 36000, None, "로켓배송",
     "https://link.coupang.com/a/jD8uXci9rU", "work/shorts-20261221-morning/coupang/3-acv.png"),
    ("illiyoon", "일리윤 세라마이드 아토 6.0 탑투토 바디워시 무향, 1L, 1개", "뷰티·건강", 50, 11940, 23900, None, "로켓배송",
     "https://link.coupang.com/a/jD8vZ31OBU", "work/shorts-20261221-morning/coupang/4-illiyoon.png"),
    ("wilco-stand", "윌코 2단 높이조절 360도 회전식 태블릿 거치대, 화이트, 1개, WS-1", "디지털·가전", 74, 8510, 33400, None, "로켓배송",
     "https://link.coupang.com/a/jD8w4AMbmK", "work/shorts-20261221-morning/coupang/5-wilco.png"),
    ("petbath", "뽀송댕 강아지 목욕 거치대 접이식 반려동물 샤워 해먹 (드라이·발톱관리, 뽀송 그레이)", "생활·주방", 70, 19600, 67000, None, "일반배송",
     "https://link.coupang.com/a/jDaajPO6O4", "work/shorts-20261220-afternoon/coupang/1-petbath.png"),
    ("humidifier", "NICESUN 대용량 스마트 가습기 UV 살균 자동 습도 조절 2 in 1 디퓨저 겸용 8L, 화이트, H10", "디지털·가전", 78, 56900, 269900, None, "일반배송",
     "https://link.coupang.com/a/jDablV9v88", "work/shorts-20261220-afternoon/coupang/2-humidifier.png"),
    ("tsubaki", "츠바키 프리미엄 볼륨 앤 리페어 샴푸, 2개, 450ml", "뷰티·건강", 39, 13820, 23000, None, "일반배송",
     "https://link.coupang.com/a/jDacfs2hBk", "work/shorts-20261220-afternoon/coupang/3-tsubaki.png"),
    ("rookiegloves", "르까프 겨울 스포츠 3M 터치 스키장갑 양손착용 세트 LE6O011BLK, 블랙, 1세트", "겨울·패션", 75, 6000, 24000, None, "로켓배송",
     "https://link.coupang.com/a/jDadcvQTlI", "work/shorts-20261220-afternoon/coupang/4-gloves.png"),
    ("homluxbox", "HOMLUX 홈 대용량 수납 완전 투명 방수 프리미엄 와이어 리빙박스, 1세트, 화이트", "생활·주방", 55, 26500, 59000, None, "일반배송",
     "https://link.coupang.com/a/jDad3hIuwC", "work/shorts-20261220-afternoon/coupang/5-storage.png"),
    ("unicore-cream", "뉴트리션 크림 유니앤코어 딥 리페어 액티베이팅 리프팅 미백 기능성 크림 30ml, 1개", "뷰티·건강", 70, 41810, 141000, None, "일반배송",
     "https://link.coupang.com/a/jCtlo3tXl6", "work/shorts-20261220-morning/coupang/1-cream.png"),
    ("fineart-padding", "FINE ART 남성용 슬림핏 경량 패딩 점퍼 심플한 스탠드 칼라 데일리 보온 자켓 아우터 3컬러", "겨울·패션", 69, 19800, 63900, None, "일반배송",
     "https://link.coupang.com/a/jCthj3uGoS", "work/shorts-20261220-morning/coupang/2-padding.png"),
    ("aimiri-dress", "아이미리 베라 가을겨울 이너용 슬림 니트 롱원피스", "겨울·패션", 67, 19855, 60800, None, "로켓직구",
     "https://link.coupang.com/a/jCtj1JjMbI", "work/shorts-20261220-morning/coupang/3-dress.jpg"),
    ("crinstick", "스카치브라이트 3M 스카치 브라이트 향기톡톡 크린스틱 라벤더 리필 5개입, 핑크, 4개", "생활·주방", 65, 12900, 37200, None, "로켓배송",
     "https://link.coupang.com/a/jCtmpia1y8", "work/shorts-20261220-morning/coupang/4-crinstick.png"),
    ("sesameoil", "오뚜기옛날 참기름, 500ml, 12개", "먹거리", None, 68910, None, None, "로켓배송",
     "https://link.coupang.com/a/jCtnH76vL2", "work/shorts-20261220-morning/coupang/5-sesame.jpg"),
    ("maskra", "달바 화이트 트러플 너리싱 트리트먼트 마스크 25ml, 5개입, 4개", "뷰티·건강", 70, 29900, 100000, None, "로켓배송",
     "https://link.coupang.com/a/jBvH5YiKuy", "work/shorts-20261219-afternoon/coupang/1-maskra.png"),
    ("mindknit", "마인드브릿지 남성용 하프터틀넥 니트 MAKT71C1", "겨울·패션", 68, 18700, 59900, None, "로켓배송",
     "https://link.coupang.com/a/jBvI2j0ngO", "work/shorts-20261219-afternoon/coupang/2-knit.png"),
    ("ginger", "이엔푸드 백초생강, 1.3kg, 6개", "먹거리", None, 12000, None, None, "로켓배송",
     "https://link.coupang.com/a/jBvJPu3CdU", "work/shorts-20261219-afternoon/coupang/3-ginger.png"),
    ("cushion", "조은마음 의자 등받이 쿠션 허리 받침대 사무실 차량용, 딥블랙 더블스트랩", "생활·주방", 66, 9980, 29800, None, "일반배송",
     "https://link.coupang.com/a/jBvKHVXBCe", "work/shorts-20261219-afternoon/coupang/4-cushion.png"),
    ("gatkimchi", "[원조 1위] 국내산 전라도 함평 전통 갓김치, 1박스, 1kg", "먹거리", 65, 9700, 28500, None, "일반배송",
     "https://link.coupang.com/a/jBvLxJbD76", "work/shorts-20261219-afternoon/coupang/5-gatkimchi.png"),
    ("pillow", "숙면예감 대형 메밀 사각배개, 회색, 1개", "생활·주방", 53, 15900, 33900, None, "로켓배송",
     "https://link.coupang.com/a/jAOJJAUm2S", "work/shorts-20261219-morning/coupang/1-pillow.png"),
    ("tangerine", "산지직송 제주 고당도 조생귤 감귤, 갓따온 로얄과 3kg (내외)", "먹거리", 68, 8900, 28500, None, "로켓배송",
     "https://link.coupang.com/a/jAEZiS14jA", "work/shorts-20261219-batch/product/tangerine.png"),
    ("privacyfilm", "연화삼월 갤럭시 사생활보호 강화유리 액정보호필름 2개 (부착 가이드·지문방지)", "디지털·가전", 70, 12800, 42800, None, "일반배송",
     "https://link.coupang.com/a/jzQv3r5xG8", "downloads/coupang-evening-20261218/1-privacyfilm.png"),
    ("sanitizer", "랩신 V3 손소독 티슈 캡형, 60개입, 6개", "생활·주방", 69, 23900, 77400, None, "로켓배송",
     "https://link.coupang.com/a/jzQye84gsm", "downloads/coupang-evening-20261218/2-sanitizer.png"),
    ("waterprooftape", "맥티온 누수 보수 초강력 방수 테이프, 투명, 1개", "생활·주방", 69, 7900, 25900, None, "일반배송",
     "https://link.coupang.com/a/jzQy19yQdU", "downloads/coupang-evening-20261218/3-waterprooftape.png"),
    ("neckwarmer", "디발라 겨울 니트 넥워머 (여성·남자 목토시)", "겨울·패션", 68, 8050, 25800, None, "일반배송",
     "https://link.coupang.com/a/jzQzRo9XVc", "downloads/coupang-evening-20261218/4-neckwarmer.png"),
    ("spoon", "휘슬러 에센 레드 실리콘 볶음스푼, 혼합 색상, 1개", "생활·주방", 71, 15990, 56000, None, "로켓배송",
     "https://link.coupang.com/a/jzQAR7zmCa", "downloads/coupang-evening-20261218/5-spoon.png"),
    ("workpants", "프라임스톤 남자 기모 작업복 바지 (겨울 카고 조거팬츠)", "겨울·패션", 67, 13270, 40900, None, "로켓배송",
     "https://link.coupang.com/a/jzb0Fe8bmu", "downloads/coupang-morning-20261218/1-workpants.png"),
    ("vacuum", "클래파 DC모터 다용도 미니 핸디형 무선청소기, 네이비 (BVC-H10)", "디지털·가전", 50, 29500, 59900, None, "로켓배송",
     "https://link.coupang.com/a/jzb12ddrR6", "downloads/coupang-morning-20261218/2-vacuum.png"),
    ("razor", "쉬크 하이드로5 오리지널 면도기 핸들 + 날 13p + 커버 세트", "뷰티·건강", 26, 19900, 26900, None, "로켓배송",
     "https://link.coupang.com/a/jzb20BBIPY", "downloads/coupang-morning-20261218/3-razor.png"),
    ("softener", "스너글 초고농축 섬유유연제 오리지널 허거블 코튼 리필, 2.6L, 1개", "생활·주방", 61, 8990, 23400, None, "로켓배송",
     "https://link.coupang.com/a/jzb4rgTwMC", "downloads/coupang-morning-20261218/4-softener.png"),
    ("soymilk", "완전두유 검은콩 검은참깨 고칼슘, 190ml, 24개", "먹거리", 49, 7800, 15360, None, "로켓배송",
     "https://link.coupang.com/a/jzb5zvZd0e", "downloads/coupang-morning-20261218/5-soymilk.png"),
    ("windvinyl", "핀즈 외풍차단 비닐 창문 방풍비닐 2M×2M, 1개", "겨울·패션", 67, 14480, 45000, None, "일반배송",
     "https://link.coupang.com/a/jyfM0NYK6e", "downloads/coupang-evening-20261217/1-windvinyl.png"),
    ("knifesharpener", "에이츠벨 칼갈이 업소용 가정용 칼가는 도구, 블랙, 1개", "생활·주방", 70, 5600, 18900, None, "일반배송",
     "https://link.coupang.com/a/jyfNGYC0po", "downloads/coupang-evening-20261217/2-knifesharpener.png"),
    ("christmasballoon", "러블리팜 LED 크리스마스 매직벌룬 + 아크릴 트리 세트", "겨울·패션", 67, 23370, 71820, None, "로켓배송",
     "https://link.coupang.com/a/jyfOtEVqUu", "downloads/coupang-evening-20261217/3-christmasballoon.png"),
    ("nitrilegloves", "코멧 니트릴장갑 블랙, L, 1개", "생활·주방", 67, 25990, 79800, None, None,
     "https://link.coupang.com/a/jyfPjmW4D6", "downloads/coupang-evening-20261217/4-nitrilegloves.png"),
    ("backbrace", "크로스메디컬 의료용 1등급 허리보호대, 1개", "뷰티·건강", 66, 19800, 58900, None, "일반배송",
     "https://link.coupang.com/a/jyfQf5JPoG", "downloads/coupang-evening-20261217/5-backbrace.png"),
    ("ahc", "AHC 리뉴에이지 토탈 4종 + 아이크림 20ml 기프트 세트", "뷰티·건강", 79, 33400, 160000, None, "로켓배송",
     "https://link.coupang.com/a/jwBC0AfIPs", "downloads/coupang-evening-20261216-3.png"),
    ("knit", "아이미리 베라 하프지퍼 페어아일 패턴 여성 니트", "겨울·패션", 69, 17900, 57800, None, "일반배송",
     "https://link.coupang.com/a/jwBEgfWTa8", "downloads/coupang-evening-20261216-4.png"),
    ("band", "대일밴드 아쿠아뉴 방수형 밴드, 80개입, 2개", "생활·주방", 65, 10940, 31800, None, "로켓배송",
     "https://link.coupang.com/a/jwBFElFYPs", "downloads/coupang-evening-20261216-5.png"),
    ("newcare", "뉴케어 올프로틴 고소한맛, 245ml, 24개", "뷰티·건강", 56, 34650, 79200, None, "로켓배송",
     "https://link.coupang.com/a/jxyWQ90l1o", "downloads/coupang-morning-20261217-4.png"),
    ("footwarmer", "리빙공식 부착형 발난로 따뜻 핫팩 29.9g 2p, 30개", "겨울·패션", 61, 9690, 25000, None, "로켓배송",
     "https://link.coupang.com/a/jxyYaBKh08", "downloads/coupang-morning-20261217-5.png"),
    ("gomtang", "비비고 한우사골곰탕, 500g, 20개", "먹거리", 68, 22100, 70000, None, "로켓배송",
     "https://link.coupang.com/a/jwBAmwwrkG", "downloads/coupang-evening-20261216-1.png"),
    ("coke", "코카콜라 오리지널, 190ml, 30개", "먹거리", 38, 13480, 21900, None, "로켓배송",
     "https://link.coupang.com/a/jwBBMablEy", "downloads/coupang-evening-20261216-2.png"),
    ("electricblanket", "한일의료기 탄소열선 고급 전기요 HL-D205(25), 북극곰, M (100×180cm)", "겨울·패션", 64, 27900, 79500, None, "로켓배송",
     "https://link.coupang.com/a/jvTT7vqxgb", "downloads/coupang-20261216/1-electric-blanket.png"),
    ("laundry", "액츠 퍼펙트 실내건조 액상세제 프레시 플로럴향, 3.2L, 1개", "생활·주방", 55, 7950, 17900, None, "로켓배송",
     "https://link.coupang.com/a/jvTVy015jw", "downloads/coupang-20261216/2-laundry.png"),
    ("handcream", "카밀 핸드 앤 네일 크림 클래식, 100ml, 3개", "뷰티·건강", 64, 7740, 21600, None, "로켓배송",
     "https://link.coupang.com/a/jvTX4fxAUC", "downloads/coupang-20261216/3-handcream.png"),
    ("gloves", "이지하임 남녀공용 겨울 니트 털 방한 장갑 2켤레 세트", "겨울·패션", 74, 10000, 39800, None, "일반배송",
     "https://link.coupang.com/a/jvT1hRu0Ie", "downloads/coupang-20261216/4-gloves.png"),
    ("lunchbox", "피크르 304 스테인리스 보온도시락통 (1,100ml, 가방 포함)", "생활·주방", 74, 17800, 70000, None, "일반배송",
     "https://link.coupang.com/a/jvT3jY59kO", "downloads/coupang-20261216/5-lunchbox.png"),
    ("febreze", "페브리즈 항균플러스 섬유탈취제 깨끗한향 본품, 360ml, 3개", "생활·주방", 37, 11990, 19100, None, "로켓배송",
     "https://link.coupang.com/a/ju4LheCPRY", "downloads/coupang-febreze-20261215.png"),
    ("sinkshelf", "키루에 싱크대 하부장 2단 슬라이딩 수납선반, 블랙, 1개", "생활·주방", 73, 15900, 60000, None, "일반배송",
     "https://link.coupang.com/a/jufqTqAyFo", "downloads/coupang-daily-20261215-4.png"),
    ("grayhair", "모에타 흰머리닷컴 새치 커버 스틱 3.5g, 흑색, 1개", "뷰티·건강", None, 5720, None, "역대최저", "로켓배송",
     "https://link.coupang.com/a/jwRCuoS8s0", "downloads/coupang-grayhair-20261216.png"),
]

# 세상만물 직접 판매 (쿠팡 윙, 2026-12-20 16:00 기준 14개 상품 모두 판매중 — 신규 3종 맨 앞, 자동가격조정 반영가)
SSMW = [
    ("ssmw-014", "겨울 꽈배기 극세사 수면잠옷 남녀공용 상하세트 홈웨어 파자마 3color (핑크·그레이·화이트)", "겨울·패션", 17900,
     "https://www.coupang.com/vp/products/9880721676?itemId=29603474923&vendorItemId=96506591699",
     "work/sesang-manmul/images/coupang/p17_main_1000.jpg"),
    ("ssmw-015", "이동식 수납 트롤리 3단 4단 바퀴 달린 선반 카트 (화이트·블랙, 19,900원~)", "생활·주방", 19900,
     "https://www.coupang.com/vp/products/9880727537?itemId=29603491264&vendorItemId=96506606572",
     "work/sesang-manmul/images/coupang/p16_main_1000.jpg"),
    ("ssmw-016", "실리콘 싱크대 물빠짐 식기건조매트 주방 드라잉매트 42x31cm (그레이, 대형)", "생활·주방", 16900,
     "https://www.coupang.com/vp/products/9880735035?itemId=29603512277&vendorItemId=96506625709",
     "work/sesang-manmul/images/coupang/p18_main_1000.jpg"),
    ("ssmw-09", "제주도 타이벡 감귤 5kg 대과 (제주산 노지 조생감귤)", "먹거리", 12900,
     "https://www.coupang.com/vp/products/9880205037?itemId=29601899039&vendorItemId=96505121535",
     "work/sesang-manmul/images/coupang/p11_main_1000.jpg"),
    ("ssmw-10", "제주도 타이벡 감귤 10kg 대과 (제주산 노지 조생감귤)", "먹거리", 14900,
     "https://www.coupang.com/vp/products/9880215404?itemId=29601923971&vendorItemId=96505144302",
     "work/sesang-manmul/images/coupang/p12_main_1000.jpg"),
    ("ssmw-11", "히트가드 기모 조거팬츠 남녀공용 겨울 방한 밴딩 작업복 트레이닝 바지 (6color, 11,020원~)", "겨울·패션", 11020,
     "https://www.coupang.com/vp/products/9248486750?itemId=27353234395&vendorItemId=96505167399",
     "work/sesang-manmul/images/coupang/p13_main_1000.jpg"),
    ("ssmw-01", "무선 전동 청소솔 6종 브러쉬 세트 (3단 길이조절·IPX7)", "생활·주방", 37900,
     "https://www.coupang.com/vp/products/9879273009?itemId=29598922172&vendorItemId=96502308061",
     "work/sesang-manmul/images/coupang/p1_main_1000.jpg"),
    ("ssmw-02", "USB 온열 방석 38×38cm (4색, 22,250원~)", "겨울·패션", 22250,
     "https://www.coupang.com/vp/products/9812357762?itemId=29386467245&vendorItemId=96502300119",
     "work/sesang-manmul/images/coupang/p2_main_1000.jpg"),
    ("ssmw-03", "무선 충전식 초음파 클린머신 (안경·시계·귀금속 세척, 45kHz, 22,050원~)", "디지털·가전", 22050,
     "https://www.coupang.com/vp/products/9879641688?itemId=29600132167&vendorItemId=96503436720",
     "work/sesang-manmul/images/coupang/p4_main_1000.jpg"),
    ("ssmw-04", "차량용·데스크 미니 무선 핸디 청소기 (4500Pa·3000mAh, 2in1, 27,390원~)", "디지털·가전", 27390,
     "https://www.coupang.com/vp/products/9440121606?itemId=28076771784&vendorItemId=96503504850",
     "work/sesang-manmul/images/coupang/p6_main_1000.jpg"),
    ("ssmw-05", "미니멀라이프 2단 스틸 스탠드 행거 (수납형 선반행거, 2color, 15,700원~)", "생활·주방", 15700,
     "https://www.coupang.com/vp/products/9558901301?itemId=28524498823&vendorItemId=96504226162",
     "work/sesang-manmul/images/coupang/p7_main_1000.jpg"),
    ("ssmw-06", "높이조절 소파·침대 사이드 보조 테이블 (360도 회전, 4color, 17,800원~)", "생활·주방", 17800,
     "https://www.coupang.com/vp/products/9597679863?itemId=28651379545&vendorItemId=96504234411",
     "work/sesang-manmul/images/coupang/p8_main_1000.jpg"),
    ("ssmw-07", "1.18L 대용량 스텐 텀블러 (빨대·손잡이, 8color, 11,900원~)", "생활·주방", 11900,
     "https://www.coupang.com/vp/products/8727613744?itemId=25624608340&vendorItemId=96504246857",
     "work/sesang-manmul/images/coupang/p9_main_1000.jpg"),
    ("ssmw-08", "남성 겨울 기모양말 10켤레 (한파 방한 중목, 5color)", "겨울·패션", 14900,
     "https://www.coupang.com/vp/products/9879912813?itemId=29600990929&vendorItemId=96504257972",
     "work/sesang-manmul/images/coupang/p10_main_1000.jpg"),
]

# 알리익스프레스 제휴 (2026-12-19 오후)
ALI = [
    ("ali-doco-dryer", "DOCO 고속 헤어드라이어 75m/s·11만 RPM·2억 음이온 (화이트·다크그레이·핑크, EU 플러그)", "디지털·가전", None, 56700, 59541, "알리", "무료배송",
     "https://s.click.aliexpress.com/e/_c3v1Wsjx", "work/shorts-20261221-morning/ali/ali-doco-dryer.png"),
    ("ali-tetricar-wiper", "TETRICAR 4X 하이브리드 와이퍼 2+2 세트 (운전석·조수석, 국내배송, 그랜저·아반떼·포터 등)", "생활·주방", None, 7524, None, "알리", "무료배송",
     "https://s.click.aliexpress.com/e/_c3A546pR", "work/shorts-20261221-morning/ali/ali-tetricar-wiper.png"),
    ("ali-baseus-mc2", "Baseus Bowie MC2 AIR 클립온 오픈형 블루투스 이어폰 (4-Mic ENC·IP67)", "디지털·가전", None, 46200, 51694, "알리", "무료배송",
     "https://s.click.aliexpress.com/e/_c4SMVFMp", "work/shorts-20261220-afternoon/ali/ali-baseus-mc2.png"),
    ("ali-miniheater", "미니 PTC 전기 히터 450W (저소음·화이트/다크그레이, 한국 배송)", "디지털·가전", None, 18848, 24800, "알리", "무료배송",
     "https://s.click.aliexpress.com/e/_c4rTkBS5", "work/shorts-20261220-afternoon/ali/ali-miniheater.png"),
    ("ali-ugreen", "UGREEN 무선 마우스 Bluetooth 5.0 (4000DPI·6버튼·저소음, 2.4G 겸용)", "디지털·가전", None, 13737, 15489, "알리", "무료배송",
     "https://s.click.aliexpress.com/e/_c3vl37iV", "work/shorts-20261220-morning/ali-ugreen-mouse.png"),
    ("ali-handmassager", "Relaxerly 손 마사지기 (손가락 분리·온열 손목 찜질)", "뷰티·건강", None, 76834, None, "알리", "무료배송",
     "https://s.click.aliexpress.com/e/_c4WgnzxR", "work/shorts-20261220-morning/ali-handmassager.png"),
    ("ali-baseus", "Baseus 45W 미니 보조배터리 10,000mAh (일체형 USB-C 케이블)", "디지털·가전", None, 68300, 78189, "알리", "무료배송",
     "https://s.click.aliexpress.com/e/_c3oKtr9b", "work/shorts-20261219-afternoon/ali-baseus-pb.png"),
    ("ali-x8", "X8 무선 터보 제트팬 에어블로어 150,000RPM (먼지 청소·차량용)", "디지털·가전", None, 11621, 13270, "알리", "무료배송",
     "https://s.click.aliexpress.com/e/_c4clEuKp", "work/shorts-20261219-afternoon/ali-x8-fan.png"),
]

CATS = ["전체", "겨울·패션", "생활·주방", "뷰티·건강", "먹거리", "디지털·가전"]


def won(n):
    return f"{n:,}"


def save_jpg(src, slug, size=500):
    im = Image.open(os.path.join(ROOT, src)).convert("RGB")
    im = im.resize((size, size), Image.LANCZOS) if im.size != (size, size) else im
    dest = os.path.join(IMG, slug + ".jpg")
    im.save(dest, "JPEG", quality=84, optimize=True, progressive=True)
    return os.path.getsize(dest)


def card(p, kind):
    if kind in ("cu", "ali"):
        slug, name, cat, disc, price, orig, badge, ship, link, _img = p
    else:
        slug, name, cat, price, link, _img = p
        disc = orig = badge = ship = None
    e_name = html.escape(name)
    e_cat = html.escape(cat)
    store = "알리에서 보기" if kind == "ali" else "쿠팡에서 보기"
    parts = []
    parts.append(f'<article class="card" data-cat="{e_cat}" id="{slug}">')
    parts.append(f'  <a class="thumb" href="{html.escape(link)}" target="_blank" rel="sponsored noopener" aria-label="{e_name} {store}">')
    parts.append(f'    <img src="img/{slug}.jpg" alt="{e_name}" width="500" height="500" loading="lazy" decoding="async">')
    if kind in ("cu", "ali") and disc:
        parts.append(f'    <span class="badge disc">{disc}%<small> 할인</small></span>')
    elif badge:
        parts.append(f'    <span class="badge disc low">{html.escape(badge)}</span>')
    if kind == "ssmw":
        parts.append('    <span class="badge own">세상만물 직접 판매</span>')
    if ship and kind in ("cu", "ali"):
        cls = "ship rocket" if ship == "로켓배송" else "ship"
        icon = "🚀 " if ship == "로켓배송" else ""
        parts.append(f'    <span class="badge {cls}">{icon}{html.escape(ship)}</span>')
    parts.append('  </a>')
    parts.append('  <div class="body">')
    parts.append(f'    <p class="cat">{e_cat}</p>')
    parts.append(f'    <h3 class="name">{e_name}</h3>')
    if kind in ("cu", "ali"):
        if disc:
            parts.append(f'    <p class="price"><span class="pct">{disc}%</span><strong>{won(price)}</strong><span class="won">원</span></p>')
        else:
            parts.append(f'    <p class="price"><strong>{won(price)}</strong><span class="won">원</span></p>')
        if orig:
            parts.append(f'    <p class="orig">정가 <s>{won(orig)}원</s></p>')
        else:
            parts.append('    <p class="orig">&nbsp;</p>')
        parts.append(f'    <a class="btn" href="{html.escape(link)}" target="_blank" rel="sponsored noopener">{store} <span aria-hidden="true">→</span></a>')
    else:
        parts.append(f'    <p class="price"><strong>{won(price)}</strong><span class="won">원</span></p>')
        parts.append('    <p class="orig">무료배송</p>')
        parts.append(f'    <a class="btn" href="{html.escape(link)}" target="_blank" rel="sponsored noopener">{store} <span aria-hidden="true">→</span></a>')
    parts.append('  </div>')
    parts.append('</article>')
    return "\n".join(parts)


def main():
    total = 0
    for p in CU:
        total += save_jpg(p[9], p[0])
    for p in ALI:
        total += save_jpg(p[9], p[0])
    for p in SSMW:
        total += save_jpg(p[5], p[0], 600)
    print("images total KB", total // 1024, "count", len(os.listdir(IMG)))

    cu_cards = "\n".join(card(p, "cu") for p in CU)
    ali_cards = "\n".join(card(p, "ali") for p in ALI)
    ssmw_cards = "\n".join(card(p, "ssmw") for p in SSMW)
    chips = "".join(
        f'<button type="button" class="chip{" on" if c == "전체" else ""}" data-cat="{html.escape(c)}">{html.escape(c)}</button>'
        for c in CATS
    )

    page = TEMPLATE.replace("{{CHIPS}}", chips).replace("{{CU_CARDS}}", cu_cards).replace("{{ALI_CARDS}}", ali_cards).replace("{{SSMW_CARDS}}", ssmw_cards).replace("{{CU_COUNT}}", str(len(CU))).replace("{{ALI_COUNT}}", str(len(ALI))).replace("{{SSMW_COUNT}}", str(len(SSMW)))
    with open(os.path.join(OUT, "index.html"), "w", encoding="utf-8") as f:
        f.write(page)
    # copy builder for the record
    shutil.copy(os.path.abspath(__file__), os.path.join(OUT, "_build.py"))
    print("wrote", os.path.join(OUT, "index.html"), len(page), "chars")


TEMPLATE = r'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>🛒 꿀템 추천 상품 모음 | 쿠팡 꿀템·세상만물</title>
<meta name="description" content="꿀템(@chahyun_pick26)이 직접 골라 소개하는 가성비 생활 꿀템 모음. 쿠팡 파트너스 추천 상품과 세상만물 직접 판매 상품을 한눈에 보세요.">
<meta name="theme-color" content="#e8452c">
<meta property="og:type" content="website">
<meta property="og:title" content="🛒 꿀템 추천 상품 모음">
<meta property="og:description" content="매일 아침·저녁, 가성비 좋은 생활 꿀템만 골라 담았어요.">
<meta property="og:url" content="https://kch56330-art.github.io/gaeop/picks/">
<meta property="og:image" content="https://kch56330-art.github.io/gaeop/picks/img/pillow.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="canonical" href="https://kch56330-art.github.io/gaeop/picks/">
<style>
:root{
  --accent:#e8452c; --accent-d:#c7341d; --ink:#16181d; --sub:#6b7280;
  --line:#e6e8ee; --bg:#f3f5f8; --card:#ffffff; --rocket:#1d6ff2; --gold:#ffd43b;
}
*{box-sizing:border-box; -webkit-tap-highlight-color:transparent}
html,body{margin:0; padding:0}
body{
  background:var(--bg); color:var(--ink); line-height:1.45;
  font-family:-apple-system,BlinkMacSystemFont,"Apple SD Gothic Neo","Malgun Gothic","Noto Sans KR",Roboto,sans-serif;
  word-break:keep-all; -webkit-text-size-adjust:100%;
}
a{color:inherit; text-decoration:none}
img{display:block; max-width:100%}
.wrap{max-width:1120px; margin:0 auto; padding:0 12px}

/* 헤더 */
.hero{background:linear-gradient(155deg,#ff6a3d 0%,#e8452c 55%,#c7341d 100%); color:#fff; padding:26px 0 22px}
.hero h1{margin:0; font-size:26px; font-weight:900; letter-spacing:-.5px; display:flex; align-items:center; gap:8px}
.hero p{margin:8px 0 0; font-size:14.5px; opacity:.95; line-height:1.55}
.hero .links{display:flex; flex-wrap:wrap; gap:8px; margin-top:14px}
.hero .links a{display:inline-flex; align-items:center; gap:6px; background:rgba(255,255,255,.18); border:1px solid rgba(255,255,255,.35);
  color:#fff; font-size:13px; font-weight:700; padding:7px 12px; border-radius:999px}
.hero .links a:active{background:rgba(255,255,255,.3)}
.notice{margin:14px 0 0; background:rgba(0,0,0,.16); border-radius:10px; padding:9px 12px; font-size:12.5px; line-height:1.5}

/* 카테고리 칩 */
.chips{position:sticky; top:0; z-index:20; background:rgba(243,245,248,.94); backdrop-filter:blur(8px);
  -webkit-backdrop-filter:blur(8px); border-bottom:1px solid var(--line);
  display:flex; gap:8px; overflow-x:auto; padding:10px 12px; scrollbar-width:none}
.chips::-webkit-scrollbar{display:none}
.chip{flex:0 0 auto; border:1px solid var(--line); background:#fff; color:#39404d; font-size:14px; font-weight:700;
  padding:8px 14px; border-radius:999px; cursor:pointer; font-family:inherit}
.chip.on{background:var(--ink); border-color:var(--ink); color:#fff}

/* 섹션 */
section{padding:20px 0 4px}
.sec-head{display:flex; align-items:baseline; gap:8px; flex-wrap:wrap; margin:0 0 4px}
.sec-head h2{margin:0; font-size:20px; font-weight:900; letter-spacing:-.4px}
.sec-head .cnt{font-size:13px; color:var(--sub); font-weight:700}
.sec-desc{margin:0 0 12px; font-size:13.5px; color:var(--sub); line-height:1.55}
.sec-own .sec-head h2 .tag{display:inline-block; background:var(--gold); color:#3a2b00; font-size:12px; font-weight:900;
  padding:3px 8px; border-radius:6px; vertical-align:middle; margin-right:6px}

/* 상품 그리드 */
.grid{display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:12px}
@media(min-width:640px){.grid{grid-template-columns:repeat(3,minmax(0,1fr)); gap:14px}}
@media(min-width:980px){.grid{grid-template-columns:repeat(4,minmax(0,1fr)); gap:16px}}
.card{background:var(--card); border-radius:16px; overflow:hidden; display:flex; flex-direction:column;
  box-shadow:0 1px 2px rgba(16,24,40,.06),0 4px 12px rgba(16,24,40,.06)}
.card.hide{display:none}
.thumb{position:relative; display:block; aspect-ratio:1/1; background:#fff; overflow:hidden}
.thumb img{width:100%; height:100%; object-fit:cover}
.badge{position:absolute; font-weight:900; letter-spacing:-.3px; white-space:nowrap}
.badge.disc{top:8px; left:8px; background:var(--accent); color:#fff; font-size:20px; line-height:1;
  padding:6px 9px 6px 10px; border-radius:10px; box-shadow:0 2px 6px rgba(200,40,20,.35)}
.badge.disc small{font-size:11.5px; font-weight:800; margin-left:1px}
.badge.disc.low{font-size:14px; padding:7px 10px}
.badge.ship{bottom:8px; left:8px; background:#111827; color:#fff; font-size:11.5px; padding:4px 8px; border-radius:999px}
.badge.ship.rocket{background:var(--rocket)}
.badge.own{top:8px; left:8px; background:var(--gold); color:#3a2b00; font-size:11.5px; padding:5px 8px; border-radius:8px}

.body{display:flex; flex-direction:column; flex:1; padding:10px 10px 12px; gap:2px}
.cat{margin:0; font-size:11px; font-weight:800; color:var(--accent); letter-spacing:-.1px}
.name{margin:0; font-size:14px; font-weight:700; line-height:1.38; letter-spacing:-.2px;
  display:-webkit-box; -webkit-line-clamp:3; -webkit-box-orient:vertical; overflow:hidden; min-height:2.76em}
.price{margin:6px 0 0; display:flex; align-items:baseline; gap:3px; flex-wrap:wrap}
.price .pct{color:var(--accent); font-weight:900; font-size:16px; margin-right:2px}
.price strong{font-size:21px; font-weight:900; letter-spacing:-.6px}
.price .won{font-size:14px; font-weight:800}
.orig{margin:0 0 8px; font-size:12px; color:var(--sub); min-height:1.2em}
.orig s{text-decoration-thickness:1px}
.btn{margin-top:auto; display:flex; align-items:center; justify-content:center; gap:4px; text-align:center;
  background:var(--accent); color:#fff; font-weight:900; font-size:15px; padding:12px 8px; border-radius:12px;
  box-shadow:0 2px 0 var(--accent-d); letter-spacing:-.2px}
.btn:active{transform:translateY(1px); box-shadow:0 1px 0 var(--accent-d)}

/* 안내 */
.note{margin:8px 0 0; font-size:12.5px; color:#4b5563; line-height:1.6; background:#fff; border:1px solid var(--line);
  border-radius:12px; padding:12px 14px}
footer{margin:26px 0 0; padding:22px 0 40px; background:#16181d; color:#c7ccd6; font-size:12.5px; line-height:1.65}
footer strong{color:#fff}
footer .disc{color:#fff; font-weight:700}
footer a{color:#ffb4a3; text-decoration:underline; text-underline-offset:2px}
.top-link{display:inline-block; margin-top:10px; font-size:12.5px; color:#ffb4a3}
</style>
</head>
<body id="top">

<header class="hero">
  <div class="wrap">
    <h1>🛒 꿀템 추천 상품 모음</h1>
    <p>매일 아침·저녁, 직접 써 보거나 입소문 난 <strong>가성비 생활 꿀템</strong>만 골라 담았어요.<br>마음에 드는 상품을 누르면 쿠팡에서 바로 확인할 수 있어요.</p>
    <div class="links">
      <a href="https://www.youtube.com/@chahyun_pick26" target="_blank" rel="noopener">▶ 유튜브 꿀템</a>
      <a href="https://www.tiktok.com/@eomeona_pick" target="_blank" rel="noopener">♪ 틱톡 @eomeona_pick</a>
    </div>
    <p class="notice">가격·할인율·배송 조건은 <strong>2026년 12월 21일</strong> 기준이에요. 쿠팡 판매가가 바뀔 수 있으니 실제 가격은 상품 페이지에서 확인해 주세요. 이 페이지의 쿠팡 링크에는 파트너스·판매 수수료가 붙어요.</p>
  </div>
</header>

<nav class="chips" aria-label="카테고리">
{{CHIPS}}
</nav>

<main class="wrap">

  <section id="ssmw" class="sec-own">
    <div class="sec-head"><h2><span class="tag">직접 판매</span>세상만물 스토어</h2><span class="cnt">{{SSMW_COUNT}}개</span></div>
    <p class="sec-desc">꿀템이 운영하는 쿠팡 스토어 <strong>'세상만물'</strong>이 직접 판매하는 상품이에요. 판매자배송·무료배송 상품입니다.</p>
    <div class="grid">
{{SSMW_CARDS}}
    </div>
    <p class="note">세상만물 스토어 상품은 쿠팡 윙 판매자 <strong>세상만물</strong>(대표 김차현 · 219-16-02374)이 직접 판매합니다. 배송·교환·반품은 쿠팡 상품 페이지의 안내를 따라 주세요.</p>
  </section>

  <section id="cu">
    <div class="sec-head"><h2>쿠팡 추천 상품</h2><span class="cnt">{{CU_COUNT}}개 · 최신순</span></div>
    <p class="sec-desc">꿀템이 소개한 상품이에요. <strong>[쿠팡에서 보기]</strong>를 누르면 쿠팡 상품 페이지로 이동합니다.</p>
    <div class="grid">
{{CU_CARDS}}
    </div>
  </section>

  <section id="ali">
    <div class="sec-head"><h2>알리익스프레스 추천 상품</h2><span class="cnt">{{ALI_COUNT}}개 · 최신순</span></div>
    <p class="sec-desc">알리익스프레스에서 잘 팔리는 가성비 아이템이에요. <strong>[알리에서 보기]</strong>를 누르면 상품 페이지로 이동합니다.</p>
    <div class="grid">
{{ALI_CARDS}}
    </div>
  </section>

</main>

<footer>
  <div class="wrap">
    <p class="disc">이 포스팅은 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다.</p>
    <p>가격·할인율·배송 정보는 작성 시점(2026.12.21) 기준이며, 쿠팡의 정책에 따라 예고 없이 달라질 수 있습니다. 상품에 대한 문의·교환·환불은 쿠팡 고객센터 또는 각 상품 페이지를 이용해 주세요.</p>
    <p>▶ 유튜브 <a href="https://www.youtube.com/@chahyun_pick26" target="_blank" rel="noopener">꿀템 (@chahyun_pick26)</a> · ♪ 틱톡 <a href="https://www.tiktok.com/@eomeona_pick" target="_blank" rel="noopener">@eomeona_pick</a></p>
    <p>© 꿀템</p>
    <a class="top-link" href="#top" onclick="window.scrollTo({top:0,behavior:'smooth'});return false;">▲ 맨 위로</a>
  </div>
</footer>

<script>
(function(){
  var chips = document.querySelectorAll('.chip');
  var cards = document.querySelectorAll('.card');
  var secs = document.querySelectorAll('section');
  function apply(cat){
    for (var i=0;i<cards.length;i++){
      var c = cards[i].getAttribute('data-cat');
      cards[i].classList.toggle('hide', !(cat === '전체' || c === cat));
    }
    for (var j=0;j<chips.length;j++){
      chips[j].classList.toggle('on', chips[j].getAttribute('data-cat') === cat);
    }
    for (var s=0;s<secs.length;s++){
      secs[s].style.display = secs[s].querySelectorAll('.card:not(.hide)').length ? '' : 'none';
    }
  }
  for (var k=0;k<chips.length;k++){
    chips[k].addEventListener('click', function(){ apply(this.getAttribute('data-cat')); });
  }
})();
</script>
</body>
</html>
'''

if __name__ == "__main__":
    main()
