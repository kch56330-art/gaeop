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
    ("hera-homme-blue-essence-2set", "헤라 옴므 블루 에센스 기획 2종 세트, 1세트", "뷰티·건강", 36, 61110, 96000, None, "로켓배송",
     "https://link.coupang.com/a/jRqDzcGPaC", "work/shorts-20261229-morning/coupang/1-hera.jpg"),
    ("kimyoungjoo-winter-golf-pants-mp31", "김영주스포츠 남성 기모 본딩 골프 팬츠 겨울용 MP31", "겨울·방한", 70, 26450, 89000, None, "일반배송",
     "https://link.coupang.com/a/jRqFnA8dq0", "work/shorts-20261229-morning/coupang/2-golfpants.jpg"),
    ("merge-first-pen-eyeliner-coffee-bean-2", "머지 더 퍼스트 펜 아이라이너 0.5g, 커피번, 2개", "뷰티·건강", 50, 7900, 15800, None, "로켓배송",
     "https://link.coupang.com/a/jRqGPV10mG", "work/shorts-20261229-morning/coupang/3-merge-eyeliner.jpg"),
    ("tamsa-star-paper-cup-185-1000", "탐사 해달별 종이컵 185ml, 1개, 1000개입", "주방·욕실", 41, 10990, 18900, None, "로켓배송",
     "https://link.coupang.com/a/jRqIgKIBk4", "work/shorts-20261229-morning/coupang/4-tamsa-cup.jpg"),
    ("freelabel-cordless-vacuum-airgun-ls3000", "프리라벨 무선 차량용 진공 청소기 에어건, 블랙, LS-3000", "차량·생활", 25, 25900, 34800, None, "로켓배송",
     "https://link.coupang.com/a/jRqJE1uPpk", "work/shorts-20261229-morning/coupang/5-freelabel-vac.jpg"),
    ("lifecombine-mens-belt-1plus1", "라이프컴바인 1+1 남성벨트 남자 허리띠 정장 가죽", "생활", 85, 9800, 65000, None, "일반배송",
     "https://link.coupang.com/a/jQCfwddiz6", "work/shorts-20261228-evening/coupang/1-belt.jpg"),
    ("kkotnara-sunsu-signature-3ply-27m-30", "깨끗한나라 순수 시그니처 천연펄프 3겹 롤화장지, 27m, 30개입, 1개", "주방·욕실", 53, 13100, 27900, None, "로켓배송",
     "https://link.coupang.com/a/jQClrjugnY", "work/shorts-20261228-evening/coupang/2-tissue.jpg"),
    ("pigeon-dryer-sheet-yellow-mimosa-120", "피죤 건조기용 오리지널 드라이시트 섬유유연제 옐로미모사 본품, 120개입, 1개", "주방·욕실", 62, 7900, 21000, None, "로켓배송",
     "https://link.coupang.com/a/jQCmXc1w28", "work/shorts-20261228-evening/coupang/3-drysheet.jpg"),
    ("georgia-latte-coffee-470-24", "조지아 라떼 커피, 470ml, 24개", "먹거리", 52, 21910, 46000, None, "로켓배송",
     "https://link.coupang.com/a/jQCn8E9PWe", "work/shorts-20261228-evening/coupang/4-coffee.jpg"),
    ("laserre-winter-fleece-balaclava", "라세르 겨울 방한 기모 바라클라바", "겨울·방한", 85, 9800, 65000, None, "일반배송",
     "https://link.coupang.com/a/jQCpd9BOiy", "work/shorts-20261228-evening/coupang/5-balaclava.jpg"),
    ("peunklin-drain-cleaner-1-5l", "펑크린 울트라겔 배수관 세정제, 1.5L, 1개", "주방·욕실", 41, 8940, 15270, None, "로켓배송",
     "https://link.coupang.com/a/jPKLn1x7OS", "work/shorts-20261228-morning/coupang/1-drain.jpg"),
    ("mothershome-memoryfoam-bathmat", "마더스홈 메모리폼 발매트, 그레이", "주방·욕실", 73, 7930, 30200, None, "로켓배송",
     "https://link.coupang.com/a/jPKNSnvp7s", "work/shorts-20261228-morning/coupang/2-mat.jpg"),
    ("toreta-ion-drink-500-24", "토레타 이온음료, 500ml, 24개", "먹거리", 35, 15670, 24200, None, "로켓배송",
     "https://link.coupang.com/a/jPKPpKiBDU", "work/shorts-20261228-morning/coupang/3-toreta.jpg"),
    ("commet-titanium-frying-pan-28", "코멧 키친 티타늄코팅 후라이팬, 28 cm, 1개", "주방·욕실", 50, 12290, 25000, None, "로켓배송",
     "https://link.coupang.com/a/jPKQFkh5TU", "work/shorts-20261228-morning/coupang/4-pan.jpg"),
    ("dentibon-giorno-toothbrush-16", "덴티본조르노 딥다이브 듀얼 액션 이중미세모 칫솔, 16개입, 1세트", "뷰티·건강", 68, 7870, 25000, None, "로켓배송",
     "https://link.coupang.com/a/jPKRQBXyPk", "work/shorts-20261228-morning/coupang/5-toothbrush.jpg"),
    ("brown-premium-yellow-wipes-72-10", "브라운 프리미엄 옐로우 도톰한 아기 물티슈 캡형, 73g, 72매, 10개", "차량·생활", 45, 18900, 34900, None, "로켓배송",
     "https://link.coupang.com/a/jN571d0w7U", "work/shorts-20261227-morning/coupang/1-wipes.jpg"),
    ("haraz-argan-oil-hair-serum-100", "하라즈 아르간 오일 헤어 세럼, 100ml, 2개", "뷰티·건강", 70, 9910, 33800, None, "로켓배송",
     "https://link.coupang.com/a/jN59DcAWOG", "work/shorts-20261227-morning/coupang/2-hairserum.png"),
    ("deexis-length-finisher-squeegee", "디어커스 길이조절 피니셔 스퀴지, 샌드베이지, 1개", "주방·욕실", 15, 16060, 18900, None, "로켓배송",
     "https://link.coupang.com/a/jN6biZI8po", "work/shorts-20261227-morning/coupang/3-squeegee.jpg"),
    ("zitis-double-travel-neck-pillow", "지티스 양면 기내용 여행용 목베개", "차량·생활", 59, 27270, 67900, None, "로켓배송",
     "https://link.coupang.com/a/jN6cK2DAYe", "work/shorts-20261227-morning/coupang/4-neckpillow.jpg"),
    ("hanpyeong-nonslip-hanger-30", "한평한뼘 어깨뿔방지 논슬립 옷걸이 고급형, 30개, 논슬립화이트", "정리·수납", 57, 16050, 37900, None, "일반배송",
     "https://link.coupang.com/a/jN6d1QAYUK", "work/shorts-20261227-morning/coupang/5-hanger.png"),
    ("sway-dishwasher-capsule-lemon-55", "스웨이 식기세척기 액체 캡슐 세제 레몬향 55입, 440g, 1개", "주방·욕실", 68, 9900, 31400, None, "로켓배송",
     "https://link.coupang.com/a/jNjIaYj7nw", "work/shorts-20261226-evening/coupang/1-dishcapsule.png"),
    ("marienmay-eye-cream-set", "마리엔메이 트라넥사믹산 + 글루타티온 아이크림 기획세트, 30g, 1개", "뷰티·건강", 51, 9900, 20500, None, "로켓배송",
     "https://link.coupang.com/a/jNkam0iaA0", "work/shorts-20261226-evening/coupang/2-eyecrream.png"),
    ("piji-moraxella-laundry-detergent", "피지 모락셀라 빨래쉰내 냄새제거 실내건조 세탁세제 코튼향 리필, 2.3L, 1개", "주방·욕실", 58, 12850, 30900, None, "로켓배송",
     "https://link.coupang.com/a/jNkdbVBcjs", "work/shorts-20261226-evening/coupang/3-laundrydet.png"),
    ("duracell-aaa-20", "듀라셀 오리지널 AAA 건전지, 20개입, 1개", "디지털·가전", 46, 10430, 19320, None, "로켓배송",
     "https://link.coupang.com/a/jNkhFD6Mw0", "work/shorts-20261226-evening/coupang/4-duracell.jpg"),
    ("haenuihome-ricebox-320-5", "하늬홈 간편한끼 전자레인지 냉동밥 용기, 320ml, 5개", "주방·욕실", 44, 13200, 23900, None, "일반배송",
     "https://link.coupang.com/a/jNkiXbfUA0", "work/shorts-20261226-evening/coupang/5-ricebox.png"),
    ("chungseong-hotpack-160-30", "충성 포켓용 핫팩 대형 160g, 30개", "겨울·방한", 55, 13200, 29620, None, "로켓배송",
     "https://link.coupang.com/a/jMrA6w8Ty8", "work/shorts-20261226-morning/coupang/1-hotpack.jpg"),
    ("shinil-quartz-heater-seh-sy800cp", "신일 2단 석영관히터, SEH-SY800CP, 아이보리", "겨울·방한", 75, 18900, 75600, None, "로켓배송",
     "https://link.coupang.com/a/jMrCPn2uL6", "work/shorts-20261226-morning/coupang/2-heater.png"),
    ("wireless-electric-knife-sharpener", "{TV홈쇼핑 구매1위} 3초 만에 속도 무선 휴대용 전동 칼갈이 다기능 2단 가정용 전동 칼갈이 구매1위 무선 전동 칼갈이 핸드헬드 샤프너 초고속 스텐 가정용 업소용, 1개", "주방·욕실", 66, 33900, 99900, None, "일반배송",
     "https://link.coupang.com/a/jMrEQfu0Oq", "work/shorts-20261226-morning/coupang/3-knifesharpener.png"),
    ("blackyak-p-cg-long-padding", "블랙야크 P-CG 롱패딩 겨울 방한 패딩점퍼", "겨울·방한", 50, 159000, 318000, "역대최저", "로켓배송",
     "https://link.coupang.com/a/jMrGElUZMa", "work/shorts-20261226-morning/coupang/4-longpadded.jpg"),
    ("moadun-sleep-mask", "모아든 프리미엄 암막 여행용 숙면 수면안대", "뷰티·건강", 78, 16900, 76900, "역대최저", "로켓배송",
     "https://link.coupang.com/a/jMrIo5HN8u", "work/shorts-20261226-morning/coupang/5-sleepmask.jpg"),
    ("jecker-oil-pump", "자동 주유기 전동 기름 등유 자바라 급유기 펌프 주입기 주유손잡이, 제커 전동 오일펌프, 1개", "차량·생활", 23, 16900, 21900, "역대최저", "로켓배송",
     "https://link.coupang.com/a/jLEFS1VfGu", "work/shorts-20261225-evening/coupang/1-oilpump.jpg"),
    ("mobidian-drive7-carpaly", "모비디안 DRIVE7 7인치 무선 카플레이 안드로이드오토 차량용 모니터 올인원 내비게이션 풀패키지 (거치대2종+전원케이블+AUX+후방젠더포함)", "차량·생활", 20, 86000, 108000, None, "로켓배송",
     "https://link.coupang.com/a/jLEIITqVps", "work/shorts-20261225-evening/coupang/2-drive7.png"),
    ("xiaomi-redmi-watch6", "샤오미 Xiaomi 레드미 스마트워치 6, 실버 그레이, 52.58mm, GPS + 블루투스", "디지털·가전", 58, 111800, 269000, "역대최저", "로켓배송",
     "https://link.coupang.com/a/jLEUZua9xA", "work/shorts-20261225-evening/coupang/3-watch.jpg"),
    ("titanwork-winter-mask", "타이탄워크 에어홀 안면 방한마스크 김서림방지 기모", "겨울·방한", 56, 18900, 42900, None, "일반배송",
     "https://link.coupang.com/a/jLEWa8VBUO", "work/shorts-20261225-evening/coupang/4-mask.jpg"),
    ("kirue-folding-box-4t", "키루에 폴딩 수납장 리빙박스 수납 정리함 접이식 보관함 다용도 수납함 플라스틱 수납함 사물함 정리함 리빙박스 수납박스 대형 가정용 장난감 수납장 옷정리함, 4단, 투명", "정리·수납", 57, 29900, 70000, None, "일반배송",
     "https://link.coupang.com/a/jLEXbTTNhQ", "work/shorts-20261225-evening/coupang/5-foldbox.png"),
    ("minisforum-g1-pro-minipc", "미니스포럼 AMD 라이젠9 8945HX 지포스 RTX 5060 AtomMan G1 Pro 게이밍 미니PC, WIN11 Pro, 1TB, 32GB, 화이트", "디지털·가전", 10, 2628000, 2920000, None, "로켓배송",
     "https://link.coupang.com/a/jKMmXd1Ars", "work/shorts-20261225-morning/coupang/1-minipc.jpg"),
    ("laifen-t1-pro-shaver", "laifen 라이펀 T1 Pro 슬림 휴대용 전동 전기면도기, 스탠다드 버전, 블루", "뷰티·건강", None, 107730, None, None, "로켓배송",
     "https://link.coupang.com/a/jKMowfhVM4", "work/shorts-20261225-morning/coupang/2-laifen.jpg"),
    ("homeplanet-ptc-tower-heater", "홈플래닛 PTC 타워 리모컨 온풍기, DQ2133R, 화이트", "겨울·방한", 13, 34990, 39990, None, "로켓배송",
     "https://link.coupang.com/a/jKMrJ5sHtc", "work/shorts-20261225-morning/coupang/3-heater.jpg"),
    ("dodain-soundbooth-60", "도다인몰 방음부스 가정용 방음 스튜디오 흡음 커버, 1개, 블루(60x60x60cm)", "정리·수납", None, 75000, None, None, "로켓배송",
     "https://link.coupang.com/a/jKMpYXBMxE", "work/shorts-20261225-morning/coupang/4-soundbooth.jpg"),
    ("changan-combi-blind", "창안애 못없이 설치 무타공 안뚫어고리 내츄럴 콤비 블라인드, 그레이", "정리·수납", None, 29600, None, None, "로켓배송",
     "https://link.coupang.com/a/jKMtfy1Pj2", "work/shorts-20261225-morning/coupang/5-blind.jpg"),
    ("normalife-dryingrack", "노멀라이프 강력 흡착 접이식 무타공 빨래 건조대, 블랙", "주방·욕실", None, 20800, None, None, "로켓배송",
     "https://link.coupang.com/a/jJYzrFL8nc", "work/shorts-20261224-evening/coupang/1-dryingrack.jpg"),
    ("minix-dishwasher-pro", "미닉스 미니 식기세척기 PRO 3인용, 그레이지, MNDW-110G, 고객직접설치", "디지털·가전", None, 329000, None, None, "로켓배송",
     "https://link.coupang.com/a/jJYAWMzykC", "work/shorts-20261224-evening/coupang/2-minix.jpg"),
    ("paran-cansimmer", "파란물산 100% 수동 캔시머 메뉴얼 홈메이드 음료 커피 기타 드라이푸드 밀봉 씰링기 캔씰링 씰링머신 배달캔 실링 씨밍기 씨밍 시밍, 1개", "주방·욕실", 11, 26690, 29990, None, "무료배송",
     "https://link.coupang.com/a/jJYCoqps9Q", "work/shorts-20261224-evening/coupang/3-cansimmer.jpg"),
    ("enegon-aaa-usbc", "에네곤파워 AAA 충전지 C타입 충전식 건전지 장난감용 리모컨용 손전등용 + 케이블, 4개", "디지털·가전", None, 16420, None, None, "로켓배송",
     "https://link.coupang.com/a/jJYDP74OEm", "work/shorts-20261224-evening/coupang/4-enegon.jpg"),
    ("gobo-logo-light-waterproof", "방수 로고 조명 고보라이트 길거리 프로젝터 레일 벽면 레이저광고 바닥", "차량·생활", None, 99780, None, None, "무료배송",
     "https://link.coupang.com/a/jJYPz3drMq", "work/shorts-20261224-evening/coupang/5-gobo.jpg"),
    ("pgytech-createmate", "피지와이텍 미니 고속 카드리더기 케이스, 1개, P-GM-393(블랙)", "디지털·가전", None, 44000, None, None, "로켓배송",
     "https://link.coupang.com/a/jI6YRiO84G", "work/shorts-20261224-morning/coupang/1-cardreader.jpg"),
    ("aroundview-360-4pcs", "어라운드뷰 720P 1080P 360 서라운드 뷰 파노라마 시스템 버드 운전 4PCS 자동차 카메라", "차량·생활", None, 73270, None, None, "무료배송",
     "https://link.coupang.com/a/jI62oXvPH2", "work/shorts-20261224-morning/coupang/2-around.jpg"),
    ("thousta-leg-massager", "THOUSTA 다리 종아리 발목 마사지기 5개부위 5단 강도조절 공기압 에어그라운드 무선 안마기, 블랙, ST-504A", "뷰티·건강", 22, 44260, 56800, None, "로켓배송",
     "https://link.coupang.com/a/jI63MmplNA", "work/shorts-20261224-morning/coupang/3-massager.jpg"),
    ("duet-karaoke-mic", "무선 블루투스 듀얼 마이크 스피커 휴대용 듀엣 노래방 음성변조 세트", "디지털·가전", None, 16800, None, None, "로켓배송",
     "https://link.coupang.com/a/jI65kdkkXA", "work/shorts-20261224-morning/coupang/4-mic.png"),
    ("so-spray-gun", "SO 락카 페인트 스프레이건, 1개", "차량·생활", 19, 3710, 4590, None, "로켓배송",
     "https://link.coupang.com/a/jI66Iul5d6", "work/shorts-20261224-morning/coupang/5-spraygun.jpg"),
    ("siluna-x8", "SILUNA 휴대용 A4 블루투스 무선 프린터 열전사 감열식 프린터 + 타투전사/오답노트 프린팅 지원, 1세트, X8 프린터 화이트", "디지털·가전", None, 179600, None, None, "로켓배송",
     "https://link.coupang.com/a/jIqvzl9ohU", "work/shorts-20261223-night/siluna/prod.png"),
    ("moodtech-heater", "무드테크 창문 거치형 차량용 무시동히터 일체형 경유 온풍기", "차량·생활", None, 539900, None, None, "무료배송",
     "https://link.coupang.com/a/jIqLzxcmQK", "work/shorts-20261223-night/moodtech/prod.png"),
    ("artilume-u1", "ARTILUME 7W 소형 휴대용 레이저 각인기 금속 조각기 커팅기 가죽 아크릴 목공 WIFI 앱 한글 설명서 U1, 1개", "디지털·가전", None, 278000, None, None, "로켓배송",
     "https://link.coupang.com/a/jIqOerXWns", "work/shorts-20261223-night/artilume/prod.png"),
    ("persil-discs", "퍼실 뉴 디스크 라벤더 플러스 캡슐세제, 26개입, 1개", "차량·생활", 68, 10300, 32900, None, "로켓배송",
     "https://link.coupang.com/a/jIjGYV0Fqu", "work/shorts-20261223-evening/coupang/1-persil.png"),
    ("onmade-socks", "온메이드 남성용 프리미엄 무지 중목 양말 10켤레", "겨울·방한", 76, 9990, 42000, None, "일반배송",
     "https://link.coupang.com/a/jIjHOIyUvs", "work/shorts-20261223-evening/coupang/2-socks.png"),
    ("innovalance-insole", "이노벨런스 기능성 아치 쿠션 깔창", "차량·생활", 84, 9800, 60000, None, "일반배송",
     "https://link.coupang.com/a/jIjIDL0npA", "work/shorts-20261223-evening/coupang/3-insole.png"),
    ("rorobel-spray", "로로벨 구취제거 와와 센스 구강스프레이, 10ml, 3개", "뷰티·건강", 55, 16090, 36000, None, "로켓배송",
     "https://link.coupang.com/a/jIjJoYqUaO", "work/shorts-20261223-evening/coupang/4-spray.png"),
    ("benetton-kids-gloves", "베네통키즈 아동용 컬러풀 스키장갑", "겨울·방한", 51, 15900, 32500, None, "로켓배송",
     "https://link.coupang.com/a/jIjJ9joVVI", "work/shorts-20261223-evening/coupang/5-gloves.png"),
    ("senka", "센카 퍼펙트 휩 프레시 클렌징 폼, 100g, 3개", "뷰티·건강", 45, 14400, 26400, None, "로켓배송",
     "https://link.coupang.com/a/jHAi6yTA4W", "work/shorts-20261223-morning/coupang/1-senka.jpg"),
    ("vinylbag", "코멧 뽑아쓰는 분리수거 배접 비닐봉투, 100개, 100L", "차량·생활", 24, 10990, 14590, None, "로켓배송",
     "https://link.coupang.com/a/jHAlelHJoO", "work/shorts-20261223-morning/coupang/2-vinylbag.jpg"),
    ("scourer", "스카치브라이트 베이직 제로 스크래치 스펀지 수세미, 8개입, 1개", "주방·욕실", 58, 6990, 16900, None, "로켓배송",
     "https://link.coupang.com/a/jHAnPuy4Rw", "work/shorts-20261223-morning/coupang/3-scourer.jpg"),
    ("barleytea", "순작 유기농 한 잔 보리차 티백, 1.5g, 100개입, 2개", "먹거리", 35, 9940, 15360, None, "로켓배송",
     "https://link.coupang.com/a/jHAqvgwQbk", "work/shorts-20261223-morning/coupang/4-barley.jpg"),
    ("laserergloves", "라세르 스마트폰 터치 기모 스포츠 방한 장갑", "겨울·방한", 78, 8900, 40000, None, "일반배송",
     "https://link.coupang.com/a/jHAsLRdXB6", "work/shorts-20261223-morning/coupang/5-gloves.png"),
    ("mask", "타이탄워크 에어홀 안면 방한마스크 김서림방지 기모", "겨울·방한", 56, 18900, 42900, None, "일반배송",
     "https://link.coupang.com/a/jGKgzmpKGi", "work/shorts-20261222-evening/coupang/1-mask.jpg"),
    ("slidebox", "Kipnos 슬라이딩 리빙박스 옷장정리 슬라이딩 수납함 접이식 슬라이딩 옷정리트레이, 4개, 화이트", "정리·수납", 63, 18900, 51900, None, "일반배송",
     "https://link.coupang.com/a/jGKitBzFmu", "work/shorts-20261222-evening/coupang/2-box.jpg"),
    ("siliconetape", "몬스터겔 다용도 초강력 실리콘 양면테이프 30mm x 1m, 투명, 2개", "차량·생활", 49, 9990, 19800, None, "로켓배송",
     "https://link.coupang.com/a/jGKj28oA0W", "work/shorts-20261222-evening/coupang/3-tape.jpg"),
    ("lunchgim", "곰곰 광천 도시락김, 5g, 32개", "먹거리", 26, 9490, 12900, None, "로켓배송",
     "https://link.coupang.com/a/jGKloI4EaO", "work/shorts-20261222-evening/coupang/4-gim.jpg"),
    ("travelbag", "트립온 대용량 접이식 여행가방 보스턴백", "차량·생활", 86, 9800, 69000, None, "일반배송",
     "https://link.coupang.com/a/jGKmZRqbi8", "work/shorts-20261222-evening/coupang/5-bag.jpg"),
    ("debobbler", "구스페리 충전식 가정용 LED 보풀제거기, 아이보리, MC_LRM-001", "차량·생활", 76, 10710, 46330, None, "로켓배송",
     "https://link.coupang.com/a/jFM55jnHYy", "work/shorts-20261222-morning/coupang/1-debobbler.jpg"),
    ("highmoon", "하이뮨 프로틴 밸런스 액티브 오리지널, 250ml, 18개", "뷰티·건강", 17, 23240, 28000, None, "로켓배송",
     "https://link.coupang.com/a/jFM7wqIoOO", "work/shorts-20261222-morning/coupang/2-highmoon.jpg"),
    ("quiltpad", "보몽드 뉴쏘울 극세사 누빔패드, 화이트", "겨울·방한", 25, 16420, 21900, None, "로켓배송",
     "https://link.coupang.com/a/jFM8EA0FvU", "work/shorts-20261222-morning/coupang/3-quiltpad.jpg"),
    ("pinkfact", "에이지투웨니스 샤이닝드롭 에디션 핑크 팩트 12.5g 세트, 13호 화이트라떼, 1개", "뷰티·건강", 55, 19900, 45000, None, "로켓배송",
     "https://link.coupang.com/a/jFM9K4LZYa", "work/shorts-20261222-morning/coupang/4-pinkfact.jpg"),
    ("atojet", "아토젯 클렌징 주방 핸디형 + 헤드필터 3p + 바디필터 6p 세트, 1세트, 혼합색상", "주방·욕실", 62, 27200, 71800, None, "로켓배송",
     "https://link.coupang.com/a/jFNaEFSHzE", "work/shorts-20261222-morning/coupang/5-atojet.jpg"),
    ("cetaphil", "세타필 모이스춰라이징 크림, 550g, 1개", "뷰티·건강", 56, 13450, 30600, None, "로켓배송",
     "https://link.coupang.com/a/jEPuak6wY8", "work/shorts-20261221-afternoon/coupang/1-cetaphil.jpg"),
    ("draftfilm", "핀즈 외풍차단 비닐 창문 방풍비닐, 1개", "겨울·방한", 67, 14480, 45000, None, "일반배송",
     "https://link.coupang.com/a/jEPyYwWtoW", "work/shorts-20261221-afternoon/coupang/2-draftfilm.jpg"),
    ("slippers", "라이프란스 3중쿠션 면 층간소음 무소음 거실화, 블루, 핑크, 1세트", "겨울·방한", 53, 9880, 21300, None, "로켓배송",
     "https://link.coupang.com/a/jEPvzSmXYG", "work/shorts-20261221-afternoon/coupang/3-slippers.jpg"),
    ("sujebi", "이가자연면 쫄깃한 얼큰 김치수제비, 187g, 6개", "먹거리", 31, 11590, 16800, None, "일반배송",
     "https://link.coupang.com/a/jEPwGqo2gK", "work/shorts-20261221-afternoon/coupang/4-sujebi.jpg"),
    ("potclip", "포유어키친 스타우브 냄비보호클립 주물냄비 녹방지 코팅보호 필수템, 1세트, 반투명", "주방·욕실", 69, 6900, 22900, None, "일반배송",
     "https://link.coupang.com/a/jEPxLHZT6O", "work/shorts-20261221-afternoon/coupang/5-potclip.png"),
    ("heatunderwear", "1+1 히트포뮬러 초극세 기모 발열 내복 세트 (정품)", "겨울·방한", 66, 25970, 78000, None, "일반배송",
     "https://link.coupang.com/a/jEhbaNNM7M", "work/eomeona-picks/src/heatunderwear.png"),
    ("wintercap", "KC인증받은 한겨울 한파에도 끄떡없는 올탐 남자 방한 마스크 귀달이 군밤 털 모자", "겨울·방한", 4, 7170, 7470, None, "로켓배송",
     "https://link.coupang.com/a/jEima5L8BE", "work/eomeona-picks/src/wintercap.png"),
    ("earmuff", "K2 Safety 듀얼 방한 귀마개, FREE, 블랙그레이, 1개", "겨울·방한", 48, 7750, 15000, None, "로켓배송",
     "https://link.coupang.com/a/jEin10Lqy4", "work/eomeona-picks/src/earmuff.jpg"),
    ("hotinsole", "불곰하사 깔창핫팩 260mm, 30개", "겨울·방한", 23, 18990, 24700, None, "로켓배송",
     "https://link.coupang.com/a/jEipXfd0IC", "work/eomeona-picks/src/hotinsole.png"),
    ("vacupack", "코멧 의류용 압축팩 50 x 60 cm, 12개입, 1개", "정리·수납", 79, 7080, 34800, None, "로켓배송",
     "https://link.coupang.com/a/jEirsTlMGW", "work/eomeona-picks/src/vacupack.jpg"),
    ("cosmeticturn", "구디푸디 화장품 다용도 360도 회전형 정리함, 화이트, 1개", "정리·수납", None, 6420, None, None, "로켓배송",
     "https://link.coupang.com/a/jEisZeMTLM", "work/eomeona-picks/src/cosmeticturn.jpg"),
    ("slimdrawer", "코멧 국내생산 모던 슬림서랍장, 화이트, 3단", "정리·수납", 46, 13970, 26000, None, "일반배송",
     "https://link.coupang.com/a/jEiv8TIJ1E", "work/eomeona-picks/src/slimdrawer.jpg"),
    ("multtabbox", "마켓플랜 심플 멀티탭 정리함, 1개, 우드화이트", "정리·수납", 5, 9590, 10100, None, "일반배송",
     "https://link.coupang.com/a/jEixZtTtcq", "work/eomeona-picks/src/multtabbox.jpg"),
    ("shopcart", "홈플래닛 접이식 다용도 쇼핑카트 대형, 블랙, 1개", "정리·수납", 21, 17990, 22900, None, "일반배송",
     "https://link.coupang.com/a/jEizAkSmw8", "work/eomeona-picks/src/shopcart.jpg"),
    ("fridgebox", "가쯔 손잡이 멀티 냉장고 정리함, 반투명, 10개", "주방·욕실", 22, 9990, 12900, None, "로켓배송",
     "https://link.coupang.com/a/jEiuFBlPKS", "work/eomeona-picks/src/fridgebox.jpg"),
    ("spongedry", "헤인느 올스텐 자동 물빠짐 수세미 거치대, 1개, 스텐", "주방·욕실", 85, 8800, 59900, None, "로켓배송",
     "https://link.coupang.com/a/jEiA6nsKyG", "work/eomeona-picks/src/spongedry.png"),
    ("cornerrack", "강화유리 코너선반, 투명 + 크롬, 1개", "주방·욕실", None, 6730, None, None, "로켓배송",
     "https://link.coupang.com/a/jEi9JdHSjA", "work/eomeona-picks/src/cornerrack.jpg"),
    ("showerfilter", "코멧 홈 파워수압 필터 샤워기 본품 + 필터 2개입, 1개, 실버", "주방·욕실", 43, 5690, 10000, None, "일반배송",
     "https://link.coupang.com/a/jEiGxIR2Qu", "work/eomeona-picks/src/showerfilter.jpg"),
    ("kitchenmat", "국민발매트 3세대 2종세트 빨아쓰는 소프트 규조토 주방매트, 03.모란디블루", "주방·욕실", 68, 12800, 40000, None, "로켓배송",
     "https://link.coupang.com/a/jEiH4i98YC", "work/eomeona-picks/src/kitchenmat.png"),
    ("drainkit", "코멧 싱크대 배수구 거름망, 500개", "주방·욕실", 68, 4990, 15700, None, "로켓배송",
     "https://link.coupang.com/a/jEiJJq9bky", "work/eomeona-picks/src/drainkit.jpg"),
    ("locknlock", "락앤락 비스프리 모듈러 정사각 밀폐용기, 1개입, 4개", "주방·욕실", 61, 15900, 41000, None, "로켓배송",
     "https://link.coupang.com/a/jEiLd3zwm4", "work/eomeona-picks/src/locknlock.jpg"),
    ("frostcover", "탐사 차량용 성에방지 커버 블랙박스 앞유리용 눈덮개 + 보관용 가방(블랙박스 녹화가능)", "차량·생활", 30, 7590, 10900, None, "로켓배송",
     "https://link.coupang.com/a/jEiMSLFgoS", "work/eomeona-picks/src/frostcover.jpg"),
    ("magsafe", "아이엠듀 차량용 맥세이프 대시보드 헤드 거치대, 1개, 블랙", "차량·생활", 56, 5900, 13500, None, "일반배송",
     "https://link.coupang.com/a/jEiOxNlDAi", "work/eomeona-picks/src/magsafe.jpg"),
    ("cartrash", "다용도 멀티 포켓/차량용 휴지통, 1개", "차량·생활", 26, 6430, 8700, None, "일반배송",
     "https://link.coupang.com/a/jEiPZdnOc8", "work/eomeona-picks/src/cartrash.jpg"),
    ("trunkbox", "메이튼 스탠다드M 트렁크 정리함, 블랙", "차량·생활", 48, 8500, 16400, None, "로켓배송",
     "https://link.coupang.com/a/jEiRBoXYoC", "work/eomeona-picks/src/trunkbox.jpg"),
    ("washtub", "생활공작소 세탁조 크리너, 450g, 10개", "차량·생활", 50, 17960, 36200, None, "로켓배송",
     "https://link.coupang.com/a/jEiUHC9CfI", "work/eomeona-picks/src/washtub.jpg"),
    ("lintroller", "코멧 사선컷팅 테이프 클리너 핸들 + 거치대 + 리필 10개 (16cm x 12m), 1개", "차량·생활", 20, 12670, 15900, None, "로켓배송",
     "https://link.coupang.com/a/jEiWvYHuMe", "work/eomeona-picks/src/lintroller.jpg"),
    ("footfile", "바렌 양면 스테인레스 발각질제거기, 1개입, 1개", "뷰티·건강", 28, 17900, 25000, None, "로켓배송",
     "https://link.coupang.com/a/jEiXUPn6f6", "work/eomeona-picks/src/footfile.png"),
    ("hotpack", "힐링팩토리 핫워터 충전식 온수찜질기, OR-50R1, 자주색", "뷰티·건강", 18, 13800, 16900, None, "일반배송",
     "https://link.coupang.com/a/jEi51wk6AC", "work/eomeona-picks/src/hotpack.jpg"),
    ("kneebrace", "삼후 무릎보호대, 2개, 블랙", "뷰티·건강", 45, 13600, 24900, None, "로켓배송",
     "https://link.coupang.com/a/jEi7JUJuRE", "work/eomeona-picks/src/kneebrace.png"),
    ("closetbox", "아쿠아던 스틸프레임 패브릭 리빙박스 전면투명창 접이식 이불 옷 대용량 수납함, 그레이, 2개 (66L)", "정리·수납", 26, 10590, 14390, None, "무료배송",
     "https://link.coupang.com/a/jEepgX9WPQ", "work/shorts-20261221-closet/product_imgs/p1.png"),
    ("xmasball", "크리스마스 워터볼 스노우볼 산타 트리 무드등 (8.9 x 4.1 x 14.6 cm, 1개)", "겨울·방한", 69, 5690, 18900, None, "로켓배송",
     "https://link.coupang.com/a/jD8rW2Q0GG", "work/shorts-20261221-morning/coupang/1-xmasball.png"),
    ("velvetblanket", "MANTU 사계절용 밀크 벨벳 극세사 담요", "겨울·방한", 68, 8500, 26730, None, "일반배송",
     "https://link.coupang.com/a/jD8tEkd4Fw", "work/shorts-20261221-morning/coupang/2-blanket.png"),
    ("acvsoda", "클룹 애사비소다 오리지널 탄산음료, 500ml, 12개", "먹거리", 68, 11200, 36000, None, "로켓배송",
     "https://link.coupang.com/a/jD8uXci9rU", "work/shorts-20261221-morning/coupang/3-acv.png"),
    ("illiyoon", "일리윤 세라마이드 아토 6.0 탑투토 바디워시 무향, 1L, 1개", "뷰티·건강", 50, 11940, 23900, None, "로켓배송",
     "https://link.coupang.com/a/jD8vZ31OBU", "work/shorts-20261221-morning/coupang/4-illiyoon.png"),
    ("wilco-stand", "윌코 2단 높이조절 360도 회전식 태블릿 거치대, 화이트, 1개, WS-1", "디지털·가전", 74, 8510, 33400, None, "로켓배송",
     "https://link.coupang.com/a/jD8w4AMbmK", "work/shorts-20261221-morning/coupang/5-wilco.png"),
    ("petbath", "뽀송댕 강아지 목욕 거치대 접이식 반려동물 샤워 해먹 (드라이·발톱관리, 뽀송 그레이)", "차량·생활", 70, 19600, 67000, None, "일반배송",
     "https://link.coupang.com/a/jDaajPO6O4", "work/shorts-20261220-afternoon/coupang/1-petbath.png"),
    ("humidifier", "NICESUN 대용량 스마트 가습기 UV 살균 자동 습도 조절 2 in 1 디퓨저 겸용 8L, 화이트, H10", "디지털·가전", 78, 56900, 269900, None, "일반배송",
     "https://link.coupang.com/a/jDablV9v88", "work/shorts-20261220-afternoon/coupang/2-humidifier.png"),
    ("tsubaki", "츠바키 프리미엄 볼륨 앤 리페어 샴푸, 2개, 450ml", "뷰티·건강", 39, 13820, 23000, None, "일반배송",
     "https://link.coupang.com/a/jDacfs2hBk", "work/shorts-20261220-afternoon/coupang/3-tsubaki.png"),
    ("rookiegloves", "르까프 겨울 스포츠 3M 터치 스키장갑 양손착용 세트 LE6O011BLK, 블랙, 1세트", "겨울·방한", 75, 6000, 24000, None, "로켓배송",
     "https://link.coupang.com/a/jDadcvQTlI", "work/shorts-20261220-afternoon/coupang/4-gloves.png"),
    ("homluxbox", "HOMLUX 홈 대용량 수납 완전 투명 방수 프리미엄 와이어 리빙박스, 1세트, 화이트", "정리·수납", 55, 26500, 59000, None, "일반배송",
     "https://link.coupang.com/a/jDad3hIuwC", "work/shorts-20261220-afternoon/coupang/5-storage.png"),
    ("unicore-cream", "뉴트리션 크림 유니앤코어 딥 리페어 액티베이팅 리프팅 미백 기능성 크림 30ml, 1개", "뷰티·건강", 70, 41810, 141000, None, "일반배송",
     "https://link.coupang.com/a/jCtlo3tXl6", "work/shorts-20261220-morning/coupang/1-cream.png"),
    ("fineart-padding", "FINE ART 남성용 슬림핏 경량 패딩 점퍼 심플한 스탠드 칼라 데일리 보온 자켓 아우터 3컬러", "겨울·방한", 69, 19800, 63900, None, "일반배송",
     "https://link.coupang.com/a/jCthj3uGoS", "work/shorts-20261220-morning/coupang/2-padding.png"),
    ("aimiri-dress", "아이미리 베라 가을겨울 이너용 슬림 니트 롱원피스", "겨울·방한", 67, 19855, 60800, None, "로켓직구",
     "https://link.coupang.com/a/jCtj1JjMbI", "work/shorts-20261220-morning/coupang/3-dress.jpg"),
    ("crinstick", "스카치브라이트 3M 스카치 브라이트 향기톡톡 크린스틱 라벤더 리필 5개입, 핑크, 4개", "주방·욕실", 65, 12900, 37200, None, "로켓배송",
     "https://link.coupang.com/a/jCtmpia1y8", "work/shorts-20261220-morning/coupang/4-crinstick.png"),
    ("sesameoil", "오뚜기옛날 참기름, 500ml, 12개", "먹거리", None, 68910, None, None, "로켓배송",
     "https://link.coupang.com/a/jCtnH76vL2", "work/shorts-20261220-morning/coupang/5-sesame.jpg"),
    ("maskra", "달바 화이트 트러플 너리싱 트리트먼트 마스크 25ml, 5개입, 4개", "뷰티·건강", 70, 29900, 100000, None, "로켓배송",
     "https://link.coupang.com/a/jBvH5YiKuy", "work/shorts-20261219-afternoon/coupang/1-maskra.png"),
    ("mindknit", "마인드브릿지 남성용 하프터틀넥 니트 MAKT71C1", "겨울·방한", 68, 18700, 59900, None, "로켓배송",
     "https://link.coupang.com/a/jBvI2j0ngO", "work/shorts-20261219-afternoon/coupang/2-knit.png"),
    ("ginger", "이엔푸드 백초생강, 1.3kg, 6개", "먹거리", None, 12000, None, None, "로켓배송",
     "https://link.coupang.com/a/jBvJPu3CdU", "work/shorts-20261219-afternoon/coupang/3-ginger.png"),
    ("cushion", "조은마음 의자 등받이 쿠션 허리 받침대 사무실 차량용, 딥블랙 더블스트랩", "차량·생활", 66, 9980, 29800, None, "일반배송",
     "https://link.coupang.com/a/jBvKHVXBCe", "work/shorts-20261219-afternoon/coupang/4-cushion.png"),
    ("gatkimchi", "[원조 1위] 국내산 전라도 함평 전통 갓김치, 1박스, 1kg", "먹거리", 65, 9700, 28500, None, "일반배송",
     "https://link.coupang.com/a/jBvLxJbD76", "work/shorts-20261219-afternoon/coupang/5-gatkimchi.png"),
    ("pillow", "숙면예감 대형 메밀 사각배개, 회색, 1개", "차량·생활", 53, 15900, 33900, None, "로켓배송",
     "https://link.coupang.com/a/jAOJJAUm2S", "work/shorts-20261219-morning/coupang/1-pillow.png"),
    ("tangerine", "산지직송 제주 고당도 조생귤 감귤, 갓따온 로얄과 3kg (내외)", "먹거리", 68, 8900, 28500, None, "로켓배송",
     "https://link.coupang.com/a/jAEZiS14jA", "work/shorts-20261219-batch/product/tangerine.png"),
    ("privacyfilm", "연화삼월 갤럭시 사생활보호 강화유리 액정보호필름 2개 (부착 가이드·지문방지)", "디지털·가전", 70, 12800, 42800, None, "일반배송",
     "https://link.coupang.com/a/jzQv3r5xG8", "downloads/coupang-evening-20261218/1-privacyfilm.png"),
    ("sanitizer", "랩신 V3 손소독 티슈 캡형, 60개입, 6개", "차량·생활", 69, 23900, 77400, None, "로켓배송",
     "https://link.coupang.com/a/jzQye84gsm", "downloads/coupang-evening-20261218/2-sanitizer.png"),
    ("waterprooftape", "맥티온 누수 보수 초강력 방수 테이프, 투명, 1개", "차량·생활", 69, 7900, 25900, None, "일반배송",
     "https://link.coupang.com/a/jzQy19yQdU", "downloads/coupang-evening-20261218/3-waterprooftape.png"),
    ("neckwarmer", "디발라 겨울 니트 넥워머 (여성·남자 목토시)", "겨울·방한", 68, 8050, 25800, None, "일반배송",
     "https://link.coupang.com/a/jzQzRo9XVc", "downloads/coupang-evening-20261218/4-neckwarmer.png"),
    ("spoon", "휘슬러 에센 레드 실리콘 볶음스푼, 혼합 색상, 1개", "주방·욕실", 71, 15990, 56000, None, "로켓배송",
     "https://link.coupang.com/a/jzQAR7zmCa", "downloads/coupang-evening-20261218/5-spoon.png"),
    ("workpants", "프라임스톤 남자 기모 작업복 바지 (겨울 카고 조거팬츠)", "겨울·방한", 67, 13270, 40900, None, "로켓배송",
     "https://link.coupang.com/a/jzb0Fe8bmu", "downloads/coupang-morning-20261218/1-workpants.png"),
    ("vacuum", "클래파 DC모터 다용도 미니 핸디형 무선청소기, 네이비 (BVC-H10)", "디지털·가전", 50, 29500, 59900, None, "로켓배송",
     "https://link.coupang.com/a/jzb12ddrR6", "downloads/coupang-morning-20261218/2-vacuum.png"),
    ("razor", "쉬크 하이드로5 오리지널 면도기 핸들 + 날 13p + 커버 세트", "뷰티·건강", 26, 19900, 26900, None, "로켓배송",
     "https://link.coupang.com/a/jzb20BBIPY", "downloads/coupang-morning-20261218/3-razor.png"),
    ("softener", "스너글 초고농축 섬유유연제 오리지널 허거블 코튼 리필, 2.6L, 1개", "차량·생활", 61, 8990, 23400, None, "로켓배송",
     "https://link.coupang.com/a/jzb4rgTwMC", "downloads/coupang-morning-20261218/4-softener.png"),
    ("soymilk", "완전두유 검은콩 검은참깨 고칼슘, 190ml, 24개", "먹거리", 49, 7800, 15360, None, "로켓배송",
     "https://link.coupang.com/a/jzb5zvZd0e", "downloads/coupang-morning-20261218/5-soymilk.png"),
    ("windvinyl", "핀즈 외풍차단 비닐 창문 방풍비닐 2M×2M, 1개", "겨울·방한", 67, 14480, 45000, None, "일반배송",
     "https://link.coupang.com/a/jyfM0NYK6e", "downloads/coupang-evening-20261217/1-windvinyl.png"),
    ("knifesharpener", "에이츠벨 칼갈이 업소용 가정용 칼가는 도구, 블랙, 1개", "주방·욕실", 70, 5600, 18900, None, "일반배송",
     "https://link.coupang.com/a/jyfNGYC0po", "downloads/coupang-evening-20261217/2-knifesharpener.png"),
    ("christmasballoon", "러블리팜 LED 크리스마스 매직벌룬 + 아크릴 트리 세트", "겨울·방한", 67, 23370, 71820, None, "로켓배송",
     "https://link.coupang.com/a/jyfOtEVqUu", "downloads/coupang-evening-20261217/3-christmasballoon.png"),
    ("nitrilegloves", "코멧 니트릴장갑 블랙, L, 1개", "차량·생활", 67, 25990, 79800, None, None,
     "https://link.coupang.com/a/jyfPjmW4D6", "downloads/coupang-evening-20261217/4-nitrilegloves.png"),
    ("backbrace", "크로스메디컬 의료용 1등급 허리보호대, 1개", "뷰티·건강", 66, 19800, 58900, None, "일반배송",
     "https://link.coupang.com/a/jyfQf5JPoG", "downloads/coupang-evening-20261217/5-backbrace.png"),
    ("ahc", "AHC 리뉴에이지 토탈 4종 + 아이크림 20ml 기프트 세트", "뷰티·건강", 79, 33400, 160000, None, "로켓배송",
     "https://link.coupang.com/a/jwBC0AfIPs", "downloads/coupang-evening-20261216-3.png"),
    ("knit", "아이미리 베라 하프지퍼 페어아일 패턴 여성 니트", "겨울·방한", 69, 17900, 57800, None, "일반배송",
     "https://link.coupang.com/a/jwBEgfWTa8", "downloads/coupang-evening-20261216-4.png"),
    ("band", "대일밴드 아쿠아뉴 방수형 밴드, 80개입, 2개", "차량·생활", 65, 10940, 31800, None, "로켓배송",
     "https://link.coupang.com/a/jwBFElFYPs", "downloads/coupang-evening-20261216-5.png"),
    ("newcare", "뉴케어 올프로틴 고소한맛, 245ml, 24개", "뷰티·건강", 56, 34650, 79200, None, "로켓배송",
     "https://link.coupang.com/a/jxyWQ90l1o", "downloads/coupang-morning-20261217-4.png"),
    ("footwarmer", "리빙공식 부착형 발난로 따뜻 핫팩 29.9g 2p, 30개", "겨울·방한", 61, 9690, 25000, None, "로켓배송",
     "https://link.coupang.com/a/jxyYaBKh08", "downloads/coupang-morning-20261217-5.png"),
    ("gomtang", "비비고 한우사골곰탕, 500g, 20개", "먹거리", 68, 22100, 70000, None, "로켓배송",
     "https://link.coupang.com/a/jwBAmwwrkG", "downloads/coupang-evening-20261216-1.png"),
    ("coke", "코카콜라 오리지널, 190ml, 30개", "먹거리", 38, 13480, 21900, None, "로켓배송",
     "https://link.coupang.com/a/jwBBMablEy", "downloads/coupang-evening-20261216-2.png"),
    ("electricblanket", "한일의료기 탄소열선 고급 전기요 HL-D205(25), 북극곰, M (100×180cm)", "겨울·방한", 64, 27900, 79500, None, "로켓배송",
     "https://link.coupang.com/a/jvTT7vqxgb", "downloads/coupang-20261216/1-electric-blanket.png"),
    ("laundry", "액츠 퍼펙트 실내건조 액상세제 프레시 플로럴향, 3.2L, 1개", "차량·생활", 55, 7950, 17900, None, "로켓배송",
     "https://link.coupang.com/a/jvTVy015jw", "downloads/coupang-20261216/2-laundry.png"),
    ("handcream", "카밀 핸드 앤 네일 크림 클래식, 100ml, 3개", "뷰티·건강", 64, 7740, 21600, None, "로켓배송",
     "https://link.coupang.com/a/jvTX4fxAUC", "downloads/coupang-20261216/3-handcream.png"),
    ("gloves", "이지하임 남녀공용 겨울 니트 털 방한 장갑 2켤레 세트", "겨울·방한", 74, 10000, 39800, None, "일반배송",
     "https://link.coupang.com/a/jvT1hRu0Ie", "downloads/coupang-20261216/4-gloves.png"),
    ("lunchbox", "피크르 304 스테인리스 보온도시락통 (1,100ml, 가방 포함)", "주방·욕실", 74, 17800, 70000, None, "일반배송",
     "https://link.coupang.com/a/jvT3jY59kO", "downloads/coupang-20261216/5-lunchbox.png"),
    ("febreze", "페브리즈 항균플러스 섬유탈취제 깨끗한향 본품, 360ml, 3개", "차량·생활", 37, 11990, 19100, None, "로켓배송",
     "https://link.coupang.com/a/ju4LheCPRY", "downloads/coupang-febreze-20261215.png"),
    ("sinkshelf", "키루에 싱크대 하부장 2단 슬라이딩 수납선반, 블랙, 1개", "정리·수납", 73, 15900, 60000, None, "일반배송",
     "https://link.coupang.com/a/jufqTqAyFo", "downloads/coupang-daily-20261215-4.png"),
    ("grayhair", "모에타 흰머리닷컴 새치 커버 스틱 3.5g, 흑색, 1개", "뷰티·건강", None, 5720, None, "역대최저", "로켓배송",
     "https://link.coupang.com/a/jwRCuoS8s0", "downloads/coupang-grayhair-20261216.png"),
]

# 세상만물 직접 판매 (쿠팡 윙, 2026-12-27 기준 40종 — SSMW-041·042·043 추가 반영)
SSMW = [
    ("ssmw-041", "H-씽크인선반 폭조절 싱크대 하부장 정리 선반 (그레이, 64~116cm)", "주방·욕실", 26800,
     "https://www.coupang.com/vp/products/9887138774?itemId=29624236987&vendorItemId=96525631776",
     "work/sesang-manmul/images/coupang/p43_main_1000.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13979073582"),
    ("ssmw-042", "액막이 우드 명태 도어벨 2size (작은 물고기 9,000원 / 큰 물고기 9,500원)", "차량·생활", 9000,
     "https://www.coupang.com/vp/products/9717935773?itemId=29080040072&vendorItemId=96525642400",
     "work/sesang-manmul/images/coupang/p44_main_1000.jpg",
     None),
    ("ssmw-043", "H-참튼튼압연도마선반 걸이식 식기건조대 (스테인리스, 85x25x30cm)", "주방·욕실", 34900,
     "https://www.coupang.com/vp/products/9653663303?itemId=28855266963&vendorItemId=96525649760",
     "work/sesang-manmul/images/coupang/p45_main_1000.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13979086531"),
    ("ssmw-038", "크리미 이동식 트롤리 빨래바구니 대용량 세탁바구니 틈새수납 (크림, 48x27x52cm)", "정리·수납", 18000,
     "https://www.coupang.com/vp/products/9568438209?itemId=28557796012&vendorItemId=96523617429",
     "work/sesang-manmul/images/coupang/p40_main_1000.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13977496107"),
    ("ssmw-039", "대리석 일자선반 화이트 인조대리석 욕실 벽선반 (60x12cm)", "주방·욕실", 44900,
     "https://www.coupang.com/vp/products/9886470752?itemId=29622064647&vendorItemId=96523629742",
     "work/sesang-manmul/images/coupang/p41_main_1000.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13977482112"),
    ("ssmw-040", "대리석 이단코너선반 인조대리석 2단 욕실 모서리 선반 (24x24x25cm)", "주방·욕실", 44200,
     "https://www.coupang.com/vp/products/9886474573?itemId=29622077717&vendorItemId=96523641872",
     "work/sesang-manmul/images/coupang/p42_main_1000.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13977485659"),
    ("ssmw-035", "MK 일단수건선반 스테인리스 욕실 수건걸이 선반 (56.5x22.5cm)", "주방·욕실", 25900,
     "https://www.coupang.com/vp/products/9885853978?itemId=29619944988&vendorItemId=96521636428",
     "work/sesang-manmul/images/coupang/p37_main_1000.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13975967379"),
    ("ssmw-036", "리브리움 이동식 투명 슬림트롤리 3단 틈새 수납 카트 (36x12.5x67cm)", "정리·수납", 26900,
     "https://www.coupang.com/vp/products/9885857402?itemId=29619959396&vendorItemId=96521649054",
     "work/sesang-manmul/images/coupang/p38_main_1000.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13975972678"),
    ("ssmw-037", "자석 2단 너비조절 신발 정리대 수납독존 (무타공, 그레이·아이보리)", "정리·수납", 13600,
     "https://www.coupang.com/vp/products/9857932565?itemId=29525979002&vendorItemId=96521661449",
     "work/sesang-manmul/images/coupang/p39_main_1000.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13975982923"),
    ("ssmw-032", "MK AL 욕실코너선반 알루미늄 모서리 삼각선반 (실버, 24.5x24.5cm)", "주방·욕실", 29900,
     "https://www.coupang.com/vp/products/9802071584?itemId=29351853843&vendorItemId=96519267373",
     "work/sesang-manmul/images/coupang/p34_main_1000.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13975942864"),
    ("ssmw-033", "MK 스텐코너선반 스테인리스 욕실 모서리 삼각선반 (24.5x24.5cm)", "주방·욕실", 36900,
     "https://www.coupang.com/vp/products/9699270633?itemId=29013724120&vendorItemId=96519288355",
     "work/sesang-manmul/images/coupang/p35_main_1000.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13975959544"),
    ("ssmw-034", "MK 스텐일자선반 600 스테인리스 욕실 벽선반 (60x12cm)", "주방·욕실", 38900,
     "https://www.coupang.com/vp/products/6487046815?itemId=27792868197&vendorItemId=96519308878",
     "work/sesang-manmul/images/coupang/p36_main_1000.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13975963867"),
    ("ssmw-030", "도자기 커피 드리퍼 세라믹 핸드드립 필터 종이 필터 없이 쓰는 커피 여과기 차 거름망 겸용 (핑크)", "주방·욕실", 13900,
     "https://www.coupang.com/vp/products/9884429479?itemId=29614906800&vendorItemId=96517174017",
     "work/sesang-manmul/images/coupang/p32_main_1000.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13972242120"),
    ("ssmw-031", "비누 그라인더 원터치 가루 비누 디스펜서 고체 비누 갈이 무타공 벽걸이 받침대 (화이트)", "주방·욕실", 19900,
     "https://www.coupang.com/vp/products/8859079908?itemId=25831348872&vendorItemId=96517188272",
     "work/sesang-manmul/images/coupang/p33_main_1000.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13972253504"),
    ("ssmw-027", "H-다용도사각선반 3단 스테인리스 욕실 수납 선반 (화이트, 46×25×58cm)", "주방·욕실", 26900,
     "https://www.coupang.com/vp/products/9374199549?itemId=27364462924&vendorItemId=96516280046",
     "work/sesang-manmul/images/coupang/p29_main_1000.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13975933503"),
    ("ssmw-028", "H-다용도사각선반 4단 스테인리스 욕실 수납 선반 (화이트, 46×25×83cm)", "주방·욕실", 32100,
     "https://www.coupang.com/vp/products/9766704523?itemId=29232370363&vendorItemId=96516306217",
     "work/sesang-manmul/images/coupang/p30_main_1000.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13975937872"),
    ("ssmw-029", "H-슬라이드씽크선반 600 부착식 식기건조대 물받이 (스테인레스 스틸)", "주방·욕실", 23800,
     "https://www.coupang.com/vp/products/9047586099?itemId=26553250573&vendorItemId=96516329471",
     "work/sesang-manmul/images/coupang/p31_main_1000.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13976049036"),
    ("ssmw-022", "H-다용도사각선반 2단 스테인리스 욕실 수납 선반 (화이트, 2단)", "주방·욕실", 23900,
     "https://www.coupang.com/vp/products/9883305697?itemId=29611300654&vendorItemId=96513842019",
     "work/sesang-manmul/images/coupang/p24_main_1000.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13975927487"),
    ("ssmw-024", "슬라이딩 양념통 세트 상부장 주방 양념통 정리대 6구 (본체+양념통 6개)", "주방·욕실", 19900,
     "https://www.coupang.com/vp/products/9883313713?itemId=29611322077&vendorItemId=96513861539",
     "work/sesang-manmul/images/coupang/p26_main_1000.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13976008997"),
    ("ssmw-025", "전자레인지 덮개 받침대 세트 국산 음식덮개 (화이트)", "주방·욕실", 8900,
     "https://www.coupang.com/vp/products/9883321372?itemId=29611341165&vendorItemId=96513878752",
     "work/sesang-manmul/images/coupang/p27_main_1000.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13976027660"),
    ("ssmw-026", "H-씽크선반 풀세트 600 부착식 상부장 식기건조대 (스테인레스 스틸)", "주방·욕실", 22900,
     "https://www.coupang.com/vp/products/9883943631?itemId=29613319604&vendorItemId=96515725205",
     "work/sesang-manmul/images/coupang/p28_main_1000.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13976040166"),
    ("ssmw-021", "극세사 안경닦이 클리너 100매 2개 세트 200매 (4컬러 혼합, 15×18cm)", "차량·생활", 10380,
     "https://www.coupang.com/vp/products/9882477657?itemId=29608873670&vendorItemId=96511630958",
     "work/sesang-manmul/images/coupang/p23_main_1000.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13967678338"),
    ("ssmw-020", "볼케이노 불멍 미니 가습기 무드등 V19 (화이트, DC 5V·12W)", "디지털·가전", 25020,
     "https://www.coupang.com/vp/products/7573146439?itemId=19976394150&vendorItemId=96511607806",
     "work/sesang-manmul/images/coupang/p22_main_1000.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13967662052"),
    ("ssmw-019", "자동개폐 유리 오일병 3p 세트 600ml 양념통 (블랙)", "주방·욕실", 16450,
     "https://www.coupang.com/vp/products/9793909906?itemId=29324032137&vendorItemId=96511573475",
     "work/sesang-manmul/images/coupang/p21_main_1000.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13967637876"),
    ("ssmw-018", "싱크대 2기능 주방용 필터헤드 (주방·세면대 겸용)", "주방·욕실", 12420,
     "https://www.coupang.com/vp/products/9378384548?itemId=27840995766&vendorItemId=96511525590",
     "work/sesang-manmul/images/coupang/p20_main_1000.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13967615428"),
    ("ssmw-017", "포근한 밍크 극세사 수면바지 2장 세트 남녀공용 겨울 홈웨어 파자마 6color", "겨울·방한", 11210,
     "https://www.coupang.com/vp/products/9881468551?itemId=29605778729&vendorItemId=96508744065",
     "work/sesang-manmul/images/coupang/p19_main_1000.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13966767074"),
    ("ssmw-014", "겨울 꽈배기 극세사 수면잠옷 남녀공용 상하세트 홈웨어 파자마 3color (핑크·그레이·화이트)", "겨울·방한", 13990,
     "https://www.coupang.com/vp/products/9880721676?itemId=29603474923&vendorItemId=96506591699",
     "work/sesang-manmul/images/coupang/p17_main_1000.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13966725755"),
    ("ssmw-015", "이동식 수납 트롤리 3단 4단 바퀴 달린 선반 카트 (화이트·블랙, 15,310원~)", "정리·수납", 15310,
     "https://www.coupang.com/vp/products/9880727537?itemId=29603491264&vendorItemId=96506606572",
     "work/sesang-manmul/images/coupang/p16_main_1000.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13966739914"),
    ("ssmw-016", "실리콘 싱크대 물빠짐 식기건조매트 주방 드라잉매트 42x31cm (그레이, 대형)", "주방·욕실", 12900,
     "https://www.coupang.com/vp/products/9880735035?itemId=29603512277&vendorItemId=96506625709",
     "work/sesang-manmul/images/coupang/p18_main_1000.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13966756253"),
    ("ssmw-09", "제주도 타이벡 감귤 5kg 대과 (제주산 노지 조생감귤)", "먹거리", 10200,
     "https://www.coupang.com/vp/products/9880205037?itemId=29601899039&vendorItemId=96505121535",
     "work/sesang-manmul/images/coupang/p11_main_1000.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13966669663"),
    ("ssmw-10", "제주도 타이벡 감귤 10kg 대과 (제주산 노지 조생감귤)", "먹거리", 13500,
     "https://www.coupang.com/vp/products/9880215404?itemId=29601923971&vendorItemId=96505144302",
     "work/sesang-manmul/images/coupang/p12_main_1000.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13966679997"),
    ("ssmw-11", "히트가드 기모 조거팬츠 남녀공용 겨울 방한 밴딩 작업복 트레이닝 바지 (6color, 9,530원~)", "겨울·방한", 9530,
     "https://www.coupang.com/vp/products/9248486750?itemId=27353234395&vendorItemId=96505167399",
     "work/sesang-manmul/images/coupang/p13_main_1000.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13966710389"),
    ("ssmw-01", "무선 전동 청소솔 6종 브러쉬 세트 (3단 길이조절·IPX7)", "차량·생활", 28220,
     "https://www.coupang.com/vp/products/9879273009?itemId=29598922172&vendorItemId=96502308061",
     "work/sesang-manmul/images/coupang/p1_main_1000.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13966553856"),
    ("ssmw-02", "USB 온열 방석 38×38cm (4색, 21,870원~)", "겨울·방한", 21870,
     "https://www.coupang.com/vp/products/9812357762?itemId=29386467245&vendorItemId=96502300119",
     "work/sesang-manmul/images/coupang/p2_main_1000.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13966566606"),
    ("ssmw-03", "무선 충전식 초음파 클린머신 (안경·시계·귀금속 세척, 45kHz, 18,340원~)", "디지털·가전", 18340,
     "https://www.coupang.com/vp/products/9879641688?itemId=29600132167&vendorItemId=96503436720",
     "work/sesang-manmul/images/coupang/p4_main_1000.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13966585356"),
    ("ssmw-04", "차량용·데스크 미니 무선 핸디 청소기 (4500Pa·3000mAh, 2in1, 26,970원~)", "차량·생활", 26970,
     "https://www.coupang.com/vp/products/9440121606?itemId=28076771784&vendorItemId=96503504850",
     "work/sesang-manmul/images/coupang/p6_main_1000.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13966613895"),
    ("ssmw-05", "미니멀라이프 2단 스틸 스탠드 행거 (수납형 선반행거, 2color, 15,310원~)", "정리·수납", 15310,
     "https://www.coupang.com/vp/products/6909292149?itemId=23558620433&vendorItemId=96504226162",
     "work/sesang-manmul/images/coupang/p7_main_1000.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13966627207"),
    ("ssmw-06", "높이조절 소파·침대 사이드 보조 테이블 (360도 회전, 4color, 17,340원~)", "정리·수납", 17340,
     "https://www.coupang.com/vp/products/9597679863?itemId=28651379545&vendorItemId=96504234411",
     "work/sesang-manmul/images/coupang/p8_main_1000.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13966636125"),
    ("ssmw-07", "1.18L 대용량 스텐 텀블러 (빨대·손잡이, 8color, 11,360원~)", "주방·욕실", 11360,
     "https://www.coupang.com/vp/products/8919780091?itemId=26064258614&vendorItemId=96504246857",
     "work/sesang-manmul/images/coupang/p9_main_1000.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13966648283"),
    ("ssmw-08", "남성 겨울 기모양말 10켤레 (한파 방한 중목, 5color)", "겨울·방한", 10710,
     "https://www.coupang.com/vp/products/9879912813?itemId=29600990929&vendorItemId=96504257972",
     "work/sesang-manmul/images/coupang/p10_main_1000.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13966657019"),
]

# 알리익스프레스 제휴 (2026-12-19 오후)
ALI = [
    ("ali-stainless-washbasin-hook", "스테인리스 세면대 대야 걸이 (무타공 · 1/2/4/6Pcs · 주방·욕실 · 대야·행주 걸이)", "주방·욕실", None, 2480, 5061, "알리", "무료배송",
     "https://s.click.aliexpress.com/e/_c4MCacO8", "work/shorts-20261229-morning/ali/ali-washbasin-hook.png"),
    ("ali-hanging-cup-drying-rack", "행잉 컵 건조 걸이대 (물병·머그컵 걸이 · 후크 포함 · 주방·욕실 수납)", "주방·욕실", None, 2120, 4224, "알리", "무료배송",
     "https://s.click.aliexpress.com/e/_c3VARcjQ", "work/shorts-20261229-morning/ali/ali-cup-drying-rack.png"),
    ("ali-magnetic-curtain-clips", "강력 자석 커튼 집게 (암막커튼 빛샘 방지 · 못 없이 설치 · 2·4·10쌍 · 스테인리스)", "주방·욕실", None, 2780, 5792, "알리", "무료배송",
     "https://s.click.aliexpress.com/e/_c4LEQHgG", "work/shorts-20261228-evening/ali/ali-curtainclips.png"),
    ("ali-u-shaped-slipper-rack", "U자형 슬리퍼 걸이 (무타공 벽걸이 · 욕실 배수 · ABS · 화이트·블랙 · 1~4PCS)", "주방·욕실", None, 2200, 4385, "알리", "무료배송",
     "https://s.click.aliexpress.com/e/_c3pHDPBa", "work/shorts-20261228-evening/ali/ali-slipperrack.png"),
    ("ali-reusable-carpet-antislip-pads", "미끄럼 방지 카펫 러그 패드 (4/8개 · 재사용 · 모서리 말림·밀림 방지 · 블랙·그레이)", "주방·욕실", None, 2300, 2340, "알리", "무료배송",
     "https://s.click.aliexpress.com/e/_c4dXYTg4", "work/shorts-20261228-morning/ali/ali-carpet.png"),
    ("ali-stainless-drain-basket-hanging", "스테인리스 싱크대 걸이 배수 바구니 (1/2개 · 행잉 거치대 · 주방·욕실 수납)", "주방·욕실", None, 2060, 2086, "알리", "무료배송",
     "https://s.click.aliexpress.com/e/_c2xjevze", "work/shorts-20261228-morning/ali/ali-drain.png"),
    ("ali-ugreen-wireless-mouse-bt5", "UGREEN 무선 마우스 블루투스 5.0 (4000DPI · 6버튼 · 무소음 · 2.4G/블루투스 · 맥북·태블릿·노트북)", "디지털·가전", None, 13594, 15444, "알리", "무료배송",
     "https://s.click.aliexpress.com/e/_c3W8IGCC", "work/shorts-20261227-evening/ali/ali-mouse.png"),
    ("ali-kitchen-glove-holder", "주방 고무장갑 걸이 홀더 (벽걸이 접착식 · 설거지 장갑·행주 걸이 · 1pc/4pcs · 블랙·화이트)", "주방·욕실", None, 2200, 4488, "알리", "무료배송",
     "https://s.click.aliexpress.com/e/_c2IwXcso", "work/shorts-20261227-evening/ali/ali-glove.png"),
    ("ali-microfiber-cleaning-cloths", "극세사 청소 타월 (25x25cm · 5~50개 · 세차·유리·차량용 · 재사용 가능)", "주방·욕실", None, 2320, 2327, "알리", "무료배송",
     "https://s.click.aliexpress.com/e/_c3CsKV08", "work/shorts-20261227-morning/ali/ali-cloths.png"),
    ("ali-motion-sensor-led-light", "무선 충전식 모션 센서 LED 조명 (10~50cm · Type-C · 웜/쿨화이트 · 옷장·계단·주방)", "디지털·가전", None, 2080, 2185, "알리", "무료배송",
     "https://s.click.aliexpress.com/e/_c3ZDrPKg", "work/shorts-20261227-morning/ali/ali-sensorlight.png"),
    ("ali-scale-storage-rack", "체중계 보관 거치대 (바닥 세워 꽂는 체중계 스탠드 · 블랙·화이트 · PP 방수 · 조립 불필요)", "주방·욕실", None, 2320, 4735, "알리", "무료배송",
     "https://s.click.aliexpress.com/e/_c3I97jjU", "work/shorts-20261226-evening/ali/ali-scalerack.png"),
    ("ali-traceless-elastic-belt", "흔적 없는 이너 엘라스틱 벨트 (3cm 폭 · 남녀공용 · 블루·커피·블랙)", "생활", None, 1598, 1702, "알리", "무료배송",
     "https://s.click.aliexpress.com/e/_c2utI33y", "work/shorts-20261226-evening/ali/ali-belt.png"),
    ("ali-fan-dust-brush", "선풍기 먼지제거 브러시 (구부러지는 멀티 청소솔 · 1pc/2pcs · 블루·그레이)", "주방·욕실", None, 1315, None, "알리", "무료배송",
     "https://s.click.aliexpress.com/e/_c3ub4hO2", "work/shorts-20261226-morning/ali/ali-fanbrush.png"),
    ("ali-ilmh-harness-cloth-tape", "iLMH 고온 내열 배선 하네스 테이프 (자동차·엔진 배선 보호 · 8~25mm · 10~25m · 블랙)", "차량·생활", None, 1743, None, "알리", "무료배송",
     "https://s.click.aliexpress.com/e/_c3VS204S", "work/shorts-20261226-morning/ali/ali-harness-tape.png"),
    ("ali-monster-double-sided-tape", "울트라스트롱 몬스터 양면 테이프 (초강력 방수·20/30mm·1~5m)", "차량·생활", None, 1727, 1761, "알리", "무료배송",
     "https://s.click.aliexpress.com/e/_c4cpkM3s", "work/shorts-20261225-evening/ali/ali-monstertape.png"),
    ("ali-ilmh-leg-shortening-clip", "iLMH 보이지 않는 바지 기장 줄임 클립 (4·6·8·10개·무봉제·투명 ABS)", "생활", None, 1893, 1893, "알리", "무료배송",
     "https://s.click.aliexpress.com/e/_c3eD6Q4S", "work/shorts-20261225-evening/ali/ali-legclip.png"),
    ("ali-ugreen-dual-hdmi-hub", "UGREEN Dual HDMI USB-C 허브 10-in-1 (8K 4K HDMI·RJ45 1000Mbps·USB3.0·PD 100W·SD/TF)", "디지털·가전", None, 21050, 28067, "알리", "무료배송",
     "https://s.click.aliexpress.com/e/_c44dtZ74", "work/shorts-20261225-morning/ali/ali-ugreen-hub.png"),
    ("ali-mornwell-water-flosser-d52", "Mornwell 무선 구강세정기 D52 (6단계 물줄기·3모드·300ml·IPX7·USB-C 충전)", "뷰티·건강", None, 26400, 73333, "알리", "무료배송",
     "https://s.click.aliexpress.com/e/_c4p5NfJ4", "work/shorts-20261225-morning/ali/ali-mornwell-flosser.png"),
    ("ali-vention-10000-powerbank", "Vention 10000mAh 미니 보조배터리 22.5W (USB-C 케이블 내장·PD 3.0·디지털 표시·그레이)", "디지털·가전", None, 41416, 44717, "알리", "무료배송",
     "https://s.click.aliexpress.com/e/_c2zB2aUi", "work/shorts-20261224-evening/ali/ali-vention.png"),
    ("ali-self-squeeze-desktop-mop", "셀프 스퀴즈 데스크톱 미니 스펀지 밉 (접이식 핸디 테이블 청소기·1밉 1헤드)", "주방·욕실", None, 2700, 5625, "알리", "무료배송",
     "https://s.click.aliexpress.com/e/_c4cOEZuA", "work/shorts-20261224-evening/ali/ali-mop.png"),
    ("ali-y03-gps-hud", "Y03 GPS Speedometer HUD 속도계 (KM/H·MPH·LED 대형 표시·플러그 앤 플레이)", "차량·생활", None, 6100, 12708, "알리", "무료배송",
     "https://s.click.aliexpress.com/e/_c3hy7Cty", "work/shorts-20261224-morning/ali/ali-gps.png"),
    ("ali-silicone-shampoo-brush", "실리콘 샴푸 브러시 두피·바디 마사지 브러시 (4색·1개)", "뷰티·건강", None, 2020, 2050, "알리", "무료배송",
     "https://s.click.aliexpress.com/e/_c31WmWYK", "work/shorts-20261224-morning/ali/ali-shampoo.png"),
    ("ali-hagibis-magcable", "Hagibis 자석 코일 USB-C to USB-C 240W 고속 충전 케이블 (1m·블랙/오렌지)", "디지털·가전", None, 9730, 19857, "알리", "무료배송",
     "https://s.click.aliexpress.com/e/_c39vVdXM", "work/shorts-20261223-evening/ali/ali-hagibis.png"),
    ("ali-wrist-guard", "초박형 손목 보호대 (압박 조절·통기성, 3색)", "뷰티·건강", None, 3020, 6426, "알리", "무료배송",
     "https://s.click.aliexpress.com/e/_c2yjzGgi", "work/shorts-20261223-evening/ali/ali-wrist.png"),
    ("ali-wanmei-comb", "WANMEI 볼륨 두피 마사지 빗 (속 빈 구조·10색)", "뷰티·건강", None, 1652, 1685, "알리", "무료배송",
     "https://s.click.aliexpress.com/e/_c35GzXCO", "work/shorts-20261223-morning/ali/ali-comb.png"),
    ("ali-toilet-tablet", "자동 변기 세정제 정제 (3·6·12개입·핑크/블루·4천+ 판매)", "주방·욕실", None, 2520, 5143, "알리", "무료배송",
     "https://s.click.aliexpress.com/e/_c3IVNDR4", "work/shorts-20261223-morning/ali/ali-toilet.png"),
    ("ali-lmetjma-grater", "LMETJMA 3 in 1 회전식 치즈 그레이더 야채 슬라이서 견과 분쇄기 JT242 (화이트·레드·블루)", "주방·욕실", None, 13550, 28229, "알리", "무료배송",
     "https://s.click.aliexpress.com/e/_c2xoawQQ", "work/shorts-20261222-evening/ali/ali-grater.png"),
    ("ali-toocki-cable", "Toocki USB-C to USB-C 100W 리트랙터블 케이블 480Mbps (미니 사이즈)", "디지털·가전", None, 10200, None, "알리", "무료배송",
     "https://s.click.aliexpress.com/e/_c3wxj6SO", "work/shorts-20261222-evening/ali/ali-toocki.png"),
    ("ali-easylife-shelf", "Easy Life 볼트 없는 조립식 앵글 선반 4·5단 (발코니·팬트리 철제 수납 선반)", "정리·수납", None, 28618, 29665, "알리", "무료배송",
     "https://s.click.aliexpress.com/e/_c44hdQMz", "work/shorts-20261222-morning/ali/ali-shelf.png"),
    ("ali-heatforce-hotpack", "Heat Force 대용량 핫팩 160g 120개 (군용급 발열 패드, 한국 배송)", "겨울·방한", None, 47724, None, "알리", "무료배송",
     "https://s.click.aliexpress.com/e/_c4sEl4WZ", "work/shorts-20261222-morning/ali/ali-hotpack.png"),
    ("ali-relaxerly-eyemask", "Relaxerly 무선 온열 안마 안대 (충전식·숙면·눈 피로, 4.8점)", "뷰티·건강", None, 33853, 34900, "알리", "무료배송",
     "https://s.click.aliexpress.com/e/_c3ZQqPS5", "work/shorts-20261221-afternoon/ali/ali-eyemask.png"),
    ("ali-hagibis-cable", "Hagibis USB-C to USB-C 240W 고속 충전 케이블 PD3.1 (0.15~2m·3색)", "디지털·가전", None, 6470, 10783, "알리", "무료배송",
     "https://s.click.aliexpress.com/e/_c4TlNmoz", "work/shorts-20261221-afternoon/ali/ali-hagibis-cable.png"),
    ("ali-doco-dryer", "DOCO 고속 헤어드라이어 75m/s·11만 RPM·2억 음이온 (화이트·다크그레이·핑크, EU 플러그)", "디지털·가전", None, 56700, 59541, "알리", "무료배송",
     "https://s.click.aliexpress.com/e/_c3v1Wsjx", "work/shorts-20261221-morning/ali/ali-doco-dryer.png"),
    ("ali-tetricar-wiper", "TETRICAR 4X 하이브리드 와이퍼 2+2 세트 (운전석·조수석, 국내배송, 그랜저·아반떼·포터 등)", "차량·생활", None, 7524, None, "알리", "무료배송",
     "https://s.click.aliexpress.com/e/_c3A546pR", "work/shorts-20261221-morning/ali/ali-tetricar-wiper.png"),
    ("ali-baseus-mc2", "Baseus Bowie MC2 AIR 클립온 오픈형 블루투스 이어폰 (4-Mic ENC·IP67)", "디지털·가전", None, 46200, 51694, "알리", "무료배송",
     "https://s.click.aliexpress.com/e/_c4SMVFMp", "work/shorts-20261220-afternoon/ali/ali-baseus-mc2.png"),
    ("ali-miniheater", "미니 PTC 전기 히터 450W (저소음·화이트/다크그레이, 한국 배송)", "겨울·방한", None, 18848, 24800, "알리", "무료배송",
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

CATS = ["전체", "정리·수납", "주방·욕실", "겨울·방한", "차량·생활", "뷰티·건강", "먹거리", "디지털·가전"]


def won(n):
    return f"{n:,}"


def save_jpg(src, slug, size=500):
    im = Image.open(os.path.join(ROOT, src)).convert("RGB")
    im = im.resize((size, size), Image.LANCZOS) if im.size != (size, size) else im
    dest = os.path.join(IMG, slug + ".jpg")
    im.save(dest, "JPEG", quality=84, optimize=True, progressive=True)
    return os.path.getsize(dest)


def card(p, kind):
    naver = None
    if kind in ("cu", "ali"):
        slug, name, cat, disc, price, orig, badge, ship, link, _img = p
    else:
        slug, name, cat, price, link, _img = p[:6]
        if len(p) > 6:
            naver = p[6]
        disc = orig = badge = ship = None
    e_name = html.escape(name)
    e_cat = html.escape(cat)
    store = "알리에서 보기" if kind == "ali" else "쿠팡에서 보기"
    # 세상만물(SSMW) 중 네이버 스마트스토어 URL이 있는 상품은 썸네일도 네이버로 연결
    thumb_link = naver if (kind == "ssmw" and naver) else link
    thumb_store = "네이버에서 보기" if (kind == "ssmw" and naver) else store
    parts = []
    e_search = html.escape((name + " " + cat).lower())
    parts.append(f'<article class="card" data-cat="{e_cat}" data-kind="{kind}" data-search="{e_search}" id="{slug}">')
    parts.append(f'  <a class="thumb" href="{html.escape(thumb_link)}" rel="sponsored" aria-label="{e_name} {thumb_store}">')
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
        parts.append(f'    <a class="btn" href="{html.escape(link)}" rel="sponsored">{store} <span aria-hidden="true">→</span></a>')
    else:
        parts.append(f'    <p class="price"><strong>{won(price)}</strong><span class="won">원</span></p>')
        parts.append('    <p class="orig">무료배송</p>')
        if naver:
            parts.append('    <div class="btns">')
            parts.append(f'      <a class="btn" href="{html.escape(link)}" rel="sponsored">쿠팡에서 보기 <span aria-hidden="true">→</span></a>')
            parts.append(f'      <a class="btn naver" href="{html.escape(naver)}" rel="sponsored">네이버에서 보기 <span aria-hidden="true">→</span></a>')
            parts.append('    </div>')
        else:
            parts.append(f'    <a class="btn" href="{html.escape(link)}" rel="sponsored">{store} <span aria-hidden="true">→</span></a>')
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
    chips = (
        '<button type="button" class="chip on" data-cat="전체">전체</button>'
        '<button type="button" class="chip chip-own" data-kind="ssmw">🛒 세상만물</button>'
        + "".join(
            f'<button type="button" class="chip" data-cat="{html.escape(c)}">{html.escape(c)}</button>'
            for c in CATS if c != "전체"
        )
    )

    page = TEMPLATE.replace("{{CHIPS}}", chips).replace("{{CU_CARDS}}", cu_cards).replace("{{ALI_CARDS}}", ali_cards).replace("{{SSMW_CARDS}}", ssmw_cards).replace("{{CU_COUNT}}", str(len(CU))).replace("{{ALI_COUNT}}", str(len(ALI))).replace("{{SSMW_COUNT}}", str(len(SSMW)))
    with open(os.path.join(OUT, "index.html"), "w", encoding="utf-8") as f:
        f.write(page)
    # 📥 세상만물 소싱 후보 올리기 페이지 (관리부 8019 잠금 → 드라이브 소싱후보 폴더로 전송)
    with open(os.path.join(OUT, "sourcing.html"), "w", encoding="utf-8") as f:
        f.write(SOURCING_TEMPLATE)
    # copy builder for the record
    shutil.copy(os.path.abspath(__file__), os.path.join(OUT, "_build.py"))
    # OG 미리보기 이미지(노란 별 가방 아이콘) 복사
    shutil.copy(os.path.join(ROOT, "work/eomeona-picks/og-starbag.jpg"), os.path.join(IMG, "og-starbag.jpg"))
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
<meta property="og:site_name" content="꿀템 추천 상품 모음">
<meta property="og:title" content="🛒 꿀템 추천 상품 모음 | 쿠팡 꿀템·세상만물">
<meta property="og:description" content="매일 아침·저녁, 직접 써 보거나 입소문 난 가성비 생활 꿀템만 골라 담았어요. 쿠팡·알리 추천 상품과 세상만물 직접 판매 상품까지 한눈에 보세요.">
<meta property="og:url" content="https://kch56330-art.github.io/gaeop/picks/">
<meta property="og:image" content="https://kch56330-art.github.io/gaeop/picks/img/og-starbag.jpg">
<meta property="og:image:width" content="900">
<meta property="og:image:height" content="900">
<meta property="og:image:alt" content="꿀템 추천 상품 모음 - 노란 별 가방 아이콘">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="🛒 꿀템 추천 상품 모음 | 쿠팡 꿀템·세상만물">
<meta name="twitter:description" content="매일 아침·저녁, 직접 써 보거나 입소문 난 가성비 생활 꿀템만 골라 담았어요.">
<meta name="twitter:image" content="https://kch56330-art.github.io/gaeop/picks/img/og-starbag.jpg">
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

/* 필터(검색 + 카테고리 칩) */
.filters{position:sticky; top:0; z-index:20; background:rgba(243,245,248,.95); backdrop-filter:blur(8px);
  -webkit-backdrop-filter:blur(8px); border-bottom:1px solid var(--line); padding:10px 0 0}
.searchrow{position:relative; display:flex; align-items:center}
.searchrow input{width:100%; border:1px solid var(--line); background:#fff; color:var(--ink); font-family:inherit;
  font-size:15px; padding:11px 40px 11px 38px; border-radius:12px; outline:none}
.searchrow input:focus{border-color:var(--accent); box-shadow:0 0 0 3px rgba(232,69,44,.12)}
.searchrow .ico{position:absolute; left:12px; font-size:15px; pointer-events:none}
.searchrow .clr{position:absolute; right:6px; border:0; background:transparent; color:var(--sub); font-size:16px;
  padding:8px 10px; cursor:pointer; display:none}
.searchrow .clr.show{display:block}
.chips{display:flex; gap:8px; overflow-x:auto; padding:9px 0 9px; scrollbar-width:none}
.chips::-webkit-scrollbar{display:none}
.chip{flex:0 0 auto; border:1px solid var(--line); background:#fff; color:#39404d; font-size:14px; font-weight:700;
  padding:8px 14px; border-radius:999px; cursor:pointer; font-family:inherit}
.chip.on{background:var(--ink); border-color:var(--ink); color:#fff}
.chip-own.on{background:#b8860b; border-color:#b8860b; color:#fff}
.cta-search{display:flex; align-items:center; justify-content:center; gap:6px; margin:14px 0 0; padding:16px 14px;
  background:linear-gradient(135deg,#1d6ff2 0%,#1558c7 100%); color:#fff; font-size:17px; font-weight:900; letter-spacing:-.3px;
  border-radius:14px; box-shadow:0 3px 0 #0f3f94; text-align:center; line-height:1.35}
.cta-search:active{transform:translateY(1px); box-shadow:0 2px 0 #0f3f94}
.cta-search small{display:block; font-size:12px; font-weight:700; opacity:.92; margin-top:2px}
/* 하단 CTA */
.cta-foot{margin:26px 0 0; padding:22px 16px 20px; background:#fff; border:1px solid var(--line); border-radius:16px; text-align:center;
  box-shadow:0 1px 2px rgba(16,24,40,.06),0 4px 12px rgba(16,24,40,.06)}
.cta-foot .cta-title{margin:0; font-size:19px; font-weight:900; letter-spacing:-.4px}
.cta-foot .cta-desc{margin:6px 0 0; font-size:13.5px; color:var(--sub); line-height:1.5}
.cta-foot .cta-search{margin:14px auto 0; max-width:440px}
.resultline{margin:12px 0 0; font-size:13px; color:var(--sub); font-weight:700; display:none}
.resultline.show{display:block}
.empty{display:none; text-align:center; padding:56px 12px; color:var(--sub); font-size:15px; font-weight:700; line-height:1.7}
.empty.show{display:block}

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
.btns{display:grid; grid-template-columns:1fr 1fr; gap:4px; margin:auto -2px 0}
.btns .btn{margin-top:0; min-width:0; min-height:45px; font-size:clamp(8.8px,2.42vw,10.5px); padding:11px 0; gap:0; letter-spacing:-.5px; white-space:nowrap; border-radius:10px}
.btns .btn span{font-size:.85em; margin-left:1px}
@media(max-width:340px){.btns .btn span{display:none}}
@media(min-width:768px){.btns .btn{font-size:12px}}
.btn.naver{background:#03c75a; box-shadow:0 2px 0 #029a46}
.btn.naver:active{box-shadow:0 1px 0 #029a46}

/* 🎯 영상 딥링크(?p=SSMW-xxx) — 그 상품을 맨 위 첫 카드로 크게 강조 */
.deep-pin{display:none; padding:14px 0 2px}
.deep-pin.show{display:block}
.deep-pin .dp-head{display:flex; align-items:center; flex-wrap:wrap; gap:6px; margin:0 0 10px; font-size:14.5px; font-weight:900; letter-spacing:-.3px}
.deep-pin .dp-tag{background:var(--accent); color:#fff; font-size:11.5px; font-weight:900; padding:3px 8px; border-radius:999px}
.deep-pin .grid{display:grid; grid-template-columns:minmax(0,1fr)}
.deep-pin .card{width:100%; max-width:420px; margin:0 auto; border:3px solid var(--accent); box-shadow:0 10px 28px rgba(232,69,44,.26), 0 2px 6px rgba(16,24,40,.1)}
.deep-pin .card .name{-webkit-line-clamp:4; font-size:16.5px; min-height:0}
.deep-pin .card .price strong{font-size:26px}
.deep-pin .card .btn{font-size:17px; padding:15px 8px; min-height:52px}
.deep-pin .dp-arrow{text-align:center; font-size:13px; color:var(--accent); font-weight:900; margin:12px 0 0}

/* 안내 */
.note{margin:8px 0 0; font-size:12.5px; color:#4b5563; line-height:1.6; background:#fff; border:1px solid var(--line);
  border-radius:12px; padding:12px 14px}
footer{margin:26px 0 0; padding:22px 0 40px; background:#16181d; color:#c7ccd6; font-size:12.5px; line-height:1.65}
footer strong{color:#fff}
footer .disc{color:#fff; font-weight:700}
footer a{color:#ffb4a3; text-decoration:underline; text-underline-offset:2px}
.top-link{display:inline-block; margin-top:10px; font-size:12.5px; color:#ffb4a3}

/* 🔐 관리자 · 소싱 후보 올리기 (손님 눈에 띄지 않는 작은 입구) */
.admin-entry{margin:24px 0 0; text-align:center}
.admin-link{border:0; background:transparent; color:#9aa3af; font-family:inherit; font-size:11.5px; font-weight:700;
  letter-spacing:-.1px; padding:10px 14px; min-height:44px; cursor:pointer; border-radius:999px}
.admin-link:active{background:#eceff3; color:#6b7280}
.sm-backdrop{position:fixed; inset:0; z-index:999; background:rgba(15,18,24,.62); display:none; align-items:flex-start; justify-content:center;
  padding:16px; overflow-y:auto; -webkit-overflow-scrolling:touch}
.sm-backdrop.open{display:flex}
.sm-panel{width:100%; max-width:520px; margin:auto; background:#fff; border-radius:18px; box-shadow:0 18px 50px rgba(0,0,0,.3); padding:20px 16px 18px; position:relative}
.sm-panel [hidden]{display:none !important}
.sm-panel h2{margin:0; font-size:18px; font-weight:900; letter-spacing:-.3px; padding-right:40px}
.sm-sub{margin:6px 0 0; font-size:13px; color:var(--sub); line-height:1.5}
.sm-close{position:absolute; top:8px; right:8px; border:0; background:#f1f3f6; color:#4b5563; width:40px; height:40px; border-radius:50%; font-size:18px; cursor:pointer}
.sm-pinrow{display:flex; gap:8px; margin-top:14px}
.sm-pinrow input{flex:1; min-width:0; border:1px solid var(--line); border-radius:12px; font-size:22px; font-weight:900; letter-spacing:.35em; text-align:center;
  padding:11px 8px; font-family:inherit; outline:none}
.sm-pinrow input:focus{border-color:var(--accent); box-shadow:0 0 0 3px rgba(232,69,44,.12)}
.sm-btn{border:0; border-radius:12px; background:var(--ink); color:#fff; font-family:inherit; font-weight:900; font-size:15px; padding:13px 16px; cursor:pointer; min-height:46px}
.sm-btn.primary{background:var(--accent); box-shadow:0 2px 0 var(--accent-d); width:100%}
.sm-btn.primary:active{transform:translateY(1px); box-shadow:0 1px 0 var(--accent-d)}
.sm-btn:disabled{opacity:.6}
.sm-msg{margin:10px 0 0; font-size:13px; font-weight:700; color:#b42318; min-height:1.2em}
.sm-msg.ok{color:#067647}
.sm-remember{display:flex; align-items:center; gap:9px; min-height:44px; margin:8px 0 0; font-size:14.5px; font-weight:800; color:var(--ink); cursor:pointer; user-select:none}
.sm-remember input{flex:0 0 auto; width:21px; height:21px; margin:0; accent-color:var(--accent); cursor:pointer}
.sm-relockrow{display:flex; justify-content:flex-end; margin:0}
.sm-relock{border:0; border-radius:999px; background:#f1f3f6; color:#39404d; font-family:inherit; font-size:13px; font-weight:800; min-height:44px; padding:0 16px; cursor:pointer}
.sm-relock:active{transform:scale(.97)}
.sm-form{display:flex; flex-direction:column; gap:12px; margin-top:14px}
.sm-field label{display:block; font-size:12.5px; font-weight:800; color:#374151; margin:0 0 5px}
.sm-field input[type=url], .sm-field input[type=text], .sm-field textarea{width:100%; border:1px solid var(--line); border-radius:12px; font-family:inherit; font-size:15px; padding:11px 12px; outline:none; background:#fff; color:var(--ink)}
.sm-field textarea{min-height:70px; resize:vertical}
.sm-field input:focus, .sm-field textarea:focus{border-color:var(--accent); box-shadow:0 0 0 3px rgba(232,69,44,.12)}
.sm-file input[type=file]{font-size:13px; max-width:100%}
.sm-preview{display:none; margin-top:8px; border-radius:12px; max-height:220px; max-width:100%; border:1px solid var(--line)}
.sm-preview.show{display:block}
.sm-hint{font-size:12px; color:var(--sub); margin:2px 0 0; line-height:1.55}
/* 📮 소싱후보 전송 완료 말풍선 토스트 — 화면 정중앙에 톡 떴다가 3.4초 뒤 사라진다 */
.sm-toast{position:fixed; left:50%; top:50%; z-index:99999; width:max-content; max-width:calc(100vw - 28px);
  transform:translate(-50%,-50%) scale(.82); opacity:0; visibility:hidden; pointer-events:none;
  background:#15803d; color:#fff; text-align:center; padding:20px 26px 18px; border-radius:22px;
  box-shadow:0 18px 44px rgba(21,128,61,.48), 0 4px 14px rgba(0,0,0,.22);
  transition:opacity .26s ease, transform .26s cubic-bezier(.2,1.5,.4,1), visibility .26s}
.sm-toast::after{content:""; position:absolute; left:50%; bottom:-8px; width:18px; height:18px; background:#15803d;
  transform:translateX(-50%) rotate(45deg); border-radius:4px; z-index:-1}
.sm-toast.show{opacity:1; visibility:visible; pointer-events:auto; transform:translate(-50%,-50%) scale(1);
  animation:smToastPop .34s cubic-bezier(.2,1.7,.45,1)}
.sm-toast.err{background:#c81e1e; box-shadow:0 18px 44px rgba(200,30,30,.48), 0 4px 14px rgba(0,0,0,.22)}
.sm-toast.err::after{background:#c81e1e}
.sm-toast .sm-toast-t1{display:block; font-size:19px; font-weight:900; letter-spacing:-.4px; line-height:1.28}
.sm-toast .sm-toast-t2{display:block; margin-top:6px; font-size:12.5px; font-weight:700; line-height:1.4; opacity:.93}
@keyframes smToastPop{0%{transform:translate(-50%,-56%) scale(.72)} 60%{transform:translate(-50%,-50%) scale(1.06)} 100%{transform:translate(-50%,-50%) scale(1)}}
</style>
</head>
<body id="top">

<header class="hero">
  <div class="wrap">
    <h1>🛒 꿀템 추천 상품 모음</h1>
    <p>매일 아침·저녁, 직접 써 보거나 입소문 난 <strong>가성비 생활 꿀템</strong>만 골라 담았어요.<br>마음에 드는 상품을 누르면 쿠팡에서 바로 확인할 수 있어요. 위쪽 <strong>검색창·카테고리 탭</strong>으로 빠르게 찾아보세요.</p>
    <div class="links">
      <a href="https://www.youtube.com/@chahyun_pick26" rel="noopener">▶ 유튜브 꿀템</a>
      <a href="https://www.tiktok.com/@eomeona_pick" rel="noopener">♪ 틱톡 @eomeona_pick</a>
    </div>
    <p class="notice">가격·할인율·배송 조건은 <strong>2026년 12월 22일</strong> 기준이에요. 쿠팡 판매가가 바뀔 수 있으니 실제 가격은 상품 페이지에서 확인해 주세요.<br><strong>이 포스팅은 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다.</strong></p>
  </div>
</header>

<nav class="filters" aria-label="상품 검색과 카테고리">
  <div class="wrap">
    <div class="searchrow">
      <span class="ico" aria-hidden="true">🔍</span>
      <input id="q" type="search" inputmode="search" placeholder="상품명·키워드 검색 (예: 수납, 방한, 주방)" aria-label="상품명 검색" autocomplete="off">
      <button type="button" class="clr" id="qclr" aria-label="검색어 지우기">✕</button>
    </div>
    <div class="chips" id="chips" aria-label="카테고리">
{{CHIPS}}
    </div>
  </div>
</nav>

<main class="wrap">
<p class="resultline" id="resultline" aria-live="polite"></p>

  <section class="deep-pin" id="deepPin" aria-label="영상에서 소개한 상품">
    <p class="dp-head"><span class="dp-tag">영상에서 소개한 상품</span> 아래 버튼을 누르면 바로 이동해요</p>
    <div class="grid" id="deepGrid"></div>
    <p class="dp-arrow">▼ 아래는 다른 상품들</p>
  </section>

  <section id="ssmw" class="sec-own">
    <div class="sec-head"><h2><span class="tag">직접 판매</span>세상만물 스토어</h2><span class="cnt">{{SSMW_COUNT}}개</span></div>
    <p class="sec-desc">꿀템이 운영하는 스토어 <strong>'세상만물'</strong>이 쿠팡·네이버 스마트스토어에서 직접 판매하는 상품이에요. 판매자배송·무료배송 상품입니다.</p>
    <div class="grid">
{{SSMW_CARDS}}
    </div>
    <p class="note">세상만물 스토어 상품은 쿠팡 윙·네이버 스마트스토어 판매자 <strong>세상만물</strong>(대표 김차현 · 219-16-02374)이 직접 판매합니다. 배송·교환·반품은 각 상품 페이지의 안내를 따라 주세요.</p>
    <a class="cta-search" href="https://link.coupang.com/a/jElbsh9mhw" rel="sponsored">
      <span aria-hidden="true">🔍</span> 쿠팡 전체 상품 검색하기 <span aria-hidden="true">→</span>
    </a>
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
  <div class="empty" id="empty">검색 결과가 없어요.<br>다른 키워드나 카테고리로 찾아보세요.</div>

  <div class="cta-foot">
    <p class="cta-title">찾는 물건이 없나요?</p>
    <a class="cta-search" href="https://link.coupang.com/a/jElbsh9mhw" rel="sponsored">
      이곳 <span aria-hidden="true">→</span>
    </a>
  </div>

  <p class="admin-entry"><button type="button" class="admin-link" id="sourcingOpen">🔐 관리자 · 소싱 후보 올리기</button></p>

</main>

<footer>
  <div class="wrap">
    <p class="disc">이 포스팅은 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다.</p>
    <p>가격·할인율·배송 정보는 작성 시점(2026.12.22) 기준이며, 쿠팡의 정책에 따라 예고 없이 달라질 수 있습니다. 상품에 대한 문의·교환·환불은 쿠팡 고객센터 또는 각 상품 페이지를 이용해 주세요.</p>
    <p>▶ 유튜브 <a href="https://www.youtube.com/@chahyun_pick26" rel="noopener">꿀템 (@chahyun_pick26)</a> · ♪ 틱톡 <a href="https://www.tiktok.com/@eomeona_pick" rel="noopener">@eomeona_pick</a></p>
    <p>© 꿀템</p>
    <a class="top-link" href="#top" onclick="window.scrollTo({top:0,behavior:'smooth'});return false;">▲ 맨 위로</a>
  </div>
</footer>

<!-- 🔐 관리자 · 소싱 후보 올리기 (8019 비번 확인 후 링크·사진·메모 전송) -->
<div class="sm-backdrop" id="smModal" role="dialog" aria-modal="true" aria-labelledby="smTitle">
  <div class="sm-panel">
    <button type="button" class="sm-close" id="smClose" aria-label="닫기">✕</button>
    <h2 id="smTitle">🔐 관리자 · 소싱 후보 올리기</h2>
    <p class="sm-sub" id="smSub">관리자 비밀번호 4자리를 입력해 주세요.</p>
    <div id="smPinStep">
      <div class="sm-pinrow">
        <input id="smPin" type="password" inputmode="numeric" autocomplete="off" maxlength="4" placeholder="••••" aria-label="관리자 비밀번호 4자리">
        <button type="button" class="sm-btn" id="smPinGo">확인</button>
      </div>
      <p class="sm-msg" id="smPinMsg"></p>
      <label class="sm-remember" for="smRemember">
        <input type="checkbox" id="smRemember">
        <span>이 기기에서 기억하기</span>
      </label>
    </div>
    <form id="smForm" class="sm-form" hidden novalidate>
      <div class="sm-relockrow"><button type="button" class="sm-relock" id="smRelock">🔒 다시 잠그기</button></div>
      <div class="sm-field">
        <label for="smUrl">상품 링크 (쿠팡·도매 사이트 주소)</label>
        <input id="smUrl" type="url" inputmode="url" placeholder="https://..." autocomplete="off" required>
      </div>
      <div class="sm-field">
        <label for="smName">상품명 <span style="font-weight:600;color:var(--sub)">(선택)</span></label>
        <input id="smName" type="text" placeholder="비우면 '소싱후보'로 저장돼요" autocomplete="off">
      </div>
      <div class="sm-field">
        <label for="smImage">캡처 사진 <span style="font-weight:600;color:var(--sub)">(선택)</span></label>
        <div class="sm-file"><input id="smImage" type="file" accept="image/*"></div>
        <img class="sm-preview" id="smPreview" alt="고른 사진 미리보기">
      </div>
      <div class="sm-field">
        <label for="smMemo">한 줄 메모 <span style="font-weight:600;color:var(--sub)">(선택)</span></label>
        <textarea id="smMemo" placeholder="예: 도매꾹에서 봤는데 여기가 3천원 더 싸요"></textarea>
      </div>
      <button type="submit" class="sm-btn primary" id="smSend">📥 소싱후보 폴더로 보내기</button>
      <p class="sm-msg" id="smSendMsg"></p>
      <p class="sm-hint">보낸 후보는 구글 드라이브 <strong>사무업무 › 소싱후보</strong> 폴더에 저장되고, 매일 14:00 자동 등록이 먼저 확인해요. 등록이 끝나면 <strong>등록완료</strong> 하위 폴더로 옮겨져요.</p>
    </form>
  </div>
</div>

<div class="sm-toast" id="sourcingToast" role="status" aria-live="assertive">
  <span class="sm-toast-t1" id="sourcingToastT1"></span>
  <span class="sm-toast-t2" id="sourcingToastT2"></span>
</div>

<script>
(function(){
  var chips = document.querySelectorAll('.chip');
  var cards = document.querySelectorAll('.card');
  var secs = document.querySelectorAll('main section');
  var q = document.getElementById('q');
  var qclr = document.getElementById('qclr');
  var empty = document.getElementById('empty');
  var rline = document.getElementById('resultline');
  var state = {cat: '전체', kind: '', q: ''};
  var total = cards.length;
  var pinned = null;
  /* 🎯 영상 딥링크 ?p=SSMW-xxx → 그 상품을 맨 위 첫 카드로 크게 강조 (2026-12-29) */
  (function(){
    var raw = '';
    try { raw = new URLSearchParams(location.search).get('p') || ''; } catch (e) {}
    if (!raw) {
      var m = (location.hash || '').match(/#(?:p=)?([A-Za-z0-9_-]+)/i);
      if (m) raw = m[1];
    }
    var key = String(raw || '').trim().replace(/^#/, '').toLowerCase();
    if (!key) return;
    var target = null;
    for (var i = 0; i < cards.length; i++) {
      if ((cards[i].id || '').toLowerCase() === key) { target = cards[i]; break; }
    }
    if (!target) return;
    var pinSec = document.getElementById('deepPin');
    var pinGrid = document.getElementById('deepGrid');
    if (!pinSec || !pinGrid) return;
    target.classList.add('pinned');
    target.classList.remove('hide');
    pinGrid.appendChild(target);
    pinSec.classList.add('show');
    pinned = target;
    var nm = target.querySelector('.name');
    if (nm) document.title = nm.textContent.trim().slice(0, 40) + ' | 꿀템 추천 상품 모음';
  })();
  function apply(){
    var kw = state.q.trim().toLowerCase();
    var shown = 0;
    for (var i=0;i<cards.length;i++){
      var el = cards[i];
      var okCat = (state.cat === '전체') || (el.getAttribute('data-cat') === state.cat);
      var okKind = !state.kind || (el.getAttribute('data-kind') === state.kind);
      var okQ = !kw || (el.getAttribute('data-search') || '').indexOf(kw) !== -1;
      var show = (pinned === el) || (okCat && okKind && okQ);
      el.classList.toggle('hide', !show);
      if (show) shown++;
    }
    for (var j=0;j<chips.length;j++){
      var c = chips[j];
      var on = c.hasAttribute('data-kind') ? (state.kind === c.getAttribute('data-kind'))
        : (!state.kind && c.getAttribute('data-cat') === state.cat);
      c.classList.toggle('on', on);
    }
    for (var s=0;s<secs.length;s++){
      if (secs[s].classList.contains('deep-pin')) continue;
      secs[s].style.display = secs[s].querySelectorAll('.card:not(.hide)').length ? '' : 'none';
    }
    empty.classList.toggle('show', shown === 0);
    var filtering = state.kind || state.cat !== '전체' || kw;
    rline.classList.toggle('show', !!filtering);
    if (filtering) rline.textContent = '조건에 맞는 상품 ' + shown + '개 (전체 ' + total + '개)';
    qclr.classList.toggle('show', q.value.length > 0);
  }
  for (var k=0;k<chips.length;k++){
    chips[k].addEventListener('click', function(){
      if (this.hasAttribute('data-kind')) { state.kind = this.getAttribute('data-kind'); state.cat = '전체'; }
      else { state.kind = ''; state.cat = this.getAttribute('data-cat'); }
      apply();
    });
  }
  if (q) q.addEventListener('input', function(){ state.q = this.value; apply(); });
  if (qclr) qclr.addEventListener('click', function(){ q.value = ''; state.q = ''; apply(); q.focus(); });
})();
</script>
<script>
/* 🔐 관리자 · 소싱 후보 올리기 → 구글 드라이브 '사무업무 › 소싱후보' 폴더로 전송 (2026-12-27) */
(function(){
  var DRIVE_WEBHOOK_URL = 'https://script.google.com/macros/s/AKfycbyDet1VqdOmR1R_-Yk6O0vJjzrXyD69w53pR9AjMVjBPe84aEZ-pwaR8mGYTaCjeBfm/exec';
  var DRIVE_TOKEN = 'gaeop-1258-8003';
  var PIN_DJB2 = 3975321523; /* djb2('sawol-v1:8019') — 관리부 8019와 같은 비번 */
  var modal = document.getElementById('smModal');
  if (!modal) return;
  var openBtn = document.getElementById('sourcingOpen');
  var pinStep = document.getElementById('smPinStep');
  var pinInput = document.getElementById('smPin');
  var pinMsg = document.getElementById('smPinMsg');
  var form = document.getElementById('smForm');
  var sub = document.getElementById('smSub');
  var formMsg = document.getElementById('smSendMsg');
  var sendBtn = document.getElementById('smSend');
  var imgInput = document.getElementById('smImage');
  var preview = document.getElementById('smPreview');
  var rememberBox = document.getElementById('smRemember');
  var relockBtn = document.getElementById('smRelock');
  var REMEMBER_KEY = 'sm_picks_remember';
  function rememberGet(){ try { return localStorage.getItem(REMEMBER_KEY) === '1'; } catch (e) { return false; } }
  function rememberSet(on){ try { if (on) localStorage.setItem(REMEMBER_KEY, '1'); else localStorage.removeItem(REMEMBER_KEY); } catch (e) {} }
  var unlocked = rememberGet();
  var imgData = '';
  function djb2(str){ var h = 5381; for (var i = 0; i < str.length; i++) h = (((h * 33) ^ str.charCodeAt(i)) >>> 0); return h >>> 0; }
  function showStep(step){ pinStep.hidden = step !== 1; form.hidden = step !== 2; }
  function setMsg(text, ok){ formMsg.textContent = text; formMsg.classList.toggle('ok', !!ok); }
  var toastEl = document.getElementById('sourcingToast'), toastT1 = document.getElementById('sourcingToastT1'), toastT2 = document.getElementById('sourcingToastT2');
  var toastTimer = null;
  function hideToast(){ clearTimeout(toastTimer); if (toastEl) toastEl.classList.remove('show'); }
  function showToast(ok, sub){
    if (!toastEl) return;
    toastT1.textContent = ok ? '✅ 소싱후보 폴더로 보냈어요!' : '❌ 전송 실패 · 다시 시도해 주세요';
    toastT2.textContent = sub || '';
    toastT2.style.display = sub ? '' : 'none';
    toastEl.classList.toggle('err', !ok);
    toastEl.classList.remove('show');
    void toastEl.offsetWidth;
    toastEl.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(hideToast, 3400);
  }
  if (toastEl) toastEl.addEventListener('click', hideToast);
  function openSm(){
    modal.classList.add('open');
    document.body.style.overflow = 'hidden';
    pinMsg.textContent = ''; setMsg('', true);
    if (rememberBox) rememberBox.checked = false;
    sub.textContent = unlocked ? '링크·사진·메모를 적어 보내면 소싱후보 폴더에 저장돼요.' : '관리자 비밀번호 4자리를 입력해 주세요.';
    showStep(unlocked ? 2 : 1);
    if (!unlocked) { pinInput.value = ''; setTimeout(function(){ try { pinInput.focus(); } catch(e){} }, 60); }
  }
  function closeSm(){ modal.classList.remove('open'); document.body.style.overflow = ''; }
  function checkPin(){
    var v = (pinInput.value || '').replace(/[^0-9]/g, '');
    if (v.length !== 4) { pinMsg.textContent = '4자리 비밀번호를 입력해 주세요.'; return; }
    if (djb2('sawol-v1:' + v) !== PIN_DJB2) { pinMsg.textContent = '비밀번호가 맞지 않아요.'; pinInput.value = ''; pinInput.focus(); return; }
    unlocked = true;
    rememberSet(!!(rememberBox && rememberBox.checked));
    sub.textContent = '링크·사진·메모를 적어 보내면 소싱후보 폴더에 저장돼요.';
    showStep(2);
  }
  function nowKst(){
    var d = new Date(Date.now() + 9 * 3600 * 1000);
    function p(n){ return (n < 10 ? '0' : '') + n; }
    return d.getUTCFullYear() + '-' + p(d.getUTCMonth() + 1) + '-' + p(d.getUTCDate()) + ' ' + p(d.getUTCHours()) + ':' + p(d.getUTCMinutes());
  }
  function compress(file, cb){
    var reader = new FileReader();
    reader.onload = function(e){
      var img = new Image();
      img.onload = function(){
        var w = img.width, h = img.height, MAX = 1400;
        if (!w || !h) { cb(''); return; }
        if (w > MAX || h > MAX) { if (w > h) { h = Math.round(h * MAX / w); w = MAX; } else { w = Math.round(w * MAX / h); h = MAX; } }
        var c = document.createElement('canvas'); c.width = w; c.height = h;
        c.getContext('2d').drawImage(img, 0, 0, w, h);
        try { cb(c.toDataURL('image/jpeg', 0.8)); } catch (err) { cb(''); }
      };
      img.onerror = function(){ cb(''); };
      img.src = e.target.result;
    };
    reader.onerror = function(){ cb(''); };
    reader.readAsDataURL(file);
  }
  if (openBtn) openBtn.addEventListener('click', openSm);
  document.getElementById('smClose').addEventListener('click', closeSm);
  modal.addEventListener('click', function(ev){ if (ev.target === modal) closeSm(); });
  document.addEventListener('keydown', function(ev){ if (ev.key === 'Escape' && modal.classList.contains('open')) closeSm(); });
  document.getElementById('smPinGo').addEventListener('click', checkPin);
  if (relockBtn) relockBtn.addEventListener('click', function(){
    unlocked = false; rememberSet(false);
    if (rememberBox) rememberBox.checked = false;
    pinInput.value = ''; pinMsg.textContent = '';
    sub.textContent = '관리자 비밀번호 4자리를 입력해 주세요.';
    showStep(1);
    setTimeout(function(){ try { pinInput.focus(); } catch(e){} }, 60);
  });
  pinInput.addEventListener('input', function(){ this.value = this.value.replace(/[^0-9]/g, '').slice(0, 4); });
  pinInput.addEventListener('keydown', function(ev){ if (ev.key === 'Enter') { ev.preventDefault(); checkPin(); } });
  imgInput.addEventListener('change', function(){
    imgData = '';
    var f = this.files && this.files[0];
    if (!f) { preview.classList.remove('show'); preview.removeAttribute('src'); return; }
    compress(f, function(data){ imgData = data || ''; });
    try { preview.src = URL.createObjectURL(f); preview.classList.add('show'); } catch (e) {}
  });
  form.addEventListener('submit', function(ev){
    ev.preventDefault();
    var url = (document.getElementById('smUrl').value || '').trim();
    if (!url) { setMsg('상품 링크를 붙여넣어 주세요.', false); return; }
    if (!/^https?:\/\//i.test(url)) url = 'https://' + url;
    var name = (document.getElementById('smName').value || '').trim();
    var memo = (document.getElementById('smMemo').value || '').trim();
    var title = (name || '소싱후보').slice(0, 80);
    var note = '링크: ' + url;
    if (memo) note += '\n메모: ' + memo;
    note += '\n[등록자: 관리자]';
    var payload = {
      token: DRIVE_TOKEN, kind: 'sourcing', category: '소싱후보', title: title,
      note: note, image: imgData || '', created_at: nowKst(), staff: '김차현'
    };
    sendBtn.disabled = true; sendBtn.textContent = '☁️ 보내는 중...';
    setMsg('', true);
    function finish(ok){
      sendBtn.disabled = false; sendBtn.textContent = '📥 소싱후보 폴더로 보내기';
      if (!ok) { setMsg('⚠️ 못 보냈어요. 인터넷 연결을 확인하고 다시 눌러 주세요.', false); showToast(false, '인터넷 연결을 확인하고 다시 눌러 주세요'); return; }
      setMsg('✅ 소싱후보 폴더로 보냈어요 (' + payload.created_at + (imgData ? ' · 사진 포함' : '') + ')', true);
      showToast(true, '구글 드라이브 › 소싱후보 저장 완료 · ' + (imgData ? '사진 포함' : '사진 미포함'));
      document.getElementById('smUrl').value = ''; document.getElementById('smName').value = ''; document.getElementById('smMemo').value = '';
      imgInput.value = ''; imgData = ''; preview.classList.remove('show'); preview.removeAttribute('src');
    }
    try {
      fetch(DRIVE_WEBHOOK_URL, {
        method: 'POST', mode: 'no-cors',
        headers: { 'Content-Type': 'text/plain;charset=utf-8' },
        body: JSON.stringify(payload)
      }).then(function(){ finish(true); }).catch(function(){ finish(false); });
    } catch (e) { finish(false); }
  });
  if ((location.hash || '').toLowerCase().indexOf('sourcing') !== -1) { setTimeout(openSm, 120); }
  window.addEventListener('hashchange', function(){ if ((location.hash || '').toLowerCase().indexOf('sourcing') !== -1) openSm(); });
})();
</script>
</body>
</html>
'''

SOURCING_TEMPLATE = r'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="robots" content="noindex, nofollow">
<meta name="theme-color" content="#e8452c">
<title>📥 세상만물 소싱 후보 올리기</title>
<style>
:root{ --accent:#e8452c; --accent-d:#c7341d; --ink:#16181d; --sub:#6b7280; --line:#e6e8ee; --bg:#f3f5f8; --card:#ffffff; }
*{box-sizing:border-box; -webkit-tap-highlight-color:transparent}
html,body{margin:0; padding:0}
body{ background:var(--bg); color:var(--ink); line-height:1.45; word-break:keep-all; -webkit-text-size-adjust:100%;
  font-family:-apple-system,BlinkMacSystemFont,"Apple SD Gothic Neo","Malgun Gothic","Noto Sans KR",Roboto,sans-serif; }
a{color:#1d4ed8; text-decoration:none}
.wrap{max-width:560px; margin:0 auto; padding:14px 12px calc(28px + env(safe-area-inset-bottom))}
.back{display:inline-flex; align-items:center; min-height:40px; font-size:13px; font-weight:700; color:var(--sub)}
.top h1{margin:2px 0 0; font-size:22px; font-weight:900; letter-spacing:-.4px; line-height:1.3}
.top .sub{margin:8px 0 0; font-size:13.5px; color:#4b5563; line-height:1.6}
.card{margin:14px 0 0; background:var(--card); border:1px solid var(--line); border-radius:16px; padding:16px 14px;
  box-shadow:0 1px 2px rgba(16,24,40,.06),0 4px 12px rgba(16,24,40,.06)}
.card[hidden]{display:none}
.card h2{margin:0; font-size:17px; font-weight:900; letter-spacing:-.3px}
.hint{margin:6px 0 0; font-size:13px; color:var(--sub); line-height:1.5}
.pinrow{display:flex; gap:8px; margin-top:14px}
.pinrow input{flex:1; min-width:0; border:1px solid var(--line); border-radius:12px; font-size:22px; font-weight:900; letter-spacing:.35em;
  text-align:center; padding:11px 8px; font-family:inherit; outline:none; background:#fff}
.pinrow input:focus{border-color:var(--accent); box-shadow:0 0 0 3px rgba(232,69,44,.12)}
.remember{display:flex; align-items:center; gap:9px; min-height:44px; margin:8px 0 0; font-size:14.5px; font-weight:800; color:var(--ink); cursor:pointer; user-select:none}
.remember input{flex:0 0 auto; width:21px; height:21px; margin:0; accent-color:var(--accent); cursor:pointer}
.relockrow{display:flex; justify-content:flex-end; margin:0}
.relockbtn{border:0; border-radius:999px; background:#f1f3f6; color:#39404d; font-family:inherit; font-size:13px; font-weight:800; min-height:44px; padding:0 16px; cursor:pointer}
.relockbtn:active{transform:scale(.97)}
.btn{border:0; border-radius:12px; background:var(--ink); color:#fff; font-family:inherit; font-weight:900; font-size:15px;
  padding:13px 16px; cursor:pointer; min-height:46px}
.btn.primary{background:var(--accent); box-shadow:0 2px 0 var(--accent-d); width:100%}
.btn.primary:active{transform:translateY(1px); box-shadow:0 1px 0 var(--accent-d)}
.btn:disabled{opacity:.6}
.msg{margin:10px 0 0; font-size:13px; font-weight:700; color:#b42318; min-height:1.2em}
.msg.ok{color:#067647}
form{display:flex; flex-direction:column; gap:12px}
.field label{display:block; font-size:12.5px; font-weight:800; color:#374151; margin:0 0 5px}
.field .opt{font-weight:600; color:var(--sub)}
.field input[type=url], .field input[type=text], .field textarea{width:100%; border:1px solid var(--line); border-radius:12px; font-family:inherit;
  font-size:15px; padding:11px 12px; outline:none; background:#fff; color:var(--ink)}
.field textarea{min-height:70px; resize:vertical}
.field input:focus, .field textarea:focus{border-color:var(--accent); box-shadow:0 0 0 3px rgba(232,69,44,.12)}
.field input[type=file]{font-size:13px; max-width:100%}
.preview{display:none; margin-top:8px; border-radius:12px; max-height:220px; max-width:100%; border:1px solid var(--line)}
.preview.show{display:block}
.note{margin:2px 0 0; font-size:12px; color:var(--sub); line-height:1.55}
.aux{display:flex; flex-direction:column; gap:8px; margin:16px 0 0; padding-top:14px; border-top:1px dashed var(--line)}
.auxbtn{display:flex; align-items:center; justify-content:center; min-height:46px; padding:0 12px; border-radius:12px; background:#f1f3f6;
  color:#39404d; font-size:13.5px; font-weight:800; text-align:center; line-height:1.3}
.auxbtn:active{transform:scale(.985)}
.auxbtn.naver{color:#fff; background:#03c75a}
.foot{margin:18px 0 0; text-align:center; font-size:11.5px; color:#9aa3af; font-weight:700}
/* 📮 소싱후보 전송 완료 말풍선 토스트 — 화면 정중앙에 톡 떴다가 3.4초 뒤 사라진다 */
.sm-toast{position:fixed; left:50%; top:50%; z-index:99999; width:max-content; max-width:calc(100vw - 28px);
  transform:translate(-50%,-50%) scale(.82); opacity:0; visibility:hidden; pointer-events:none;
  background:#15803d; color:#fff; text-align:center; padding:20px 26px 18px; border-radius:22px;
  box-shadow:0 18px 44px rgba(21,128,61,.48), 0 4px 14px rgba(0,0,0,.22);
  transition:opacity .26s ease, transform .26s cubic-bezier(.2,1.5,.4,1), visibility .26s}
.sm-toast::after{content:""; position:absolute; left:50%; bottom:-8px; width:18px; height:18px; background:#15803d;
  transform:translateX(-50%) rotate(45deg); border-radius:4px; z-index:-1}
.sm-toast.show{opacity:1; visibility:visible; pointer-events:auto; transform:translate(-50%,-50%) scale(1);
  animation:smToastPop .34s cubic-bezier(.2,1.7,.45,1)}
.sm-toast.err{background:#c81e1e; box-shadow:0 18px 44px rgba(200,30,30,.48), 0 4px 14px rgba(0,0,0,.22)}
.sm-toast.err::after{background:#c81e1e}
.sm-toast .sm-toast-t1{display:block; font-size:19px; font-weight:900; letter-spacing:-.4px; line-height:1.28}
.sm-toast .sm-toast-t2{display:block; margin-top:6px; font-size:12.5px; font-weight:700; line-height:1.4; opacity:.93}
@keyframes smToastPop{0%{transform:translate(-50%,-56%) scale(.72)} 60%{transform:translate(-50%,-50%) scale(1.06)} 100%{transform:translate(-50%,-50%) scale(1)}}
</style>
</head>
<body>
<main class="wrap">
  <header class="top">
    <a class="back" href="./">← 상품 모음 페이지</a>
    <h1>📥 세상만물 소싱 후보 올리기</h1>
    <p class="sub">쿠팡·도매 사이트에서 본 상품 링크와 캡처 사진, 한 줄 메모를 보내면 구글 드라이브 <strong>사무업무 › 소싱후보</strong> 폴더에 저장돼요. 매일 14:00 자동 등록이 이 후보부터 먼저 확인하고, 등록이 끝나면 <strong>등록완료</strong> 폴더로 옮겨요.</p>
  </header>

  <section class="card" id="pinCard">
    <h2>🔐 관리자 비밀번호</h2>
    <p class="hint">관리부 8019 비밀번호 4자리를 입력해 주세요.</p>
    <div class="pinrow">
      <input id="pin" type="password" inputmode="numeric" autocomplete="off" maxlength="4" placeholder="••••" aria-label="관리자 비밀번호 4자리">
      <button type="button" class="btn" id="pinGo">확인</button>
    </div>
    <label class="remember" for="pinRemember">
      <input type="checkbox" id="pinRemember">
      <span>이 기기에서 기억하기</span>
    </label>
    <p class="msg" id="pinMsg"></p>
  </section>

  <section class="card" id="formCard" hidden>
    <div class="relockrow"><button type="button" class="relockbtn" id="pinRelock">🔒 다시 잠그기</button></div>
    <form id="form" novalidate>
      <div class="field">
        <label for="url">상품 링크 (쿠팡·도매 사이트 주소)</label>
        <input id="url" type="url" inputmode="url" placeholder="https://..." autocomplete="off" required>
      </div>
      <div class="field">
        <label for="name">상품명 <span class="opt">(선택)</span></label>
        <input id="name" type="text" placeholder="비우면 '소싱후보'로 저장돼요" autocomplete="off">
      </div>
      <div class="field">
        <label for="image">캡처 사진 <span class="opt">(선택)</span></label>
        <input id="image" type="file" accept="image/*">
        <img class="preview" id="preview" alt="고른 사진 미리보기">
      </div>
      <div class="field">
        <label for="memo">한 줄 메모 <span class="opt">(선택)</span></label>
        <textarea id="memo" placeholder="예: 도매꾹에서 봤는데 여기가 3천원 더 싸요"></textarea>
      </div>
      <button type="submit" class="btn primary" id="send">📥 소싱후보 폴더로 보내기</button>
      <p class="msg" id="sendMsg"></p>
    </form>
    <div class="aux">
      <a class="auxbtn" href="https://drive.google.com/drive/folders/1Jnj5wLmkBrvp5Mi_jn09CS-3xvkN__H9" target="_blank" rel="noopener noreferrer">📂 구글 드라이브 소싱후보 폴더 열기</a>
      <a class="auxbtn" href="https://drive.google.com/file/d/1tNzgENejJouzxWpxk6D-MISi4WpJdv/view" target="_blank" rel="noopener noreferrer">📄 직접판매 12월 보기</a>
    </div>
  </section>

  <p class="foot">세상만물 소싱 후보 창구 · 관리자 전용</p>
</main>
<div class="sm-toast" id="sourcingToast" role="status" aria-live="assertive">
  <span class="sm-toast-t1" id="sourcingToastT1"></span>
  <span class="sm-toast-t2" id="sourcingToastT2"></span>
</div>
<script>
(function(){
  var DRIVE_WEBHOOK_URL = 'https://script.google.com/macros/s/AKfycbyDet1VqdOmR1R_-Yk6O0vJjzrXyD69w53pR9AjMVjBPe84aEZ-pwaR8mGYTaCjeBfm/exec';
  var DRIVE_TOKEN = 'gaeop-1258-8003';
  var PIN_DJB2 = 3975321523; /* djb2('sawol-v1:8019') — 관리부 8019와 같은 비번 */
  var pinCard = document.getElementById('pinCard'), formCard = document.getElementById('formCard');
  var pinInput = document.getElementById('pin'), pinMsg = document.getElementById('pinMsg');
  var form = document.getElementById('form'), sendBtn = document.getElementById('send'), formMsg = document.getElementById('sendMsg');
  var imgInput = document.getElementById('image'), preview = document.getElementById('preview');
  var pinRemember = document.getElementById('pinRemember'), pinRelock = document.getElementById('pinRelock');
  var REMEMBER_KEY = 'sm_sourcing_remember';
  var imgData = '', unlocked = false;
  function djb2(str){ var h = 5381; for (var i = 0; i < str.length; i++) h = (((h * 33) ^ str.charCodeAt(i)) >>> 0); return h >>> 0; }
  function rememberGet(){ try { return localStorage.getItem(REMEMBER_KEY) === '1'; } catch (e) { return false; } }
  function rememberSet(on){ try { if (on) localStorage.setItem(REMEMBER_KEY, '1'); else localStorage.removeItem(REMEMBER_KEY); } catch (e) {} }
  function showForm(){
    pinCard.hidden = true; formCard.hidden = false;
    setTimeout(function(){ try { document.getElementById('url').focus(); } catch (e) {} }, 60);
  }
  function lockAgain(){
    unlocked = false; rememberSet(false);
    formCard.hidden = true; pinCard.hidden = false;
    pinInput.value = ''; pinMsg.textContent = ''; if (pinRemember) pinRemember.checked = false;
  }
  function checkPin(){
    var v = (pinInput.value || '').replace(/[^0-9]/g, '');
    if (v.length !== 4) { pinMsg.textContent = '4자리 비밀번호를 입력해 주세요.'; return; }
    if (djb2('sawol-v1:' + v) !== PIN_DJB2) { pinMsg.textContent = '비밀번호가 맞지 않아요.'; pinInput.value = ''; pinInput.focus(); return; }
    unlocked = true;
    rememberSet(!!(pinRemember && pinRemember.checked));
    showForm();
  }
  document.getElementById('pinGo').addEventListener('click', checkPin);
  if (pinRelock) pinRelock.addEventListener('click', lockAgain);
  pinInput.addEventListener('input', function(){ this.value = this.value.replace(/[^0-9]/g, '').slice(0, 4); });
  pinInput.addEventListener('keydown', function(ev){ if (ev.key === 'Enter') { ev.preventDefault(); checkPin(); } });
  if (rememberGet()) { unlocked = true; showForm(); }
  function nowKst(){
    var d = new Date(Date.now() + 9 * 3600 * 1000);
    function p(n){ return (n < 10 ? '0' : '') + n; }
    return d.getUTCFullYear() + '-' + p(d.getUTCMonth() + 1) + '-' + p(d.getUTCDate()) + ' ' + p(d.getUTCHours()) + ':' + p(d.getUTCMinutes());
  }
  function compress(file, cb){
    var reader = new FileReader();
    reader.onload = function(e){
      var img = new Image();
      img.onload = function(){
        var w = img.width, h = img.height, MAX = 1400;
        if (!w || !h) { cb(''); return; }
        if (w > MAX || h > MAX) { if (w > h) { h = Math.round(h * MAX / w); w = MAX; } else { w = Math.round(w * MAX / h); h = MAX; } }
        var c = document.createElement('canvas'); c.width = w; c.height = h;
        c.getContext('2d').drawImage(img, 0, 0, w, h);
        try { cb(c.toDataURL('image/jpeg', 0.8)); } catch (err) { cb(''); }
      };
      img.onerror = function(){ cb(''); };
      img.src = e.target.result;
    };
    reader.onerror = function(){ cb(''); };
    reader.readAsDataURL(file);
  }
  imgInput.addEventListener('change', function(){
    imgData = '';
    var f = this.files && this.files[0];
    if (!f) { preview.classList.remove('show'); preview.removeAttribute('src'); return; }
    compress(f, function(data){ imgData = data || ''; });
    try { preview.src = URL.createObjectURL(f); preview.classList.add('show'); } catch (e) {}
  });
  function setMsg(text, ok){ formMsg.textContent = text; formMsg.classList.toggle('ok', !!ok); }
  var toastEl = document.getElementById('sourcingToast'), toastT1 = document.getElementById('sourcingToastT1'), toastT2 = document.getElementById('sourcingToastT2');
  var toastTimer = null;
  function hideToast(){ clearTimeout(toastTimer); if (toastEl) toastEl.classList.remove('show'); }
  function showToast(ok, sub){
    if (!toastEl) return;
    toastT1.textContent = ok ? '✅ 소싱후보 폴더로 보냈어요!' : '❌ 전송 실패 · 다시 시도해 주세요';
    toastT2.textContent = sub || '';
    toastT2.style.display = sub ? '' : 'none';
    toastEl.classList.toggle('err', !ok);
    toastEl.classList.remove('show');
    void toastEl.offsetWidth;
    toastEl.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(hideToast, 3400);
  }
  if (toastEl) toastEl.addEventListener('click', hideToast);
  form.addEventListener('submit', function(ev){
    ev.preventDefault();
    var url = (document.getElementById('url').value || '').trim();
    if (!url) { setMsg('상품 링크를 붙여넣어 주세요.', false); return; }
    if (!/^https?:\/\//i.test(url)) url = 'https://' + url;
    var name = (document.getElementById('name').value || '').trim();
    var memo = (document.getElementById('memo').value || '').trim();
    var title = (name || '소싱후보').slice(0, 80);
    var note = '링크: ' + url;
    if (memo) note += '\n메모: ' + memo;
    note += '\n[등록자: 관리자]';
    var payload = { token: DRIVE_TOKEN, kind: 'sourcing', category: '소싱후보', title: title,
      note: note, image: imgData || '', created_at: nowKst(), staff: '김차현' };
    sendBtn.disabled = true; sendBtn.textContent = '☁️ 보내는 중...';
    setMsg('', true);
    function finish(ok){
      sendBtn.disabled = false; sendBtn.textContent = '📥 소싱후보 폴더로 보내기';
      if (!ok) { setMsg('⚠️ 못 보냈어요. 인터넷 연결을 확인하고 다시 눌러 주세요.', false); showToast(false, '인터넷 연결을 확인하고 다시 눌러 주세요'); return; }
      setMsg('✅ 소싱후보 폴더로 보냈어요 (' + payload.created_at + (imgData ? ' · 사진 포함' : '') + ')', true);
      showToast(true, '구글 드라이브 › 소싱후보 저장 완료 · ' + (imgData ? '사진 포함' : '사진 미포함'));
      document.getElementById('url').value = ''; document.getElementById('name').value = ''; document.getElementById('memo').value = '';
      imgInput.value = ''; imgData = ''; preview.classList.remove('show'); preview.removeAttribute('src');
    }
    try {
      fetch(DRIVE_WEBHOOK_URL, {
        method: 'POST', mode: 'no-cors',
        headers: { 'Content-Type': 'text/plain;charset=utf-8' },
        body: JSON.stringify(payload)
      }).then(function(){ finish(true); }).catch(function(){ finish(false); });
    } catch (e) { finish(false); }
  });
})();
</script>
</body>
</html>
'''

if __name__ == "__main__":
    main()
