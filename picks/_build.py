#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""꿀템 추천 상품 모음 페이지 빌더 → gaeop-repo/picks/"""
import html
import json
import os
import re
import shutil
from datetime import datetime, timezone, timedelta
from PIL import Image

ROOT = "/workspace"
OUT = os.path.join(ROOT, "gaeop-repo/picks")
IMG = os.path.join(OUT, "img")
os.makedirs(IMG, exist_ok=True)

# (slug, 이름, 카테고리, 할인율(정수 또는 None), 판매가, 정가(int 또는 None), 배지문구, 배송, 링크, 원본이미지)
CU = [
    # 🖥️ 2027-01-01 인스타(home.spoon_ 홈스푼 릴스 DhpCcktPZzI, 좋아요 137·댓글 1,035·공유 164)에서 확인한 100인치 액자형 빔스크린
    # (쿠팡 파트너스 AF1559399 · 간편 링크 만들기로 생성 → 302 Location에서 상품ID 9638986670·itemId 28799093360·vendorItemId 96385877720·lptag=AF1559399 확인)
    # 가격·배송은 쿠팡 인플루언서 스토어프론트(influencers.coupang.com/s/homespoon 공개 응답) 2027-01-01 21:55 KST 값: 판매가 113,200원·정가 113,200원(할인율 0)·무료배송·평점 4.0(리뷰 9)
    # 대표이미지는 쿠팡 상품 대표컷(thumbnail CDN 1000px)의 흰 여백을 잘라 890×890 정사각 크롭. 쿠팡 상품페이지 직접 열기는 이 브라우저에서 '사용권한 없음' 거부
    ("frame-beamscreen-100inch-homecinema", "액자형 빔스크린 100인치 (프레임형 홈시네마 TV 스크린 · 16:9 4K 암막 티타늄 크리스탈)", "디지털·가전", None, 113200, None, None, "무료배송",
     "https://link.coupang.com/a/jXt5KW0EdU", "downloads/2027-01-01_빔스크린_액자형_100인치/02_빔스크린_카드용_정사각크롭_890.png"),
    # 📹 2027-01-01 인스타(테크유니 tech_unnie_secret 릴스, 댓글 526개)에서 확인한 지넷 사이드캠 2채널 사이드 블랙박스
    # (쿠팡 파트너스 AF1559399 · 간편 링크 만들기 → 302 Location에서 상품ID 9783130261·itemId 29289355240·vendorItemId 96205133951·lptag=AF1559399 확인)
    # 실시간 가격 확인 불가(쿠팡 403, 파트너스 상품검색 0건) → 0(카드에 "가격 확인 →"). 참고: lowestprice.kr 기록 2026-11-23 249,000원
    ("gnet-sidecam-2ch-blackbox-wifi", "지넷 사이드캠 2채널 사이드 블랙박스 + WIFI 동글이 포함 측면 문콕 사각지대 사고 녹화 스마트폰 연동", "차량·생활", None, 0, None, None, None,
     "https://link.coupang.com/a/jXgUSG6dlA", "downloads/2027-01-01_지넷_사이드캠_블랙박스/01_지넷_사이드캠_쿠팡대표이미지_1000.jpg"),
    # 🔧 2027-01-01 인스타(_bestitem_ 릴스 Dhmc5zYuqhV)에서 확인한 공툴즈 휴대용 에어타카 콤프레샤 2종
    # (쿠팡 파트너스 AF1559399 · 간편 링크 만들기로 생성 → 302 Location에서 상품ID·lptag=AF1559399 확인)
    # 가격·정가·할인율은 쿠팡 스토어프론트(추천템 모음😀, influencers.coupang.com 공개 검색) 2027-01-01 18:45 KST 값
    ("gongtools-airtaka-compressor-makita", "마끼다 배터리호환 공툴즈 휴대용 에어타카 콤프레샤 컴프레셔 미니 무선 (배터리로 도는 미니 에어콤프레샤 · 에어 없이 공압 타카를 쏜다)", "차량·생활", 20, 119000, 150000, None, "무료배송",
     "https://link.coupang.com/a/jXgrxjVyP6", "downloads/2027-01-01_공툴즈_에어타카_콤프레샤/01_공툴즈_에어타카_콤프레샤_쿠팡대표이미지_1000.png"),
    ("gongtools-airtaka-compressor-dewalt", "디월트 배터리호환 공툴즈 휴대용 에어타카 콤프레샤 컴프레셔 미니 무선 (영상에 나온 디월트 배터리용 · 에어 없이 공압 타카를 쏜다)", "차량·생활", 20, 119000, 150000, None, "로켓배송",
     "https://link.coupang.com/a/jXgsOQb0iO", "downloads/2027-01-01_공툴즈_에어타카_콤프레샤/01_공툴즈_에어타카_콤프레샤_쿠팡대표이미지_1000.png"),
    # 🧽 2027-01-01 인스타에서 확인한 행주 6종 (쿠팡 파트너스 AF1559399 · 간편 링크로 생성 → 302에서 lptag=AF1559399 확인)
    ("oilpang-viscose-hangju-gray", "오일팡 비스코스 행주 그레이 (비스코스 100% · 세제 없이 물로 닦는 만능 행주)", "주방·욕실", None, 11550, None, None, "로켓배송",
     "https://link.coupang.com/a/jWJMUml0Nw", "downloads/2027-01-01_인스타_오일팡행주/01_오일팡행주_제품라벨.jpg"),
    ("salimtuntun-stainless-magic-hangju-black", "살림뜬뜬 얼룩없는 매직행주 블랙 (극세사 · 물자국·손자국 제거)", "주방·욕실", None, 0, None, None, "일반배송",
     "https://link.coupang.com/a/jWJhr3sNwq", "downloads/2027-01-01_인스타_살림뜬뜬_얼룩없는매직행주/01_얼룩없는매직행주_제품컷.jpg"),
    ("honeyhouse-microfiber-yosul-hangju", "허니하우스 극세사 요술행주 (물만 묻혀 인덕션·수전·세면대 물자국 제거)", "주방·욕실", None, 0, None, None, "일반배송",
     "https://link.coupang.com/a/jWJf3DLICO", "downloads/2027-01-01_인스타_허니하우스_요술행주_AI/01_요술행주_인덕션닦기.jpg"),
    ("gongguribing-kkaggeumi-yosul-hangju-10", "공구리빙 깔끄미 요술행주 극세사 유리 주방 차량, 10개", "주방·욕실", None, 17500, None, None, "일반배송",
     "https://link.coupang.com/a/jWJeKBh5cO", "downloads/2027-01-01_인스타_리빙스윗_블랙요술행주/01_깔끄미요술블랙행주.jpg"),
    ("actera-waterlock-yosul-hangju-10", "액테라 워터락 요술행주 물먹는 극세사 친수성 주방행주, 10개", "주방·욕실", None, 20930, None, None, "로켓배송",
     "https://link.coupang.com/a/jWJdpXsQge", "downloads/2027-01-01_인스타_쇼핑타임_액테라요술행주/01_액테라워터락요술행주.jpg"),
    ("eoldings-microfiber-magic-hangju-10", "[안심소재] 얼띵스 더 커지고 물자국없는 초극세사 다용도 매직 행주, 10개", "주방·욕실", None, 17000, None, None, "일반배송",
     "https://link.coupang.com/a/jWJbJbUGRw", "downloads/2027-01-01_인스타_히든아이템_요술행주/01_히든아이템_요술행주_제품.jpg"),
    ("camera-detector-door-alarm", "불법촬영카메라 탐지기+경보기 (호텔·숙소 숨은 카메라 탐지 · 문고리 경보기 · 빨간 뷰파인더 · 스트랩 포함)", "디지털·가전", None, 30000, None, None, "무료배송",
     "https://link.coupang.com/a/jTwoGRRO32", "work/shorts-camera-alarm-20261230/img/cd_clean.png"),
    ("gmktec-nucbox-k12-r7h255-16-512gb", "GMKtec NucBox K12 미니PC AMD 라이젠 7 H 255 (16GB · 512GB · 윈도우 11 프로 · 라데온 780M)", "디지털·가전", 23, 999000, 1299000, None, "로켓배송",
     "https://link.coupang.com/a/jS2caSlPwG", "work/shorts-gmktec-k12-20261230/img/gm_1.495_1.jpg"),
    ("aurzen-zip-tri-fold-projector", "AURZEN ZIP 3단 접이식 미니 빔프로젝터 (그레이 · 280g · 720p DLP · 100 ANSI 루멘 · 내장배터리)", "디지털·가전", None, 656200, None, None, "무료배송",
     "https://link.coupang.com/a/jS2Wbb5SUe", "work/shorts-aurzen-zip-20261230/img/aurzen_main_600.jpg"),
    ("idiyeo-coffee-mix-goldblend-100", "이디야 더 진한 스페셜 골드블렌드 커피믹스, 12g, 100개입, 1개", "먹거리", 48, 12920, 24900, None, "로켓배송",
     "https://link.coupang.com/a/jSi81ml2fQ", "work/shorts-20261229-evening/coupang/1-idiya-coffee.jpg"),
    ("remong-allergy-care-blanket-set", "르몽스 먼지없는 알러지케어 차렵이불 세트, 이불+베개커버 세트", "겨울·방한", 39, 47120, 77670, None, "로켓배송",
     "https://link.coupang.com/a/jSjaiBZbVc", "work/shorts-20261229-evening/coupang/2-remong-blanket.jpg"),
    ("doble-antibacterial-cutting-board-salmon", "도블레 칼집나지 않는 항균도마, 살몬, 1개", "주방·욕실", 68, 10050, 32000, None, "로켓배송",
     "https://link.coupang.com/a/jSjbj2X0xM", "work/shorts-20261229-evening/coupang/3-doble-board.jpg"),
    ("toesliving-steel-storage-rack-black-a", "투에스리빙 튼튼한 이동식 철제 수납 행거, 블랙A", "정리·수납", 33, 22320, 33500, None, "로켓배송",
     "https://link.coupang.com/a/jSjcpKnGA8", "work/shorts-20261229-evening/coupang/4-toesliving-rack.jpg"),
    ("hairsentic-seamless-hair-ties-500", "헤어센틱 짱짱한 무매듭 여성 머리끈 500개+파우치 5개", "생활", 82, 8900, 50000, None, "로켓배송",
     "https://link.coupang.com/a/jSjdtnv7mK", "work/shorts-20261229-evening/coupang/5-hairsentic-bands.jpg"),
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
    # ---- 2026-12-28 대량등록 200종(+061 스마트스토어 단독) SSMW-044~244 : 2026-12-29 반영 ----
    ("ssmw-044", "H-기둥식욕실선반 400 3단 스테인리스 욕실 화장실 수건 선반", "주방·욕실", 57100,
     "https://www.coupang.com/vp/products/8530028718?vendorItemId=96527515477",
     "gaeop-repo/picks/img/ssmw-044.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980648414"),
    ("ssmw-045", "H-기둥식욕조위선반 400 3단 스테인리스 욕실 수건 선반", "주방·욕실", 53000,
     "https://www.coupang.com/vp/products/6466687171?vendorItemId=96527526035",
     "gaeop-repo/picks/img/ssmw-045.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980611727"),
    ("ssmw-046", "H-기둥식욕조위선반 400 4단 스테인리스 욕실 선반 수납장", "주방·욕실", 56900,
     "https://www.coupang.com/vp/products/1695946613?vendorItemId=96527526017",
     "gaeop-repo/picks/img/ssmw-046.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980611728"),
    ("ssmw-047", "H-기둥식욕조위선반 600 3단 욕실 틈새 수납 선반", "주방·욕실", 59700,
     "https://www.coupang.com/vp/products/5229809002?vendorItemId=96527525985",
     "gaeop-repo/picks/img/ssmw-047.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980611729"),
    ("ssmw-048", "H-기둥식욕조위선반 600 4단 스테인리스 욕실 정리대", "주방·욕실", 66400,
     "https://www.coupang.com/vp/products/8531768856?vendorItemId=96527525979",
     "gaeop-repo/picks/img/ssmw-048.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980611730"),
    ("ssmw-049", "H-기둥식욕실선반 400 4단 스테인리스 욕실 수납 선반", "주방·욕실", 61500,
     "https://www.coupang.com/vp/products/1695946469?vendorItemId=96527525966",
     "gaeop-repo/picks/img/ssmw-049.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980611731"),
    ("ssmw-050", "H-기둥식욕실선반 400 5단 욕실 코너 수납 선반", "주방·욕실", 66700,
     "https://www.coupang.com/vp/products/1827732243?vendorItemId=96527525954",
     "gaeop-repo/picks/img/ssmw-050.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980611732"),
    ("ssmw-051", "H-기둥식욕실선반 600 3단 욕실 수건 선반장", "주방·욕실", 61500,
     None,
     "gaeop-repo/picks/img/ssmw-051.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980611733"),
    ("ssmw-052", "H-기둥식욕실선반 600 4단 스테인리스 욕실 정리 선반", "주방·욕실", 68400,
     "https://www.coupang.com/vp/products/9874743257?vendorItemId=96527525908",
     "gaeop-repo/picks/img/ssmw-052.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980611734"),
    ("ssmw-053", "H-기둥식욕실선반 600 5단 스테인리스 욕실 수납 선반", "주방·욕실", 75400,
     "https://www.coupang.com/vp/products/2164261230?vendorItemId=96527525901",
     "gaeop-repo/picks/img/ssmw-053.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980611735"),
    ("ssmw-054", "주방 싱크대선반 길이조절 600 1단 스테인리스 벽선반", "주방·욕실", 42000,
     "https://www.coupang.com/vp/products/4789128527?vendorItemId=96527559398",
     "gaeop-repo/picks/img/ssmw-054.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980613961"),
    ("ssmw-055", "주방 싱크대선반 길이조절 800 1단 스테인리스 정리선반", "주방·욕실", 49600,
     "https://www.coupang.com/vp/products/9521316348?vendorItemId=96527577624",
     "gaeop-repo/picks/img/ssmw-055.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980613963"),
    ("ssmw-056", "주방 싱크대선반 길이조절 1000 1단 스테인리스 벽선반", "주방·욕실", 57200,
     "https://www.coupang.com/vp/products/9887884677?vendorItemId=96527577614",
     "gaeop-repo/picks/img/ssmw-056.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980613964"),
    ("ssmw-057", "주방 싱크대선반 길이조절 600 2단 스테인리스 선반", "주방·욕실", 68000,
     "https://www.coupang.com/vp/products/9887884676?vendorItemId=96527577605",
     "gaeop-repo/picks/img/ssmw-057.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980613965"),
    ("ssmw-058", "주방 싱크대선반 길이조절 800 2단 스테인리스 선반", "주방·욕실", 77400,
     "https://www.coupang.com/vp/products/9555767404?vendorItemId=96527577599",
     "gaeop-repo/picks/img/ssmw-058.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980613966"),
    ("ssmw-059", "주방 싱크대선반 길이조절 1000 2단 스테인리스 선반", "주방·욕실", 90100,
     "https://www.coupang.com/vp/products/9775852587?vendorItemId=96527577598",
     "gaeop-repo/picks/img/ssmw-059.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980613967"),
    ("ssmw-060", "아멘다 싱크선반 1단 800 알루미늄 부엌 창문 선반", "주방·욕실", 45400,
     "https://www.coupang.com/vp/products/9172498289?vendorItemId=96527577581",
     "gaeop-repo/picks/img/ssmw-060.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980621013"),
    ("ssmw-061", "스테인리스 길이조절 식기건조대 600 800 1000 1단 2단", "주방·욕실", 46480,
     None,
     "gaeop-repo/picks/img/ssmw-061.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980621014"),
    ("ssmw-062", "사각압축봉 200cm 옷걸이봉 스테인리스 옷장 행거봉", "정리·수납", 13600,
     "https://www.coupang.com/vp/products/9887876023?vendorItemId=96527551532",
     "gaeop-repo/picks/img/ssmw-062.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980621015"),
    ("ssmw-063", "사각압축봉 80cm 미니커튼봉 창틀 압축봉", "정리·수납", 10100,
     "https://www.coupang.com/vp/products/9887875949?vendorItemId=96527551520",
     "gaeop-repo/picks/img/ssmw-063.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980621016"),
    ("ssmw-064", "원형 압축봉 25mm 길이조절 커튼봉 80 120 200 280", "정리·수납", 10400,
     "https://www.coupang.com/vp/products/8141410997?vendorItemId=96527551535",
     "gaeop-repo/picks/img/ssmw-064.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980621017"),
    ("ssmw-065", "사각압축봉 커튼봉 무타공 길이조절 80 120 200 280", "정리·수납", 10100,
     "https://www.coupang.com/vp/products/9887875942?vendorItemId=96527551503",
     "gaeop-repo/picks/img/ssmw-065.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980621018"),
    ("ssmw-066", "스텐 압축봉 무타공 커튼봉 80 100 180 280", "정리·수납", 12800,
     "https://www.coupang.com/vp/products/9696896340?vendorItemId=96527551490",
     "gaeop-repo/picks/img/ssmw-066.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980621019"),
    ("ssmw-067", "강력 스텐압축봉 100cm 옷걸이봉 옷장봉", "정리·수납", 14200,
     "https://www.coupang.com/vp/products/9887875920?vendorItemId=96527551474",
     "gaeop-repo/picks/img/ssmw-067.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980621020"),
    ("ssmw-068", "큰발압축봉 25mm 강력 옷걸이봉 80 120 200 280", "정리·수납", 10400,
     "https://www.coupang.com/vp/products/9681555939?vendorItemId=96527551459",
     "gaeop-repo/picks/img/ssmw-068.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980621021"),
    ("ssmw-069", "900x400x1800 5단 시스템선반 철제 베란다 다용도실 선반장", "정리·수납", 66100,
     "https://www.coupang.com/vp/products/7728434600?vendorItemId=96527551434",
     "gaeop-repo/picks/img/ssmw-069.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980625738"),
    ("ssmw-070", "600x300x1800 5단 베란다 수납선반 철제 틈새 선반장", "정리·수납", 50900,
     "https://www.coupang.com/vp/products/9551701618?vendorItemId=96527551330",
     "gaeop-repo/picks/img/ssmw-070.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980625739"),
    ("ssmw-071", "750x300x1500 5단 무볼트 조립식 앵글 철제선반", "정리·수납", 54700,
     "https://www.coupang.com/vp/products/9784199947?vendorItemId=96527551302",
     "gaeop-repo/picks/img/ssmw-071.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980625740"),
    ("ssmw-072", "5단선반 베란다 펜트리 철제 수납선반장 창고앵글 랙", "정리·수납", 50900,
     "https://www.coupang.com/vp/products/7279495451?vendorItemId=96527551278",
     "gaeop-repo/picks/img/ssmw-072.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980625741"),
    ("ssmw-073", "메탈선반 600 3단 조립식 창고 다용도실 선반장", "정리·수납", 54700,
     "https://www.coupang.com/vp/products/9887875888?vendorItemId=96527551240",
     "gaeop-repo/picks/img/ssmw-073.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980625742"),
    ("ssmw-074", "홈메탈선반 900 3단 철제 진열장 조립식 앵글 선반장", "정리·수납", 58500,
     "https://www.coupang.com/vp/products/9887875922?vendorItemId=96527551239",
     "gaeop-repo/picks/img/ssmw-074.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980625743"),
    ("ssmw-075", "홈메탈선반 900 4단 철제 창고선반 베란다 앵글 정리랙", "정리·수납", 74400,
     "https://www.coupang.com/vp/products/9887875852?vendorItemId=96527551238",
     "gaeop-repo/picks/img/ssmw-075.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980625744"),
    ("ssmw-076", "홈메탈선반 900 5단 대형 선반수납장 다용도 진열대", "정리·수납", 87100,
     "https://www.coupang.com/vp/products/9887879900?vendorItemId=96527564151",
     "gaeop-repo/picks/img/ssmw-076.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980625745"),
    ("ssmw-077", "450x1200x1500 4단 업소용선반 대형 철제 정리선반", "정리·수납", 149800,
     "https://www.coupang.com/vp/products/9201964854?vendorItemId=96527551224",
     "gaeop-repo/picks/img/ssmw-077.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980625746"),
    ("ssmw-078", "450x1200x1800 5단 대형 진열대 창고 정리선반", "정리·수납", 131900,
     "https://www.coupang.com/vp/products/1223571152?vendorItemId=96527551198",
     "gaeop-repo/picks/img/ssmw-078.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980625747"),
    ("ssmw-079", "실버메탈 화분대 2단 철제 화분받침대 다육이 선반", "정리·수납", 51600,
     "https://www.coupang.com/vp/products/9878734661?vendorItemId=96527551436",
     "gaeop-repo/picks/img/ssmw-079.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980625748"),
    ("ssmw-080", "고릴라랙 1200 3단 90 앵글선반 베란다 철제 랙", "정리·수납", 114700,
     "https://www.coupang.com/vp/products/6095464896?vendorItemId=96527551379",
     "gaeop-repo/picks/img/ssmw-080.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980625749"),
    ("ssmw-081", "이동식행거 1005호 미니 틈새 낮은 옷행거 철제 스탠드", "정리·수납", 50800,
     "https://www.coupang.com/vp/products/9773871752?vendorItemId=96527577575",
     "gaeop-repo/picks/img/ssmw-081.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980639816"),
    ("ssmw-082", "이동식행거 1001호 튼튼한 파이프 옷걸이거치대", "정리·수납", 74900,
     "https://www.coupang.com/vp/products/9887884749?vendorItemId=96527577553",
     "gaeop-repo/picks/img/ssmw-082.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980639817"),
    ("ssmw-083", "이동식 2단행거 800호 옷장 의류매장 이동 옷봉 행거", "정리·수납", 84200,
     "https://www.coupang.com/vp/products/4827032026?vendorItemId=96527577545",
     "gaeop-repo/picks/img/ssmw-083.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980639818"),
    ("ssmw-084", "파이프행거 1M x 1.2M 1단 이동식 수납 스탠드 옷행거", "정리·수납", 19300,
     "https://www.coupang.com/vp/products/8591351487?vendorItemId=96527577538",
     "gaeop-repo/picks/img/ssmw-084.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980639819"),
    ("ssmw-085", "오슬로 이동식 행거 옷선반 수납장 원목 틈새 행거", "정리·수납", 57300,
     "https://www.coupang.com/vp/products/9887884634?vendorItemId=96527577439",
     "gaeop-repo/picks/img/ssmw-085.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980639820"),
    ("ssmw-086", "슬라이드바 소 욕실 샤워기 걸이 거치대 수전 홀더", "주방·욕실", 24300,
     "https://www.coupang.com/vp/products/4838044517?vendorItemId=96527597185",
     "gaeop-repo/picks/img/ssmw-086.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980646242"),
    ("ssmw-087", "슬라이드바 로체3 MG 샤워헤드 거치대 각도조절 홀더", "주방·욕실", 53200,
     "https://www.coupang.com/vp/products/9832532934?vendorItemId=96527597181",
     "gaeop-repo/picks/img/ssmw-087.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980646243"),
    ("ssmw-088", "슬라이드바 로체3 BN 욕실 샤워기거치대 고정홀더", "주방·욕실", 35200,
     "https://www.coupang.com/vp/products/9887891952?vendorItemId=96527597170",
     "gaeop-repo/picks/img/ssmw-088.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980646244"),
    ("ssmw-089", "슬라이드바 샤워기 거치대 교체 무타공 고정홀더 4type", "주방·욕실", 29600,
     "https://www.coupang.com/vp/products/9887891941?vendorItemId=96527597160",
     "gaeop-repo/picks/img/ssmw-089.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980646245"),
    ("ssmw-090", "슬라이드바 사각 샤워기홀더 샤워대 욕실 거치대", "주방·욕실", 36500,
     "https://www.coupang.com/vp/products/8732464529?vendorItemId=96527597146",
     "gaeop-repo/picks/img/ssmw-090.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980646246"),
    ("ssmw-091", "슬라이드바 50 샤워기걸이 샤워바 고정홀더 거치대", "주방·욕실", 29600,
     "https://www.coupang.com/vp/products/9850703080?vendorItemId=96527597145",
     "gaeop-repo/picks/img/ssmw-091.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980646247"),
    ("ssmw-092", "해바라기행거 신형 슬라이드바 샤워바 욕실 거치대", "주방·욕실", 12900,
     "https://www.coupang.com/vp/products/6622467331?vendorItemId=96527597141",
     "gaeop-repo/picks/img/ssmw-092.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980646248"),
    ("ssmw-093", "서랍형수납장 폭좁은 틈새수납 미니 슬라이드 수납장", "정리·수납", 29500,
     "https://www.coupang.com/vp/products/9866043568?vendorItemId=96527918998",
     "gaeop-repo/picks/img/ssmw-093.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861569"),
    ("ssmw-094", "주방수납장 틈새장 팬트리장 미니서랍장 슬라이딩", "정리·수납", 50400,
     "https://www.coupang.com/vp/products/9785450320?vendorItemId=96527899116",
     "gaeop-repo/picks/img/ssmw-094.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861570"),
    ("ssmw-095", "플라스틱서랍장 3단 서랍 미니 폭좁은 슬림 틈새수납", "정리·수납", 38200,
     "https://www.coupang.com/vp/products/9737583892?vendorItemId=96527899005",
     "gaeop-repo/picks/img/ssmw-095.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861571"),
    ("ssmw-096", "베들레헴 이동식 트롤리 트레이선반 틈새수납장", "정리·수납", 69600,
     "https://www.coupang.com/vp/products/9888005372?vendorItemId=96527898723",
     "gaeop-repo/picks/img/ssmw-096.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861572"),
    ("ssmw-097", "사이드 선반 보조협탁 미니 침대 틈새 수납", "정리·수납", 37300,
     "https://www.coupang.com/vp/products/9888005961?vendorItemId=96527898523",
     "gaeop-repo/picks/img/ssmw-097.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861573"),
    ("ssmw-098", "정리선반 대 현관수납장 좁은틈새 오픈 미니철제", "정리·수납", 16100,
     "https://www.coupang.com/vp/products/9860083186?vendorItemId=96527898310",
     "gaeop-repo/picks/img/ssmw-098.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861574"),
    ("ssmw-099", "투명모듈선반 소파 침대 다용도수납 보조 선반", "정리·수납", 59100,
     "https://www.coupang.com/vp/products/9665013769?vendorItemId=96527898220",
     "gaeop-repo/picks/img/ssmw-099.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861575"),
    ("ssmw-100", "다용도정리함 탕비실수납함 플라스틱서랍 슬라이딩보관함", "정리·수납", 29500,
     "https://www.coupang.com/vp/products/9888005128?vendorItemId=96527898153",
     "gaeop-repo/picks/img/ssmw-100.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861576"),
    ("ssmw-101", "페이즐리퀼트 쇼파러그 면러그 미니 순면 러그", "인테리어", 58500,
     "https://www.coupang.com/vp/products/9785454431?vendorItemId=96527898023",
     "gaeop-repo/picks/img/ssmw-101.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861577"),
    ("ssmw-102", "헤링본퀼트 러그 카페트 여름용 원룸 러그", "인테리어", 32300,
     "https://www.coupang.com/vp/products/9785454482?vendorItemId=96527897963",
     "gaeop-repo/picks/img/ssmw-102.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861578"),
    ("ssmw-103", "고양이퀼트 현관러그 주방매트 순면 발매트", "인테리어", 32300,
     "https://www.coupang.com/vp/products/9785454650?vendorItemId=96527919042",
     "gaeop-repo/picks/img/ssmw-103.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861579"),
    ("ssmw-104", "강아지퀼트 쇼파커버 여름 패드 방석매트", "인테리어", 32300,
     "https://www.coupang.com/vp/products/9853049620?vendorItemId=96527918861",
     "gaeop-repo/picks/img/ssmw-104.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861580"),
    ("ssmw-105", "모노피쉬퀼트 쇼파러그 순면 러그 카페트", "인테리어", 32300,
     "https://www.coupang.com/vp/products/6088032398?vendorItemId=96527899077",
     "gaeop-repo/picks/img/ssmw-105.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861581"),
    ("ssmw-106", "잉카코끼리 소형카페트 극세사 빈티지 거실패드", "인테리어", 48300,
     "https://www.coupang.com/vp/products/9785454825?vendorItemId=96527898797",
     "gaeop-repo/picks/img/ssmw-106.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861582"),
    ("ssmw-107", "사이잘비잔틴 호텔 발매트 현관카페트 주방발판", "인테리어", 26300,
     "https://www.coupang.com/vp/products/6324074818?vendorItemId=96527898576",
     "gaeop-repo/picks/img/ssmw-107.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861583"),
    ("ssmw-108", "오리엔트카페트 북유럽 극세사 거실 대형 카페트", "인테리어", 159700,
     "https://www.coupang.com/vp/products/8416311971?vendorItemId=96527898431",
     "gaeop-repo/picks/img/ssmw-108.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861584"),
    ("ssmw-109", "클라우드 극세사발매트 주방매트 싱크대 베란다 러그", "인테리어", 44400,
     "https://www.coupang.com/vp/products/6087485757?vendorItemId=96527898293",
     "gaeop-repo/picks/img/ssmw-109.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861585"),
    ("ssmw-110", "코코라인 현관카페트 무지개 발매트 미니 러그", "인테리어", 23300,
     "https://www.coupang.com/vp/products/8454915903?vendorItemId=96527898234",
     "gaeop-repo/picks/img/ssmw-110.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861586"),
    ("ssmw-111", "무지개 러그 키즈 카페트 극세사 거실 매트", "인테리어", 48500,
     "https://www.coupang.com/vp/products/6318270163?vendorItemId=96527898179",
     "gaeop-repo/picks/img/ssmw-111.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861587"),
    ("ssmw-112", "플랫러그 거실 사계절 카페트매트 대형", "인테리어", 118800,
     "https://www.coupang.com/vp/products/7139106498?vendorItemId=96527898089",
     "gaeop-repo/picks/img/ssmw-112.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861588"),
    ("ssmw-113", "롤매트 현관 코일바닥재 업소용 발매트", "주방·욕실", 66000,
     "https://www.coupang.com/vp/products/9888012972?vendorItemId=96527918982",
     "gaeop-repo/picks/img/ssmw-113.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861718"),
    ("ssmw-114", "엔트랩매트 5-120cm 욕실 미끄럼방지 발매트", "주방·욕실", 43000,
     "https://www.coupang.com/vp/products/9230768167?vendorItemId=96527918852",
     "gaeop-repo/picks/img/ssmw-114.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861719"),
    ("ssmw-115", "양면코일매트 120cm 호텔 발매트 현관 러그", "주방·욕실", 107400,
     "https://www.coupang.com/vp/products/9681011740?vendorItemId=96527899050",
     "gaeop-repo/picks/img/ssmw-115.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861720"),
    ("ssmw-116", "단면코일매트 120cm 패턴 현관 바닥재", "주방·욕실", 76300,
     "https://www.coupang.com/vp/products/8529537582?vendorItemId=96527898705",
     "gaeop-repo/picks/img/ssmw-116.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861721"),
    ("ssmw-117", "인조잔디매트 90cm 현관 발매트 미끄럼방지", "주방·욕실", 42000,
     "https://www.coupang.com/vp/products/9888006927?vendorItemId=96527898525",
     "gaeop-repo/picks/img/ssmw-117.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861722"),
    ("ssmw-118", "야자수매트 120cm 코코넛 발매트 출입구", "주방·욕실", 122000,
     "https://www.coupang.com/vp/products/9888005351?vendorItemId=96527898386",
     "gaeop-repo/picks/img/ssmw-118.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861723"),
    ("ssmw-119", "야자수매트 90cm 업소용 현관 코코넛 매트", "주방·욕실", 99100,
     "https://www.coupang.com/vp/products/9888005117?vendorItemId=96527898287",
     "gaeop-repo/picks/img/ssmw-119.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861724"),
    ("ssmw-120", "인조잔디 발매트 현관 신발털이 매트", "주방·욕실", 38200,
     "https://www.coupang.com/vp/products/9888005905?vendorItemId=96527898204",
     "gaeop-repo/picks/img/ssmw-120.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861725"),
    ("ssmw-121", "인조잔디현관매트 무지 중 업소용 깔판", "주방·욕실", 20700,
     "https://www.coupang.com/vp/products/1363959040?vendorItemId=96527898132",
     "gaeop-repo/picks/img/ssmw-121.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861726"),
    ("ssmw-122", "주방매트 싱크대 발매트 PVC 북유럽 쿠션 매트", "주방·욕실", 23900,
     "https://www.coupang.com/vp/products/9888004902?vendorItemId=96527898002",
     "gaeop-repo/picks/img/ssmw-122.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861727"),
    ("ssmw-123", "원형김장매트 140cm 김장용 방수 매트", "주방·욕실", 17600,
     "https://www.coupang.com/vp/products/9888013825?vendorItemId=96527920552",
     "gaeop-repo/picks/img/ssmw-123.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861728"),
    ("ssmw-124", "원형김장매트 90cm 김치버무리기 김장판", "주방·욕실", 15300,
     "https://www.coupang.com/vp/products/9888016737?vendorItemId=96527927968",
     "gaeop-repo/picks/img/ssmw-124.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861729"),
    ("ssmw-125", "창문 사생활보호 필름 안개시트지 베란다 시트", "인테리어", 19400,
     "https://www.coupang.com/vp/products/9888012961?vendorItemId=96527919014",
     "gaeop-repo/picks/img/ssmw-125.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861730"),
    ("ssmw-126", "암막 유리창시트 자외선차단 창문필름", "인테리어", 21500,
     "https://www.coupang.com/vp/products/9888013148?vendorItemId=96527918867",
     "gaeop-repo/picks/img/ssmw-126.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861731"),
    ("ssmw-127", "투명 유리창시트 반투명 시트지 창문필름", "인테리어", 19400,
     "https://www.coupang.com/vp/products/9888005230?vendorItemId=96527899108",
     "gaeop-repo/picks/img/ssmw-127.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861732"),
    ("ssmw-128", "창문필름 5M 사생활보호 자외선차단 단열시트지", "인테리어", 31900,
     "https://www.coupang.com/vp/products/9888016995?vendorItemId=96527927809",
     "gaeop-repo/picks/img/ssmw-128.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861733"),
    ("ssmw-129", "창문필름 사생활보호 암막시트지 유리 썬팅지", "인테리어", 31900,
     "https://www.coupang.com/vp/products/7438706464?vendorItemId=96527898675",
     "gaeop-repo/picks/img/ssmw-129.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861734"),
    ("ssmw-130", "창문필름 10M 유리시트지 불투명 썬팅지", "인테리어", 57200,
     "https://www.coupang.com/vp/products/9888016738?vendorItemId=96527927687",
     "gaeop-repo/picks/img/ssmw-130.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861735"),
    ("ssmw-131", "창문필름 암막시트지 사생활보호 무점착 썬팅지", "인테리어", 35800,
     "https://www.coupang.com/vp/products/9888006376?vendorItemId=96527898671",
     "gaeop-repo/picks/img/ssmw-131.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861736"),
    ("ssmw-132", "창문필름 10M 암막시트지 자외선차단 유리 썬팅", "인테리어", 62000,
     "https://www.coupang.com/vp/products/9841605372?vendorItemId=96527927453",
     "gaeop-repo/picks/img/ssmw-132.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861737"),
    ("ssmw-133", "창문필름 5M 망입유리시트지 안개시트 무점착", "인테리어", 35800,
     "https://www.coupang.com/vp/products/9888014652?vendorItemId=96527920591",
     "gaeop-repo/picks/img/ssmw-133.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861831"),
    ("ssmw-134", "창문필름 4M 사생활보호 아파트 썬팅 햇빛차단", "인테리어", 31000,
     "https://www.coupang.com/vp/products/9888017066?vendorItemId=96527927942",
     "gaeop-repo/picks/img/ssmw-134.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861832"),
    ("ssmw-135", "창문필름 3M 유리문시트지 불투명 안개시트", "인테리어", 26200,
     "https://www.coupang.com/vp/products/9853056405?vendorItemId=96527927872",
     "gaeop-repo/picks/img/ssmw-135.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861833"),
    ("ssmw-136", "암막시트 창문시트지 무점착 사생활보호 필름", "인테리어", 21000,
     "https://www.coupang.com/vp/products/9888006650?vendorItemId=96527898433",
     "gaeop-repo/picks/img/ssmw-136.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861834"),
    ("ssmw-137", "암막시트 10M 무점착 창문시트지 베란다 필름", "인테리어", 36400,
     "https://www.coupang.com/vp/products/9888016800?vendorItemId=96527927843",
     "gaeop-repo/picks/img/ssmw-137.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861835"),
    ("ssmw-138", "암막시트 5M 창문 시트지 불투명 단열", "인테리어", 21000,
     "https://www.coupang.com/vp/products/2123024446?vendorItemId=96527927773",
     "gaeop-repo/picks/img/ssmw-138.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861836"),
    ("ssmw-139", "암막시트 2.5M 창문 햇빛차단 유리시트지", "인테리어", 16600,
     "https://www.coupang.com/vp/products/9198151549?vendorItemId=96527927705",
     "gaeop-repo/picks/img/ssmw-139.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861837"),
    ("ssmw-140", "템파보드시트지 10장 단열 폼블럭 벽지", "인테리어", 83900,
     "https://www.coupang.com/vp/products/9888016710?vendorItemId=96527927420",
     "gaeop-repo/picks/img/ssmw-140.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861838"),
    ("ssmw-141", "블럭아이 2.3M 벽돌시트지 접착식 파벽돌 폼블럭", "인테리어", 24300,
     "https://www.coupang.com/vp/products/6432110584?vendorItemId=96527920489",
     "gaeop-repo/picks/img/ssmw-141.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861839"),
    ("ssmw-142", "블럭아이 10장 파벽돌시트지 폼블럭 벽지", "인테리어", 86300,
     "https://www.coupang.com/vp/products/9855525142?vendorItemId=96527920346",
     "gaeop-repo/picks/img/ssmw-142.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861840"),
    ("ssmw-143", "블럭아이 9.5M 폼블럭벽지 벽돌 시트지 단열", "인테리어", 85000,
     "https://www.coupang.com/vp/products/6874878802?vendorItemId=96527920309",
     "gaeop-repo/picks/img/ssmw-143.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861841"),
    ("ssmw-144", "친환경 단열벽지 2.5M 로제 접착식 방한 벽지", "겨울·방한", 21300,
     "https://www.coupang.com/vp/products/9888017523?vendorItemId=96527927953",
     "gaeop-repo/picks/img/ssmw-144.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861842"),
    ("ssmw-145", "친환경 단열벽지 로제 접착식 거실 포인트 벽지", "겨울·방한", 64800,
     "https://www.coupang.com/vp/products/9332575558?vendorItemId=96527898351",
     "gaeop-repo/picks/img/ssmw-145.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861843"),
    ("ssmw-146", "친환경 단열벽지 10M 곰팡이방지 접착 3D 벽지", "겨울·방한", 64800,
     "https://www.coupang.com/vp/products/9888016782?vendorItemId=96527927849",
     "gaeop-repo/picks/img/ssmw-146.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861844"),
    ("ssmw-147", "스툴 대 수납 쇼파발받침 현관벤치 패브릭 낮은의자", "정리·수납", 35500,
     "https://www.coupang.com/vp/products/9694100235?vendorItemId=96527927798",
     "gaeop-repo/picks/img/ssmw-147.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861845"),
    ("ssmw-148", "스툴 대형 수납벤치의자 풋스툴 보조 낮은 쇼파발받침", "정리·수납", 35500,
     "https://www.coupang.com/vp/products/9888016928?vendorItemId=96527927756",
     "gaeop-repo/picks/img/ssmw-148.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861846"),
    ("ssmw-149", "스툴 중 가죽 수납형 미니 스텝 화장대 낮은의자", "정리·수납", 21600,
     "https://www.coupang.com/vp/products/9782514020?vendorItemId=96527927606",
     "gaeop-repo/picks/img/ssmw-149.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861847"),
    ("ssmw-150", "스툴 중 풋스툴 미니의자 패브릭 보조 낮은 스툴", "정리·수납", 21600,
     "https://www.coupang.com/vp/products/9888016622?vendorItemId=96527927603",
     "gaeop-repo/picks/img/ssmw-150.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861848"),
    ("ssmw-151", "스툴 대형 접이식 수납형 패브릭 현관벤치 의자", "정리·수납", 35500,
     "https://www.coupang.com/vp/products/8648027854?vendorItemId=96527927302",
     "gaeop-repo/picks/img/ssmw-151.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861849"),
    ("ssmw-152", "스툴 중형 등받이없는의자 소파발받침 보조 스툴", "정리·수납", 21600,
     "https://www.coupang.com/vp/products/9888013649?vendorItemId=96527920585",
     "gaeop-repo/picks/img/ssmw-152.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861850"),
    ("ssmw-153", "스툴 소형 패브릭 낮은의자 수납 스툴 미니", "정리·수납", 16600,
     "https://www.coupang.com/vp/products/9766609530?vendorItemId=96527920525",
     "gaeop-repo/picks/img/ssmw-153.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861929"),
    ("ssmw-154", "스툴의자 보조수납 낮은 스툴 미니 화장대 풋", "정리·수납", 21600,
     "https://www.coupang.com/vp/products/9888016664?vendorItemId=96527928016",
     "gaeop-repo/picks/img/ssmw-154.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861930"),
    ("ssmw-155", "리브리움 전자레인지선반 밥솥다이 슬림 오븐 렌지대", "주방·욕실", 24300,
     "https://www.coupang.com/vp/products/8426764538?vendorItemId=96527898133",
     "gaeop-repo/picks/img/ssmw-155.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861931"),
    ("ssmw-156", "전자레인지선반 렌지장 렌지대 밥솥다이 수납장", "주방·욕실", 29200,
     "https://www.coupang.com/vp/products/9520215615?vendorItemId=96527898028",
     "gaeop-repo/picks/img/ssmw-156.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861932"),
    ("ssmw-157", "전자렌지대 수납장 밥솥선반 렌지대 원목 오븐장", "주방·욕실", 62200,
     "https://www.coupang.com/vp/products/9888005637?vendorItemId=96527897975",
     "gaeop-repo/picks/img/ssmw-157.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861933"),
    ("ssmw-158", "방풍비닐 현관문 방문 방풍막 바람막이 방한커튼", "겨울·방한", 16300,
     "https://www.coupang.com/vp/products/9888016567?vendorItemId=96527927713",
     "gaeop-repo/picks/img/ssmw-158.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861934"),
    ("ssmw-159", "슬림대차 바구니 접이식구르마 운반카트 끌차", "정리·수납", 36900,
     "https://www.coupang.com/vp/products/9888014800?vendorItemId=96527918933",
     "gaeop-repo/picks/img/ssmw-159.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861935"),
    ("ssmw-160", "방풍비닐 현관용 120x210 방풍막 바람막이", "겨울·방한", 20200,
     "https://www.coupang.com/vp/products/287298535?vendorItemId=96527927443",
     "gaeop-repo/picks/img/ssmw-160.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861936"),
    ("ssmw-161", "방풍비닐 현관용 초특대형 200x240 방풍막", "겨울·방한", 23700,
     "https://www.coupang.com/vp/products/6235599066?vendorItemId=96527927247",
     "gaeop-repo/picks/img/ssmw-161.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861937"),
    ("ssmw-162", "방풍비닐 커튼 우레탄 창문 우풍차단 투명 바람막이", "겨울·방한", 17500,
     "https://www.coupang.com/vp/products/9888013808?vendorItemId=96527920565",
     "gaeop-repo/picks/img/ssmw-162.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861938"),
    ("ssmw-163", "방풍비닐 방문용 90x210 현관문 바람막이", "겨울·방한", 17700,
     "https://www.coupang.com/vp/products/8966650775?vendorItemId=96527920500",
     "gaeop-repo/picks/img/ssmw-163.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861939"),
    ("ssmw-164", "자석방풍막 150x230 대형 방풍비닐커튼 우풍차단", "겨울·방한", 20600,
     "https://www.coupang.com/vp/products/9766609069?vendorItemId=96527920536",
     "gaeop-repo/picks/img/ssmw-164.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861940"),
    ("ssmw-165", "두꺼운 방풍막 외풍차단비닐 현관문 방풍커튼", "겨울·방한", 37800,
     "https://www.coupang.com/vp/products/9888015251?vendorItemId=96527920429",
     "gaeop-repo/picks/img/ssmw-165.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861941"),
    ("ssmw-166", "두꺼운 방풍막 120x220 베란다 바람막이 방풍비닐", "겨울·방한", 42800,
     "https://www.coupang.com/vp/products/9882131138?vendorItemId=96527920409",
     "gaeop-repo/picks/img/ssmw-166.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861942"),
    ("ssmw-167", "두꺼운 방풍막 100x220 방한비닐커튼 현관 바람막이", "겨울·방한", 40200,
     "https://www.coupang.com/vp/products/9888013751?vendorItemId=96527920360",
     "gaeop-repo/picks/img/ssmw-167.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861943"),
    ("ssmw-168", "두꺼운 방풍막 90x210 우풍차단 문 바람막이 커튼", "겨울·방한", 37800,
     "https://www.coupang.com/vp/products/9888013526?vendorItemId=96527920338",
     "gaeop-repo/picks/img/ssmw-168.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861944"),
    ("ssmw-169", "두꺼운 방풍막 150x230 대형 방풍비닐커튼 현관문", "겨울·방한", 47800,
     "https://www.coupang.com/vp/products/9770293220?vendorItemId=96527920264",
     "gaeop-repo/picks/img/ssmw-169.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861945"),
    ("ssmw-170", "자석방풍막 90x210 방풍비닐 문 우풍차단 방한커튼", "겨울·방한", 17500,
     "https://www.coupang.com/vp/products/6183798021?vendorItemId=96527920205",
     "gaeop-repo/picks/img/ssmw-170.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861946"),
    ("ssmw-171", "특수 외풍차단비닐 창문용 우풍 방풍지 단열필름", "겨울·방한", 12100,
     "https://www.coupang.com/vp/products/9775406300?vendorItemId=96527920195",
     "gaeop-repo/picks/img/ssmw-171.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861947"),
    ("ssmw-172", "단열시트 10M 창문용 뽁뽁이 에어캡 방풍 보온", "겨울·방한", 21500,
     "https://www.coupang.com/vp/products/9888013502?vendorItemId=96527920166",
     "gaeop-repo/picks/img/ssmw-172.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980861948"),
    ("ssmw-173", "단열시트 20M 뽁뽁이 창문 에어캡 방풍 난방", "겨울·방한", 40900,
     "https://www.coupang.com/vp/products/8530609045?vendorItemId=96527920158",
     "gaeop-repo/picks/img/ssmw-173.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862035"),
    ("ssmw-174", "단열시트 창문 방한 뽁뽁이 에어캡 보온 방풍", "겨울·방한", 21500,
     "https://www.coupang.com/vp/products/9888017660?vendorItemId=96527928042",
     "gaeop-repo/picks/img/ssmw-174.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862036"),
    ("ssmw-175", "3중 튜브투명문풍지 10M 외풍차단 베란다 문풍지", "겨울·방한", 13300,
     "https://www.coupang.com/vp/products/9176455195?vendorItemId=96527927957",
     "gaeop-repo/picks/img/ssmw-175.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862037"),
    ("ssmw-176", "물흡수테이프 2M 소 2P 베란다 창문 결로 방지", "겨울·방한", 10700,
     "https://www.coupang.com/vp/products/4583501941?vendorItemId=96527927914",
     "gaeop-repo/picks/img/ssmw-176.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862038"),
    ("ssmw-177", "물흡수테이프 2M 중 2P 창문 창틀 결로 습기제거", "겨울·방한", 12600,
     "https://www.coupang.com/vp/products/6840674277?vendorItemId=96527927906",
     "gaeop-repo/picks/img/ssmw-177.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862039"),
    ("ssmw-178", "이동식 빨래바구니 1단 세탁물 수거함 세탁함", "정리·수납", 20500,
     "https://www.coupang.com/vp/products/9178014389?vendorItemId=96527898875",
     "gaeop-repo/picks/img/ssmw-178.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862040"),
    ("ssmw-179", "대용량 재활용분리수거함 분리수거 거치대 수거통", "정리·수납", 13500,
     "https://www.coupang.com/vp/products/9888005236?vendorItemId=96527898744",
     "gaeop-repo/picks/img/ssmw-179.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862041"),
    ("ssmw-180", "음식물쓰레기통 홀더 분리 가정용 수거통 싱크대", "정리·수납", 14500,
     "https://www.coupang.com/vp/products/8430622188?vendorItemId=96527898657",
     "gaeop-repo/picks/img/ssmw-180.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862042"),
    ("ssmw-181", "플라스틱 과일박스 대형 물류 P박스 김치박스", "정리·수납", 13900,
     "https://www.coupang.com/vp/products/9888005088?vendorItemId=96527898439",
     "gaeop-repo/picks/img/ssmw-181.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862043"),
    ("ssmw-182", "이사박스 5호 이삿짐정리 단프라 PP 포장박스", "정리·수납", 19600,
     "https://www.coupang.com/vp/products/9888017221?vendorItemId=96527927632",
     "gaeop-repo/picks/img/ssmw-182.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862044"),
    ("ssmw-183", "이사박스 10호 이사짐포장 셀프 이삿짐정리 박스", "정리·수납", 23300,
     "https://www.coupang.com/vp/products/9888017054?vendorItemId=96527927515",
     "gaeop-repo/picks/img/ssmw-183.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862045"),
    ("ssmw-184", "포장이사박스 이사짐센터 대형 프라스틱 박스", "정리·수납", 17200,
     "https://www.coupang.com/vp/products/9888006459?vendorItemId=96527898277",
     "gaeop-repo/picks/img/ssmw-184.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862046"),
    ("ssmw-185", "단프라 리빙박스 수납정리함 폴딩 옷수납 박스", "정리·수납", 15100,
     "https://www.coupang.com/vp/products/6462561795?vendorItemId=96527898183",
     "gaeop-repo/picks/img/ssmw-185.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862047"),
    ("ssmw-186", "언더베드 미니 침대밑수납 리빙박스 패브릭 정리함", "정리·수납", 13200,
     "https://www.coupang.com/vp/products/9888006616?vendorItemId=96527897984",
     "gaeop-repo/picks/img/ssmw-186.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862048"),
    ("ssmw-187", "언더베드 대 투명수납정리함 옷 리빙박스", "정리·수납", 19400,
     "https://www.coupang.com/vp/products/9862859504?vendorItemId=96527920241",
     "gaeop-repo/picks/img/ssmw-187.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862049"),
    ("ssmw-188", "우드 요가매트 운동 와이드 논슬립 대형 매트", "뷰티·건강", 33800,
     "https://www.coupang.com/vp/products/9888004965?vendorItemId=96527897952",
     "gaeop-repo/picks/img/ssmw-188.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862050"),
    ("ssmw-189", "TPE 센터라인 8mm 요가매트 필라테스 홈트 매트", "뷰티·건강", 32300,
     "https://www.coupang.com/vp/products/9888013767?vendorItemId=96527920133",
     "gaeop-repo/picks/img/ssmw-189.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862051"),
    ("ssmw-190", "TPE 6mm 미끄럼방지 스트랩 요가매트 미니 가방", "뷰티·건강", 25800,
     "https://www.coupang.com/vp/products/9888015132?vendorItemId=96527920119",
     "gaeop-repo/picks/img/ssmw-190.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862052"),
    ("ssmw-191", "TPE 10mm 휴대용 요가매트 가방 스트랩 홈트", "뷰티·건강", 33500,
     "https://www.coupang.com/vp/products/2087532391?vendorItemId=96527920106",
     "gaeop-repo/picks/img/ssmw-191.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862053"),
    ("ssmw-192", "TPE 6mm 스포츠매트 필라테스 운동 요가매트", "뷰티·건강", 25800,
     "https://www.coupang.com/vp/products/9779100169?vendorItemId=96527920064",
     "gaeop-repo/picks/img/ssmw-192.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862054"),
    ("ssmw-193", "TPE 센터라인 8mm 요가매트 가방 홈트 대형", "뷰티·건강", 31100,
     "https://www.coupang.com/vp/products/9888014466?vendorItemId=96527919985",
     "gaeop-repo/picks/img/ssmw-193.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862136"),
    ("ssmw-194", "대차 사각 운반카트 달리 접이식 엘카 밀차 수레", "정리·수납", 65200,
     "https://www.coupang.com/vp/products/9888004974?vendorItemId=96527897934",
     "gaeop-repo/picks/img/ssmw-194.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862137"),
    ("ssmw-195", "접이식카트 대차 운반핸드카 구르마 슬림대차", "정리·수납", 49600,
     "https://www.coupang.com/vp/products/9888004939?vendorItemId=96527897935",
     "gaeop-repo/picks/img/ssmw-195.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862138"),
    ("ssmw-196", "접이식카트 쇼핑손수레 핸드 장바구니캐리어", "정리·수납", 42000,
     "https://www.coupang.com/vp/products/9888004849?vendorItemId=96527897907",
     "gaeop-repo/picks/img/ssmw-196.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862139"),
    ("ssmw-197", "사각달리 미니 운반카트 이동대차 소형수레", "정리·수납", 39200,
     "https://www.coupang.com/vp/products/9349966274?vendorItemId=96527897897",
     "gaeop-repo/picks/img/ssmw-197.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862140"),
    ("ssmw-198", "슬림대차 중 접이식구르마 운반카트 끌차", "정리·수납", 98900,
     "https://www.coupang.com/vp/products/9877159588?vendorItemId=96527897857",
     "gaeop-repo/picks/img/ssmw-198.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862141"),
    ("ssmw-199", "캐리어카트 대형 쇼핑 짐수레 이동식대차", "정리·수납", 74500,
     "https://www.coupang.com/vp/products/9888004925?vendorItemId=96527897850",
     "gaeop-repo/picks/img/ssmw-199.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862142"),
    ("ssmw-200", "핸드카트 602호 대형 접이식 핸드카 마트 손수레", "정리·수납", 39500,
     "https://www.coupang.com/vp/products/9888004930?vendorItemId=96527897840",
     "gaeop-repo/picks/img/ssmw-200.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862143"),
    ("ssmw-201", "핸드카트 접이식 장바구니 캐리어 쇼핑 손수레", "정리·수납", 25900,
     "https://www.coupang.com/vp/products/9888005488?vendorItemId=96527897826",
     "gaeop-repo/picks/img/ssmw-201.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862144"),
    ("ssmw-202", "올스텐선반 900 5단 조립식 수납장 베란다 선반", "정리·수납", 154900,
     "https://www.coupang.com/vp/products/9773909995?vendorItemId=96527919601",
     "gaeop-repo/picks/img/ssmw-202.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862145"),
    ("ssmw-203", "올스텐선반 다용도실 수납선반장 스텐 팬트리 랙", "정리·수납", 91100,
     "https://www.coupang.com/vp/products/9888013662?vendorItemId=96527919596",
     "gaeop-repo/picks/img/ssmw-203.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862146"),
    ("ssmw-204", "올스텐선반 900 조립식 앵글 창고랙 베란다 정리", "정리·수납", 103400,
     "https://www.coupang.com/vp/products/9888014002?vendorItemId=96527919571",
     "gaeop-repo/picks/img/ssmw-204.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862147"),
    ("ssmw-205", "올스텐선반 900 4단 창고 수납장 베란다 진열대", "정리·수납", 130100,
     "https://www.coupang.com/vp/products/9853332475?vendorItemId=96527919533",
     "gaeop-repo/picks/img/ssmw-205.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862148"),
    ("ssmw-206", "올스텐선반 900 3단 스테인레스 조립 앵글 선반장", "정리·수납", 103400,
     "https://www.coupang.com/vp/products/9888013139?vendorItemId=96527919429",
     "gaeop-repo/picks/img/ssmw-206.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862149"),
    ("ssmw-207", "올스텐선반 750 거실 수납장 베란다 다용도 선반", "정리·수납", 91100,
     "https://www.coupang.com/vp/products/9888013527?vendorItemId=96527919366",
     "gaeop-repo/picks/img/ssmw-207.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862150"),
    ("ssmw-208", "올스텐선반 750 5단 스텐다이 다용도 수납선반장", "정리·수납", 138300,
     "https://www.coupang.com/vp/products/9773910203?vendorItemId=96527919337",
     "gaeop-repo/picks/img/ssmw-208.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862151"),
    ("ssmw-209", "올스텐선반 750 3단 조립식 앵글 베란다 선반장", "정리·수납", 91100,
     "https://www.coupang.com/vp/products/9888013267?vendorItemId=96527919279",
     "gaeop-repo/picks/img/ssmw-209.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862152"),
    ("ssmw-210", "올스텐선반 600 다용도실 수납선반장 팬트리 스텐", "정리·수납", 75700,
     "https://www.coupang.com/vp/products/9888013170?vendorItemId=96527919264",
     "gaeop-repo/picks/img/ssmw-210.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862153"),
    ("ssmw-211", "올스텐선반 600 5단 베란다 펜트리 창고 앵글 랙", "정리·수납", 112500,
     "https://www.coupang.com/vp/products/9773910286?vendorItemId=96527919248",
     "gaeop-repo/picks/img/ssmw-211.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862154"),
    ("ssmw-212", "올스텐선반 600 4단 팬트리 수납 다용도실 선반장", "정리·수납", 94000,
     "https://www.coupang.com/vp/products/9785449761?vendorItemId=96527919618",
     "gaeop-repo/picks/img/ssmw-212.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862155"),
    ("ssmw-213", "올스텐선반 600 3단 주방 수납 업소용 스텐 작업대", "정리·수납", 75700,
     "https://www.coupang.com/vp/products/9785449819?vendorItemId=96527919590",
     "gaeop-repo/picks/img/ssmw-213.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862300"),
    ("ssmw-214", "450x1200x1800 5단 산업용 메탈선반 고릴라랙 창고", "정리·수납", 176300,
     "https://www.coupang.com/vp/products/9888015182?vendorItemId=96527919577",
     "gaeop-repo/picks/img/ssmw-214.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862301"),
    ("ssmw-215", "고릴라랙 철제선반 조립식 앵글 베란다 진열장", "정리·수납", 67800,
     "https://www.coupang.com/vp/products/9888015782?vendorItemId=96527919434",
     "gaeop-repo/picks/img/ssmw-215.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862302"),
    ("ssmw-216", "산업용 메탈랙 1500 대형 철제선반 베란다 창고", "정리·수납", 276600,
     "https://www.coupang.com/vp/products/9888013260?vendorItemId=96527919401",
     "gaeop-repo/picks/img/ssmw-216.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862303"),
    ("ssmw-217", "메탈선반 750 3단 이동식 메탈랙 철제 수납", "정리·수납", 62200,
     "https://www.coupang.com/vp/products/9888013975?vendorItemId=96527919347",
     "gaeop-repo/picks/img/ssmw-217.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862304"),
    ("ssmw-218", "메탈선반 조립식 메탈랙 베란다 앵글 철제 창고", "정리·수납", 54700,
     "https://www.coupang.com/vp/products/9888013857?vendorItemId=96527919290",
     "gaeop-repo/picks/img/ssmw-218.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862305"),
    ("ssmw-219", "기둥식 식기건조대 800 1단 대형 컵건조대 벽 선반", "주방·욕실", 45800,
     "https://www.coupang.com/vp/products/9888013514?vendorItemId=96527919830",
     "gaeop-repo/picks/img/ssmw-219.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862306"),
    ("ssmw-220", "기둥식 식기건조대 600 1단 주방 싱크대 그릇 정리대", "주방·욕실", 39600,
     "https://www.coupang.com/vp/products/9879172903?vendorItemId=96527919822",
     "gaeop-repo/picks/img/ssmw-220.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862307"),
    ("ssmw-221", "기둥식 식기건조대 600 2단 설거지 선반 주방 그릇", "주방·욕실", 47700,
     "https://www.coupang.com/vp/products/9888014449?vendorItemId=96527919803",
     "gaeop-repo/picks/img/ssmw-221.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862308"),
    ("ssmw-222", "기둥식 식기건조대 600 2단 골드 그릇정리대 벽선반", "주방·욕실", 51700,
     "https://www.coupang.com/vp/products/9704333990?vendorItemId=96527919785",
     "gaeop-repo/picks/img/ssmw-222.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862309"),
    ("ssmw-223", "H-304 올스텐 식기건조대 설거지선반 그릇정리대", "주방·욕실", 62200,
     "https://www.coupang.com/vp/products/9888013499?vendorItemId=96527919723",
     "gaeop-repo/picks/img/ssmw-223.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862310"),
    ("ssmw-224", "H-304 다용도바구니 450 식기건조대 컵건조대", "주방·욕실", 24200,
     "https://www.coupang.com/vp/products/8545306497?vendorItemId=96527919709",
     "gaeop-repo/picks/img/ssmw-224.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862311"),
    ("ssmw-225", "식기건조대 접이식 1단 컵보관함 길이조절 슬림", "주방·욕실", 36900,
     "https://www.coupang.com/vp/products/9888014380?vendorItemId=96527919677",
     "gaeop-repo/picks/img/ssmw-225.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862312"),
    ("ssmw-226", "알파 식기건조대 주방선반 싱크대정리 그릇정리대", "주방·욕실", 64700,
     "https://www.coupang.com/vp/products/9888015060?vendorItemId=96527919670",
     "gaeop-repo/picks/img/ssmw-226.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862313"),
    ("ssmw-227", "H-주방 스텐 식기건조대 설거지 컵 그릇 싱크대", "주방·욕실", 29200,
     "https://www.coupang.com/vp/products/9888014328?vendorItemId=96527919639",
     "gaeop-repo/picks/img/ssmw-227.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862314"),
    ("ssmw-228", "강력압축봉 옷걸이봉 스텐 미니 옷봉 다용도", "정리·수납", 10100,
     "https://www.coupang.com/vp/products/9888005165?vendorItemId=96527897789",
     "gaeop-repo/picks/img/ssmw-228.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862315"),
    ("ssmw-229", "원형압축봉 200 암막커튼 커텐봉 무타공 고정", "정리·수납", 14900,
     "https://www.coupang.com/vp/products/9888014612?vendorItemId=96527919627",
     "gaeop-repo/picks/img/ssmw-229.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862316"),
    ("ssmw-230", "샤워커튼봉 스텐압축봉 180 욕실 커튼 칸막이", "정리·수납", 18000,
     "https://www.coupang.com/vp/products/9693867309?vendorItemId=96527919622",
     "gaeop-repo/picks/img/ssmw-230.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862317"),
    ("ssmw-231", "해바라기샤워기 샤워헤드 수전교체 욕실 선반 일체형", "주방·욕실", 178000,
     "https://www.coupang.com/vp/products/9888013064?vendorItemId=96527919243",
     "gaeop-repo/picks/img/ssmw-231.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862318"),
    ("ssmw-232", "해바라기 2000 3WAY 샤워기세트 수전교체 욕실", "주방·욕실", 178000,
     "https://www.coupang.com/vp/products/9433086375?vendorItemId=96527919239",
     "gaeop-repo/picks/img/ssmw-232.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862319"),
    ("ssmw-233", "L4 샤워기 욕실 수도꼭지 교체 샤워겸용 벽수전", "주방·욕실", 79300,
     "https://www.coupang.com/vp/products/6504390942?vendorItemId=96527919201",
     "gaeop-repo/picks/img/ssmw-233.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862382"),
    ("ssmw-234", "L2 샤워기 욕실수전 화장실 수도꼭지 교체", "주방·욕실", 55000,
     "https://www.coupang.com/vp/products/9520813110?vendorItemId=96527919198",
     "gaeop-repo/picks/img/ssmw-234.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862383"),
    ("ssmw-235", "국산 메탈호스 5.0M 스텐 샤워기호스 샤워줄", "주방·욕실", 24300,
     "https://www.coupang.com/vp/products/9616007946?vendorItemId=96527919179",
     "gaeop-repo/picks/img/ssmw-235.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862384"),
    ("ssmw-236", "메탈호스 3M 샤워기호스 욕실 스텐 줄", "주방·욕실", 13000,
     "https://www.coupang.com/vp/products/9221387159?vendorItemId=96527919177",
     "gaeop-repo/picks/img/ssmw-236.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862385"),
    ("ssmw-237", "아모르 세면대 필터헤드 수도 녹물제거 염소제거", "주방·욕실", 16300,
     "https://www.coupang.com/vp/products/7556011918?vendorItemId=96527919139",
     "gaeop-repo/picks/img/ssmw-237.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862386"),
    ("ssmw-238", "자화수 정수헤드 고압 수압상승 샤워기 교체", "주방·욕실", 20600,
     "https://www.coupang.com/vp/products/9888013134?vendorItemId=96527919126",
     "gaeop-repo/picks/img/ssmw-238.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862387"),
    ("ssmw-239", "S2 세면기(U) 거위목수전 욕실 수도꼭지 교체", "주방·욕실", 62100,
     "https://www.coupang.com/vp/products/9888013952?vendorItemId=96527919071",
     "gaeop-repo/picks/img/ssmw-239.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862388"),
    ("ssmw-240", "원홀주방헤드 싱크대샤워기 수도꼭지수전 코브라", "주방·욕실", 14200,
     "https://www.coupang.com/vp/products/9888013870?vendorItemId=96527919048",
     "gaeop-repo/picks/img/ssmw-240.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862389"),
    ("ssmw-241", "KA 코너선반 화장실정리 욕실 코너 벽선반", "주방·욕실", 21600,
     "https://www.coupang.com/vp/products/9888014431?vendorItemId=96527919952",
     "gaeop-repo/picks/img/ssmw-241.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862390"),
    ("ssmw-242", "욕실 소품세트 5종 인테리어 욕실 악세사리", "주방·욕실", 58700,
     "https://www.coupang.com/vp/products/6965250010?vendorItemId=96527919899",
     "gaeop-repo/picks/img/ssmw-242.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862391"),
    ("ssmw-243", "변기커버 시트 뚜껑 화장실 욕실 덮개", "주방·욕실", 16200,
     "https://www.coupang.com/vp/products/9888013633?vendorItemId=96527919885",
     "gaeop-repo/picks/img/ssmw-243.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862392"),
    ("ssmw-244", "투명슬림트롤리 3단 주방 미니 틈새 수납", "주방·욕실", 31400,
     "https://www.coupang.com/vp/products/9888014444?vendorItemId=96527919842",
     "gaeop-repo/picks/img/ssmw-244.jpg",
     "https://smartstore.naver.com/sesangmanmulshop/products/13980862393"),
    # ---- 기존 40종 ----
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
    ("ssmw-031", "비누 그라인더 원터치 가루 비누 디스펜서 고체 비누 갈이 무타공 벽걸이 받침대 (화이트)", "주방·욕실", 19100,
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
    ("ali-stainless-chopstick-holder", "스테인리스 젓가락 수저통 벽걸이 (무타공 · 물빠짐 바구니 · 주방 수납 · 1개)", "주방·욕실", None, 4040, 8596, "알리", "무료배송",
     "https://s.click.aliexpress.com/e/_c3ti0qN6", "work/shorts-20261229-evening/ali/ali-chopstick-holder.png"),
    ("ali-wheeled-laundry-storage-cart", "바퀴 달린 이동식 세탁물 수거 카트 (다용도 수납 바구니 · 요가매트·장난감 정리 · 화이트·블랙)", "정리·수납", None, 7720, 16083, "알리", "무료배송",
     "https://s.click.aliexpress.com/e/_c4FumRba", "work/shorts-20261229-evening/ali/ali-laundry-cart.png"),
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

# 카테고리 필터 칩 순서 (기존 데이터 기준 — 데이터에만 있는 카테고리는 뒤에 자동으로 붙는다)
PREF_CATS = ["주방·욕실", "정리·수납", "겨울·방한", "차량·생활", "뷰티·건강", "인테리어", "디지털·가전", "먹거리", "생활"]
KIND_RANK = {"cu": 0, "ali": 1, "ssmw": 2}   # 같은 날짜 안에서는 쿠팡 → 알리 → 세상만물 순
KIND_LABEL = {"cu": "쿠팡", "ali": "알리", "ssmw": "세상만물"}

# 🧽 전용 모음 탭(태그) — 카테고리와 별개로 한 번에 모아 보는 묶음.
# 새 상품을 여기에 넣는 법: ① 슬러그를 slugs 에 한 줄 추가  또는  ② 상품명에 match 낱말(행주·수세미·키친타월…)이 들어가면 자동으로 붙는다.
TAGS = {
    "hangju": {
        "label": "🧽 행주 모음",
        "text": "행주 모음",
        "slugs": [
            "scourer",                        # 스카치브라이트 제로 스크래치 스펀지 수세미 8개입
            "spongedry",                     # 헤인느 올스텐 자동 물빠짐 수세미 거치대
            "ali-microfiber-cleaning-cloths", # 극세사 청소 타월 25x25cm
            "ali-stainless-washbasin-hook",   # 스테인리스 세면대 대야·행주 걸이
            "ali-kitchen-glove-holder",       # 주방 고무장갑·행주 걸이 홀더
            "ssmw-021",                       # 극세사 안경닦이 클리너 200매
        ],
        "match": ["행주", "수세미", "키친타월", "키친 타월", "청소포", "극세사 타월", "극세사타월", "극세사 청소", "극세사청소", "극세사 행주", "극세사행주"],
    },
}


def tags_of(p):
    """상품 하나에 붙는 태그 목록 (슬러그 지정 또는 상품명 낱말 매칭)."""
    name = p[1]
    return [k for k, t in TAGS.items() if (p[0] in t["slugs"]) or any(w in name for w in t["match"])]
NUM_PATH = os.path.join(ROOT, "work/eomeona-picks/picks_numbers.json")
TODAY = datetime.now(timezone(timedelta(hours=9))).strftime("%Y-%m-%d")


def won(n):
    return f"{n:,}"


def save_jpg(src, slug, size=500):
    im = Image.open(os.path.join(ROOT, src)).convert("RGB")
    if im.width != im.height:   # 9:16 세로컷 등은 늘이지 않고 가운데 정사각 크롭
        side = min(im.width, im.height)
        left = (im.width - side) // 2
        top = (im.height - side) // 2
        im = im.crop((left, top, left + side, top + side))
    im = im.resize((size, size), Image.LANCZOS) if im.size != (size, size) else im
    dest = os.path.join(IMG, slug + ".jpg")
    im.save(dest, "JPEG", quality=84, optimize=True, progressive=True)
    return os.path.getsize(dest)


def all_items():
    items = []
    for kind, arr in (("cu", CU), ("ali", ALI), ("ssmw", SSMW)):
        for i, p in enumerate(arr):
            items.append({"kind": kind, "p": p, "slug": p[0], "i": i})
    return items


def number_items(seed_dates=None):
    """상품 번호는 한 번 붙으면 바뀌지 않는다(picks_numbers.json).
    처음 만드는 상품은 날짜순(오래된 것 → 최신)으로 다음 번호를 받으므로, 최신 상품이 가장 큰 번호 = 맨 위."""
    items = all_items()
    db = None
    for path in (NUM_PATH, os.path.join(OUT, "_numbers.json")):
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                db = json.load(f)
            break
    db = db or {"next": 1, "items": {}}
    known = db.get("items") or {}
    seed_dates = seed_dates or {}
    for it in items:
        info = known.get(it["slug"]) or {}
        it["date"] = info.get("date") or seed_dates.get(it["slug"]) or TODAY
        it["no"] = info.get("no")
    new = [it for it in items if not it.get("no")]
    new.sort(key=lambda it: (it["date"], KIND_RANK[it["kind"]], -it["i"]))
    nxt = db.get("next") or (max([it["no"] for it in items if it.get("no")] or [0]) + 1)
    for it in new:
        it["no"] = nxt
        nxt += 1
    db["next"] = nxt
    merged = dict(known)
    for it in items:
        merged[it["slug"]] = {"no": it["no"], "date": it["date"]}
    db["items"] = merged
    with open(NUM_PATH, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, indent=0, sort_keys=True)
    return items


def card(p, kind, no, tags=None):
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
    store = KIND_LABEL.get(kind, "쿠팡")
    # 세상만물(SSMW) 중 네이버 스마트스토어 URL이 있는 상품은 썸네일도 네이버로 연결 (기존 동작 그대로)
    thumb_link = naver if (kind == "ssmw" and naver) else link
    parts = []
    tags = tags or []
    tag_text = " ".join(TAGS[t]["text"] for t in tags)   # 예: "행주 모음"
    e_search = html.escape((name + " " + cat + (" " + tag_text if tag_text else "")).lower())
    parts.append(f'  <article class="card" id="{slug}" data-no="{no}" data-cat="{e_cat}" data-kind="{kind}" data-tags="{" ".join(tags)}" data-search="{e_search}">')
    parts.append(f'    <a class="thumb" href="{html.escape(thumb_link)}" rel="sponsored" aria-label="{e_name} {store}에서 보기">')
    parts.append(f'      <img src="img/{slug}.jpg" alt="{e_name}" width="168" height="168" loading="lazy" decoding="async">')
    parts.append('    </a>')
    parts.append('    <div class="body">')
    meta = [f'<span class="no">#{no}</span>', f'<span class="cat">{e_cat}</span>', f'<span class="kind {kind}">{store}</span>']
    if ship == "로켓배송":
        meta.append('<span class="kind rocket">🚀로켓</span>')
    parts.append('      <div class="meta">' + "".join(meta) + '</div>')
    parts.append(f'      <h3 class="name" title="{e_name}">{e_name}</h3>')
    if kind in ("cu", "ali"):
        ph = ""
        if disc:
            ph += f'<span class="pct">{disc}%</span>'
        if price:
            ph += f'<strong>{won(price)}</strong><span class="won">원</span>'
        else:   # 가격을 확인하지 못한 상품(쿠팡 접속 차단 시)은 0원 대신 안내
            ph += '<span class="tbd">가격 확인 →</span>'
        if price and orig and len(won(price)) <= 6 and len(won(orig)) <= 6:
            ph += f'<s class="orig">{won(orig)}원</s>'
    else:
        ph = f'<strong>{won(price)}</strong><span class="won">원</span>'
    foot = [f'<p class="price">{ph}</p>']
    if kind == "ssmw" and naver and link:
        foot.append(f'<a class="nbtn" href="{html.escape(naver)}" rel="sponsored" aria-label="{e_name} 네이버에서 보기">N</a>')
    btn_href = link if link else naver
    foot.append(f'<a class="btn" href="{html.escape(btn_href)}" rel="sponsored">상품 보러가기 <span class="ar" aria-hidden="true">→</span></a>')
    parts.append('      <div class="foot">' + "".join(foot) + '</div>')
    parts.append('    </div>')
    parts.append('  </article>')
    return "\n".join(parts)


def main():
    items = number_items(seed_dates=SEED_DATES)
    # 이미지: 없는 것만 새로 만든다(이미 있는 대표이미지는 그대로 보존)
    made = 0
    for kind, arr, size in (("cu", CU, 500), ("ali", ALI, 500), ("ssmw", SSMW, 600)):
        for p in arr:
            if os.path.exists(os.path.join(IMG, p[0] + ".jpg")):
                continue
            save_jpg(p[5] if kind == "ssmw" else p[9], p[0], size)
            made += 1
    print("images new:", made, "count", len(os.listdir(IMG)))

    items.sort(key=lambda it: -it["no"])   # 최신 번호가 맨 위 (내림차순)
    cards_html = "\n".join(card(it["p"], it["kind"], it["no"], tags_of(it["p"])) for it in items)
    total = len(items)

    cat_count = {}
    tag_count = {k: 0 for k in TAGS}
    for it in items:
        c = it["p"][2]
        cat_count[c] = cat_count.get(c, 0) + 1
        for k in tags_of(it["p"]):
            tag_count[k] += 1
    cats = [c for c in PREF_CATS if c in cat_count] + [c for c in cat_count if c not in PREF_CATS]
    tag_chips = "".join(
        f'<button type="button" class="chip chip-tag" data-tag="{k}">{html.escape(t["label"])} <span class="cc">{tag_count[k]}</span></button>'
        for k, t in TAGS.items() if tag_count[k]
    )
    chips = (
        f'<button type="button" class="chip on" data-cat="전체">전체 <span class="cc">{total}</span></button>'
        + tag_chips
        + f'<button type="button" class="chip chip-own" data-kind="ssmw">🛒 세상만물 <span class="cc">{len(SSMW)}</span></button>'
        + "".join(
            f'<button type="button" class="chip" data-cat="{html.escape(c)}">{html.escape(c)} <span class="cc">{cat_count[c]}</span></button>'
            for c in cats
        )
    )

    page = TEMPLATE.replace("{{CHIPS}}", chips).replace("{{CARDS}}", cards_html).replace("{{TOTAL}}", str(total))
    with open(os.path.join(OUT, "index.html"), "w", encoding="utf-8") as f:
        f.write(page)
    # 📥 세상만물 소싱 후보 올리기 페이지 (관리부 8019 잠금 → 드라이브 소싱후보 폴더로 전송)
    with open(os.path.join(OUT, "sourcing.html"), "w", encoding="utf-8") as f:
        f.write(SOURCING_TEMPLATE)
    # copy builder + 번호표 for the record
    src_build = os.path.abspath(__file__)
    dst_build = os.path.join(OUT, "_build.py")
    if not (os.path.exists(dst_build) and os.path.samefile(src_build, dst_build)):
        shutil.copy(src_build, dst_build)
    if os.path.exists(NUM_PATH):
        shutil.copy(NUM_PATH, os.path.join(OUT, "_numbers.json"))
    # OG 미리보기 이미지(노란 별 가방 아이콘) 복사
    og_src = os.path.join(ROOT, "work/eomeona-picks/og-starbag.jpg")
    if os.path.exists(og_src):
        shutil.copy(og_src, os.path.join(IMG, "og-starbag.jpg"))
    print("wrote", os.path.join(OUT, "index.html"), len(page), "chars", total, "items")


SEED_DATES = {"acvsoda": "2026-12-21", "ahc": "2026-12-19", "aimiri-dress": "2026-12-20", "ali-baseus": "2026-12-19", "ali-baseus-mc2": "2026-12-20", "ali-doco-dryer": "2026-12-21", "ali-easylife-shelf": "2026-12-22", "ali-fan-dust-brush": "2026-12-26", "ali-hagibis-cable": "2026-12-21", "ali-hagibis-magcable": "2026-12-23", "ali-handmassager": "2026-12-20", "ali-hanging-cup-drying-rack": "2026-12-29", "ali-heatforce-hotpack": "2026-12-22", "ali-ilmh-harness-cloth-tape": "2026-12-26", "ali-ilmh-leg-shortening-clip": "2026-12-25", "ali-kitchen-glove-holder": "2026-12-27", "ali-lmetjma-grater": "2026-12-22", "ali-magnetic-curtain-clips": "2026-12-28", "ali-microfiber-cleaning-cloths": "2026-12-27", "ali-miniheater": "2026-12-20", "ali-monster-double-sided-tape": "2026-12-25", "ali-mornwell-water-flosser-d52": "2026-12-25", "ali-motion-sensor-led-light": "2026-12-27", "ali-relaxerly-eyemask": "2026-12-21", "ali-reusable-carpet-antislip-pads": "2026-12-28", "ali-scale-storage-rack": "2026-12-26", "ali-self-squeeze-desktop-mop": "2026-12-24", "ali-silicone-shampoo-brush": "2026-12-24", "ali-stainless-chopstick-holder": "2026-12-29", "ali-stainless-drain-basket-hanging": "2026-12-28", "ali-stainless-washbasin-hook": "2026-12-29", "ali-tetricar-wiper": "2026-12-21", "ali-toilet-tablet": "2026-12-23", "ali-toocki-cable": "2026-12-22", "ali-traceless-elastic-belt": "2026-12-26", "ali-u-shaped-slipper-rack": "2026-12-28", "ali-ugreen": "2026-12-20", "ali-ugreen-dual-hdmi-hub": "2026-12-25", "ali-ugreen-wireless-mouse-bt5": "2026-12-27", "ali-vention-10000-powerbank": "2026-12-24", "ali-wanmei-comb": "2026-12-23", "ali-wheeled-laundry-storage-cart": "2026-12-29", "ali-wrist-guard": "2026-12-23", "ali-x8": "2026-12-19", "ali-y03-gps-hud": "2026-12-24", "aroundview-360-4pcs": "2026-12-24", "artilume-u1": "2026-12-23", "atojet": "2026-12-22", "aurzen-zip-tri-fold-projector": "2026-12-30", "backbrace": "2026-12-19", "band": "2026-12-19", "barleytea": "2026-12-23", "benetton-kids-gloves": "2026-12-23", "blackyak-p-cg-long-padding": "2026-12-26", "brown-premium-yellow-wipes-72-10": "2026-12-27", "camera-detector-door-alarm": "2026-12-30", "cartrash": "2026-12-21", "cetaphil": "2026-12-21", "changan-combi-blind": "2026-12-25", "christmasballoon": "2026-12-19", "chungseong-hotpack-160-30": "2026-12-26", "closetbox": "2026-12-21", "coke": "2026-12-19", "commet-titanium-frying-pan-28": "2026-12-28", "cornerrack": "2026-12-21", "cosmeticturn": "2026-12-21", "crinstick": "2026-12-20", "cushion": "2026-12-19", "debobbler": "2026-12-22", "deexis-length-finisher-squeegee": "2026-12-27", "dentibon-giorno-toothbrush-16": "2026-12-28", "doble-antibacterial-cutting-board-salmon": "2026-12-29", "dodain-soundbooth-60": "2026-12-25", "draftfilm": "2026-12-21", "drainkit": "2026-12-21", "duet-karaoke-mic": "2026-12-24", "duracell-aaa-20": "2026-12-26", "earmuff": "2026-12-21", "electricblanket": "2026-12-19", "enegon-aaa-usbc": "2026-12-24", "febreze": "2026-12-19", "fineart-padding": "2026-12-20", "footfile": "2026-12-21", "footwarmer": "2026-12-19", "freelabel-cordless-vacuum-airgun-ls3000": "2026-12-29", "fridgebox": "2026-12-21", "frostcover": "2026-12-21", "gatkimchi": "2026-12-19", "georgia-latte-coffee-470-24": "2026-12-28", "ginger": "2026-12-19", "gloves": "2026-12-19", "gmktec-nucbox-k12-r7h255-16-512gb": "2026-12-30", "gobo-logo-light-waterproof": "2026-12-24", "gomtang": "2026-12-19", "grayhair": "2026-12-19", "haenuihome-ricebox-320-5": "2026-12-26", "hairsentic-seamless-hair-ties-500": "2026-12-29", "handcream": "2026-12-19", "hanpyeong-nonslip-hanger-30": "2026-12-27", "haraz-argan-oil-hair-serum-100": "2026-12-27", "heatunderwear": "2026-12-21", "hera-homme-blue-essence-2set": "2026-12-29", "highmoon": "2026-12-22", "homeplanet-ptc-tower-heater": "2026-12-25", "homluxbox": "2026-12-20", "hotinsole": "2026-12-21", "hotpack": "2026-12-21", "humidifier": "2026-12-20", "idiyeo-coffee-mix-goldblend-100": "2026-12-29", "illiyoon": "2026-12-21", "innovalance-insole": "2026-12-23", "jecker-oil-pump": "2026-12-25", "kimyoungjoo-winter-golf-pants-mp31": "2026-12-29", "kirue-folding-box-4t": "2026-12-25", "kitchenmat": "2026-12-21", "kkotnara-sunsu-signature-3ply-27m-30": "2026-12-28", "kneebrace": "2026-12-21", "knifesharpener": "2026-12-19", "knit": "2026-12-19", "laifen-t1-pro-shaver": "2026-12-25", "laserergloves": "2026-12-23", "laserre-winter-fleece-balaclava": "2026-12-28", "laundry": "2026-12-19", "lifecombine-mens-belt-1plus1": "2026-12-28", "lintroller": "2026-12-21", "locknlock": "2026-12-21", "lunchbox": "2026-12-19", "lunchgim": "2026-12-22", "magsafe": "2026-12-21", "marienmay-eye-cream-set": "2026-12-26", "mask": "2026-12-22", "maskra": "2026-12-19", "merge-first-pen-eyeliner-coffee-bean-2": "2026-12-29", "mindknit": "2026-12-19", "minisforum-g1-pro-minipc": "2026-12-25", "minix-dishwasher-pro": "2026-12-24", "moadun-sleep-mask": "2026-12-26", "mobidian-drive7-carpaly": "2026-12-25", "moodtech-heater": "2026-12-23", "mothershome-memoryfoam-bathmat": "2026-12-28", "multtabbox": "2026-12-21", "neckwarmer": "2026-12-19", "newcare": "2026-12-19", "nitrilegloves": "2026-12-19", "normalife-dryingrack": "2026-12-24", "onmade-socks": "2026-12-23", "paran-cansimmer": "2026-12-24", "persil-discs": "2026-12-23", "petbath": "2026-12-20", "peunklin-drain-cleaner-1-5l": "2026-12-28", "pgytech-createmate": "2026-12-24", "pigeon-dryer-sheet-yellow-mimosa-120": "2026-12-28", "piji-moraxella-laundry-detergent": "2026-12-26", "pillow": "2026-12-19", "pinkfact": "2026-12-22", "potclip": "2026-12-21", "privacyfilm": "2026-12-19", "quiltpad": "2026-12-22", "razor": "2026-12-19", "remong-allergy-care-blanket-set": "2026-12-29", "rookiegloves": "2026-12-20", "rorobel-spray": "2026-12-23", "sanitizer": "2026-12-19", "scourer": "2026-12-23", "senka": "2026-12-23", "sesameoil": "2026-12-20", "shinil-quartz-heater-seh-sy800cp": "2026-12-26", "shopcart": "2026-12-21", "showerfilter": "2026-12-21", "siliconetape": "2026-12-22", "siluna-x8": "2026-12-23", "sinkshelf": "2026-12-19", "slidebox": "2026-12-22", "slimdrawer": "2026-12-21", "slippers": "2026-12-21", "so-spray-gun": "2026-12-24", "softener": "2026-12-19", "soymilk": "2026-12-19", "spongedry": "2026-12-21", "spoon": "2026-12-19", "ssmw-01": "2026-12-19", "ssmw-014": "2026-12-20", "ssmw-015": "2026-12-20", "ssmw-016": "2026-12-20", "ssmw-017": "2026-12-21", "ssmw-018": "2026-12-22", "ssmw-019": "2026-12-22", "ssmw-02": "2026-12-19", "ssmw-020": "2026-12-22", "ssmw-021": "2026-12-22", "ssmw-022": "2026-12-23", "ssmw-024": "2026-12-23", "ssmw-025": "2026-12-23", "ssmw-026": "2026-12-23", "ssmw-027": "2026-12-23", "ssmw-028": "2026-12-23", "ssmw-029": "2026-12-23", "ssmw-03": "2026-12-19", "ssmw-030": "2026-12-23", "ssmw-031": "2026-12-23", "ssmw-032": "2026-12-24", "ssmw-033": "2026-12-24", "ssmw-034": "2026-12-24", "ssmw-035": "2026-12-25", "ssmw-036": "2026-12-25", "ssmw-037": "2026-12-25", "ssmw-038": "2026-12-26", "ssmw-039": "2026-12-26", "ssmw-04": "2026-12-19", "ssmw-040": "2026-12-26", "ssmw-041": "2026-12-27", "ssmw-042": "2026-12-27", "ssmw-043": "2026-12-27", "ssmw-044": "2026-12-28", "ssmw-045": "2026-12-28", "ssmw-046": "2026-12-28", "ssmw-047": "2026-12-28", "ssmw-048": "2026-12-28", "ssmw-049": "2026-12-28", "ssmw-05": "2026-12-19", "ssmw-050": "2026-12-28", "ssmw-051": "2026-12-28", "ssmw-052": "2026-12-28", "ssmw-053": "2026-12-28", "ssmw-054": "2026-12-28", "ssmw-055": "2026-12-28", "ssmw-056": "2026-12-28", "ssmw-057": "2026-12-28", "ssmw-058": "2026-12-28", "ssmw-059": "2026-12-28", "ssmw-06": "2026-12-19", "ssmw-060": "2026-12-28", "ssmw-061": "2026-12-28", "ssmw-062": "2026-12-28", "ssmw-063": "2026-12-28", "ssmw-064": "2026-12-28", "ssmw-065": "2026-12-28", "ssmw-066": "2026-12-28", "ssmw-067": "2026-12-28", "ssmw-068": "2026-12-28", "ssmw-069": "2026-12-28", "ssmw-07": "2026-12-19", "ssmw-070": "2026-12-28", "ssmw-071": "2026-12-28", "ssmw-072": "2026-12-28", "ssmw-073": "2026-12-28", "ssmw-074": "2026-12-28", "ssmw-075": "2026-12-28", "ssmw-076": "2026-12-28", "ssmw-077": "2026-12-28", "ssmw-078": "2026-12-28", "ssmw-079": "2026-12-28", "ssmw-08": "2026-12-19", "ssmw-080": "2026-12-28", "ssmw-081": "2026-12-28", "ssmw-082": "2026-12-28", "ssmw-083": "2026-12-28", "ssmw-084": "2026-12-28", "ssmw-085": "2026-12-28", "ssmw-086": "2026-12-28", "ssmw-087": "2026-12-28", "ssmw-088": "2026-12-28", "ssmw-089": "2026-12-28", "ssmw-09": "2026-12-19", "ssmw-090": "2026-12-28", "ssmw-091": "2026-12-28", "ssmw-092": "2026-12-28", "ssmw-093": "2026-12-28", "ssmw-094": "2026-12-28", "ssmw-095": "2026-12-28", "ssmw-096": "2026-12-28", "ssmw-097": "2026-12-28", "ssmw-098": "2026-12-28", "ssmw-099": "2026-12-28", "ssmw-10": "2026-12-19", "ssmw-100": "2026-12-28", "ssmw-101": "2026-12-28", "ssmw-102": "2026-12-28", "ssmw-103": "2026-12-28", "ssmw-104": "2026-12-28", "ssmw-105": "2026-12-28", "ssmw-106": "2026-12-28", "ssmw-107": "2026-12-28", "ssmw-108": "2026-12-28", "ssmw-109": "2026-12-28", "ssmw-11": "2026-12-19", "ssmw-110": "2026-12-28", "ssmw-111": "2026-12-28", "ssmw-112": "2026-12-28", "ssmw-113": "2026-12-28", "ssmw-114": "2026-12-28", "ssmw-115": "2026-12-28", "ssmw-116": "2026-12-28", "ssmw-117": "2026-12-28", "ssmw-118": "2026-12-28", "ssmw-119": "2026-12-28", "ssmw-120": "2026-12-28", "ssmw-121": "2026-12-28", "ssmw-122": "2026-12-28", "ssmw-123": "2026-12-28", "ssmw-124": "2026-12-28", "ssmw-125": "2026-12-28", "ssmw-126": "2026-12-28", "ssmw-127": "2026-12-28", "ssmw-128": "2026-12-28", "ssmw-129": "2026-12-28", "ssmw-130": "2026-12-28", "ssmw-131": "2026-12-28", "ssmw-132": "2026-12-28", "ssmw-133": "2026-12-28", "ssmw-134": "2026-12-28", "ssmw-135": "2026-12-28", "ssmw-136": "2026-12-28", "ssmw-137": "2026-12-28", "ssmw-138": "2026-12-28", "ssmw-139": "2026-12-28", "ssmw-140": "2026-12-28", "ssmw-141": "2026-12-28", "ssmw-142": "2026-12-28", "ssmw-143": "2026-12-28", "ssmw-144": "2026-12-28", "ssmw-145": "2026-12-28", "ssmw-146": "2026-12-28", "ssmw-147": "2026-12-28", "ssmw-148": "2026-12-28", "ssmw-149": "2026-12-28", "ssmw-150": "2026-12-28", "ssmw-151": "2026-12-28", "ssmw-152": "2026-12-28", "ssmw-153": "2026-12-28", "ssmw-154": "2026-12-28", "ssmw-155": "2026-12-28", "ssmw-156": "2026-12-28", "ssmw-157": "2026-12-28", "ssmw-158": "2026-12-28", "ssmw-159": "2026-12-28", "ssmw-160": "2026-12-28", "ssmw-161": "2026-12-28", "ssmw-162": "2026-12-28", "ssmw-163": "2026-12-28", "ssmw-164": "2026-12-28", "ssmw-165": "2026-12-28", "ssmw-166": "2026-12-28", "ssmw-167": "2026-12-28", "ssmw-168": "2026-12-28", "ssmw-169": "2026-12-28", "ssmw-170": "2026-12-28", "ssmw-171": "2026-12-28", "ssmw-172": "2026-12-28", "ssmw-173": "2026-12-28", "ssmw-174": "2026-12-28", "ssmw-175": "2026-12-28", "ssmw-176": "2026-12-28", "ssmw-177": "2026-12-28", "ssmw-178": "2026-12-28", "ssmw-179": "2026-12-28", "ssmw-180": "2026-12-28", "ssmw-181": "2026-12-28", "ssmw-182": "2026-12-28", "ssmw-183": "2026-12-28", "ssmw-184": "2026-12-28", "ssmw-185": "2026-12-28", "ssmw-186": "2026-12-28", "ssmw-187": "2026-12-28", "ssmw-188": "2026-12-28", "ssmw-189": "2026-12-28", "ssmw-190": "2026-12-28", "ssmw-191": "2026-12-28", "ssmw-192": "2026-12-28", "ssmw-193": "2026-12-28", "ssmw-194": "2026-12-28", "ssmw-195": "2026-12-28", "ssmw-196": "2026-12-28", "ssmw-197": "2026-12-28", "ssmw-198": "2026-12-28", "ssmw-199": "2026-12-28", "ssmw-200": "2026-12-28", "ssmw-201": "2026-12-28", "ssmw-202": "2026-12-28", "ssmw-203": "2026-12-28", "ssmw-204": "2026-12-28", "ssmw-205": "2026-12-28", "ssmw-206": "2026-12-28", "ssmw-207": "2026-12-28", "ssmw-208": "2026-12-28", "ssmw-209": "2026-12-28", "ssmw-210": "2026-12-28", "ssmw-211": "2026-12-28", "ssmw-212": "2026-12-28", "ssmw-213": "2026-12-28", "ssmw-214": "2026-12-28", "ssmw-215": "2026-12-28", "ssmw-216": "2026-12-28", "ssmw-217": "2026-12-28", "ssmw-218": "2026-12-28", "ssmw-219": "2026-12-28", "ssmw-220": "2026-12-28", "ssmw-221": "2026-12-28", "ssmw-222": "2026-12-28", "ssmw-223": "2026-12-28", "ssmw-224": "2026-12-28", "ssmw-225": "2026-12-28", "ssmw-226": "2026-12-28", "ssmw-227": "2026-12-28", "ssmw-228": "2026-12-28", "ssmw-229": "2026-12-28", "ssmw-230": "2026-12-28", "ssmw-231": "2026-12-28", "ssmw-232": "2026-12-28", "ssmw-233": "2026-12-28", "ssmw-234": "2026-12-28", "ssmw-235": "2026-12-28", "ssmw-236": "2026-12-28", "ssmw-237": "2026-12-28", "ssmw-238": "2026-12-28", "ssmw-239": "2026-12-28", "ssmw-240": "2026-12-28", "ssmw-241": "2026-12-28", "ssmw-242": "2026-12-28", "ssmw-243": "2026-12-28", "ssmw-244": "2026-12-28", "sujebi": "2026-12-21", "sway-dishwasher-capsule-lemon-55": "2026-12-26", "tamsa-star-paper-cup-185-1000": "2026-12-29", "tangerine": "2026-12-19", "thousta-leg-massager": "2026-12-24", "titanwork-winter-mask": "2026-12-25", "toesliving-steel-storage-rack-black-a": "2026-12-29", "toreta-ion-drink-500-24": "2026-12-28", "travelbag": "2026-12-22", "trunkbox": "2026-12-21", "tsubaki": "2026-12-20", "unicore-cream": "2026-12-20", "vacupack": "2026-12-21", "vacuum": "2026-12-19", "velvetblanket": "2026-12-21", "vinylbag": "2026-12-23", "washtub": "2026-12-21", "waterprooftape": "2026-12-19", "wilco-stand": "2026-12-21", "windvinyl": "2026-12-19", "wintercap": "2026-12-21", "wireless-electric-knife-sharpener": "2026-12-26", "workpants": "2026-12-19", "xiaomi-redmi-watch6": "2026-12-25", "xmasball": "2026-12-21", "zitis-double-travel-neck-pillow": "2026-12-27"}


TEMPLATE = r'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>차현픽 · 매일 생활꿀템 모음 | 쿠팡 꿀템·세상만물</title>
<meta name="description" content="차현픽이 매일 골라 소개하는 가성비 생활꿀템 모음. 번호(1~{{TOTAL}})나 상품명으로 바로 찾아보고 쿠팡 파트너스 추천 상품·세상만물 직접 판매 상품을 한눈에 보세요.">
<meta name="theme-color" content="#faf3e6">
<meta property="og:type" content="website">
<meta property="og:site_name" content="차현픽 · 매일 생활꿀템 모음">
<meta property="og:title" content="차현픽 · 매일 생활꿀템 모음 | 쿠팡 꿀템·세상만물">
<meta property="og:description" content="매일 아침·저녁, 직접 써 보거나 입소문 난 가성비 생활 꿀템만 번호순으로 골라 담았어요. 번호나 상품명으로 바로 찾아보세요.">
<meta property="og:url" content="https://kch56330-art.github.io/gaeop/picks/">
<meta property="og:image" content="https://kch56330-art.github.io/gaeop/picks/img/og-starbag.jpg">
<meta property="og:image:width" content="900">
<meta property="og:image:height" content="900">
<meta property="og:image:alt" content="차현픽 - 노란 별 가방 아이콘">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="차현픽 · 매일 생활꿀템 모음 | 쿠팡 꿀템·세상만물">
<meta name="twitter:description" content="매일 아침·저녁, 가성비 생활 꿀템만 골라 담았어요. 번호·상품명으로 바로 검색!">
<meta name="twitter:image" content="https://kch56330-art.github.io/gaeop/picks/img/og-starbag.jpg">
<link rel="canonical" href="https://kch56330-art.github.io/gaeop/picks/">
<style>
:root{
  --accent:#e8452c; --accent-d:#c7341d; --ink:#17181c; --sub:#7a7f8a;
  --line:#efe4cf; --cream:#faf3e6; --card:#ffffff; --rocket:#1d6ff2; --gold:#b8860b; --green:#03c75a;
}
*{box-sizing:border-box; -webkit-tap-highlight-color:transparent}
html{scroll-behavior:smooth}
html,body{margin:0; padding:0}
body{
  background:var(--cream); color:var(--ink); line-height:1.45;
  font-family:-apple-system,BlinkMacSystemFont,"Apple SD Gothic Neo","Malgun Gothic","Noto Sans KR",Roboto,sans-serif;
  word-break:keep-all; -webkit-text-size-adjust:100%;
}
a{color:inherit; text-decoration:none}
img{display:block; max-width:100%}
.page{max-width:560px; margin:0 auto; background:var(--cream); min-height:100vh; position:relative; padding-bottom:24px}
@media(min-width:640px){body{background:#efe4cc} .page{box-shadow:0 0 40px rgba(90,60,10,.10)}}
.wrap{padding:0 12px}

/* 상단 프로필 (인포크 스타일) */
.profile{text-align:center; padding:0 16px 4px; background:linear-gradient(180deg,#fff1cf 0%,#fdeac2 52%,var(--cream) 100%)}
.profile .cover{height:62px; margin:0 -16px; border-radius:0 0 28px 28px;
  background:linear-gradient(135deg,#ffc24d 0%,#ff9233 55%,#f4653a 100%)}
.profile .avatar{width:86px; height:86px; border-radius:50%; margin:-45px auto 0; border:4px solid #fff; background:#fff;
  object-fit:cover; box-shadow:0 6px 18px rgba(150,90,0,.20)}
.pname{margin:8px 0 0; font-size:24px; font-weight:900; letter-spacing:-.6px}
.ptag{margin:2px 0 0; font-size:15px; font-weight:800; color:#6b5326; letter-spacing:-.3px}
.pdesc{margin:6px 0 0; font-size:12.5px; color:#927c57; line-height:1.5}
.plinks{display:flex; justify-content:center; gap:7px; margin-top:10px; flex-wrap:wrap}
.plinks a{display:inline-flex; align-items:center; gap:5px; background:#fff; border:1px solid #f2e2c0; border-radius:999px;
  font-size:12.5px; font-weight:800; padding:7px 12px; color:#4d3d1c; box-shadow:0 1px 2px rgba(120,80,0,.07)}
.plinks a:active{background:#fff8e8}
.fc-top{margin:12px 0 0; font-size:11px; color:#8c7550; line-height:1.5; background:#fff8e6; border:1px solid #f1e1bd;
  border-radius:12px; padding:8px 10px; text-align:left}

/* 상단 고정 검색창 + 카테고리 칩 */
.sticky{position:sticky; top:0; z-index:30; background:rgba(250,243,230,.94); backdrop-filter:blur(10px);
  -webkit-backdrop-filter:blur(10px); padding:10px 0 6px; box-shadow:0 8px 16px -12px rgba(120,90,20,.45)}
.searchrow{position:relative; display:flex; align-items:center}
.searchrow input{width:100%; border:1px solid #f0e0bf; background:#fff; color:var(--ink); font-family:inherit;
  font-size:15.5px; font-weight:700; padding:13px 44px 13px 42px; border-radius:999px; outline:none;
  box-shadow:0 2px 10px rgba(120,90,20,.08)}
.searchrow input::placeholder{color:#b3a488; font-weight:600}
.searchrow input::-webkit-search-cancel-button{display:none}
.searchrow input:focus{border-color:#f0a83a; box-shadow:0 0 0 3px rgba(240,168,58,.24)}
.searchrow .ico{position:absolute; left:15px; font-size:15px; pointer-events:none}
.searchrow .clr{position:absolute; right:6px; border:0; background:transparent; color:var(--sub); font-size:15px;
  padding:9px 11px; cursor:pointer; display:none; border-radius:999px}
.searchrow .clr.show{display:block}
.chips{display:flex; gap:7px; overflow-x:auto; padding:9px 12px 3px; margin:0 -12px; scrollbar-width:none}
.chips::-webkit-scrollbar{display:none}
.chip{flex:0 0 auto; border:1px solid #eddfc0; background:#fff; color:#4b4231; font-size:13.5px; font-weight:800;
  padding:8px 12px; border-radius:999px; cursor:pointer; font-family:inherit; display:inline-flex; align-items:center; gap:4px}
.chip .cc{font-size:11px; font-weight:800; color:#b0a288}
.chip.on{background:#2b2415; border-color:#2b2415; color:#fff}
.chip.on .cc{color:#e6d7b8}
.chip-own.on{background:var(--gold); border-color:var(--gold); color:#fff}
.chip-own.on .cc{color:#fff3c4}
.chip-tag{border-color:#bfe3c8; background:#f3fbf5; color:#14622f}
.chip-tag.on{background:#15803d; border-color:#15803d; color:#fff}
.chip-tag.on .cc{color:#d6f5de}
.resultline{display:none; margin:12px 2px 0; font-size:13px; color:#7a5b17; font-weight:800}
.resultline.show{display:block}
.empty{display:none; text-align:center; padding:46px 12px; color:#8a7a5c; font-size:15px; font-weight:800; line-height:1.7}
.empty.show{display:block}
.empty a{display:inline-block; margin-top:10px; background:var(--accent); color:#fff; font-size:14px; font-weight:900;
  padding:11px 16px; border-radius:999px; box-shadow:0 2px 0 var(--accent-d)}

.listhead{display:flex; align-items:baseline; justify-content:space-between; gap:8px; margin:14px 2px 8px;
  font-size:12.5px; color:#8a7a5c; font-weight:800}
.listhead b{color:#2b2415; font-size:14px}
.listhead.off{display:none}
.listhead .rh{font-weight:700; color:#a3936f}

/* 번호 카드 리스트 */
.list{display:flex; flex-direction:column; gap:9px}
.card{display:flex; align-items:center; gap:11px; background:var(--card); border-radius:20px; padding:10px;
  box-shadow:0 1px 2px rgba(120,90,20,.06), 0 8px 18px -12px rgba(120,90,20,.28)}
.card.hide{display:none}
.thumb{position:relative; flex:0 0 auto; width:84px; height:84px; border-radius:16px; overflow:hidden; background:#f6efe0; display:block}
.thumb img{width:100%; height:100%; object-fit:cover}
.body{flex:1 1 auto; min-width:0; display:flex; flex-direction:column; gap:3px}
.meta{display:flex; align-items:center; gap:5px; min-width:0; overflow:hidden; height:19px}
.no{flex:0 0 auto; font-size:14.5px; font-weight:900; color:var(--accent); letter-spacing:-.3px}
.cat{flex:0 0 auto; font-size:11px; font-weight:800; color:#6b5a3a; background:#fbf1dc; border-radius:999px;
  padding:2px 7px; white-space:nowrap; line-height:1.45}
.kind{flex:0 0 auto; font-size:11px; font-weight:800; border-radius:999px; padding:2px 7px; white-space:nowrap; line-height:1.45}
.kind.cu{background:#e8f1ff; color:#1a5fd0}
.kind.ali{background:#ffe9e2; color:#b93a12}
.kind.ssmw{background:#fff3c4; color:#7a5b00}
.kind.rocket{background:#1d6ff2; color:#fff}
.name{margin:0; font-size:15px; font-weight:800; line-height:1.32; letter-spacing:-.25px;
  white-space:nowrap; overflow:hidden; text-overflow:ellipsis}
.foot{display:flex; align-items:center; gap:6px; margin-top:2px; min-width:0}
.price{flex:1 1 auto; min-width:0; margin:0; white-space:nowrap; overflow:hidden; text-overflow:ellipsis}
.price .pct{color:var(--accent); font-weight:900; font-size:12.5px; margin-right:2px}
.price .tbd{font-size:12.5px; font-weight:800; color:#6b5326}
.price strong{font-size:15px; font-weight:900; letter-spacing:-.4px}
.price .won{font-size:11.5px; font-weight:800}
.price .orig{font-size:10.5px; color:#a9a08c; text-decoration:line-through; margin-left:3px; font-weight:600}
.btn{flex:0 0 auto; display:inline-flex; align-items:center; gap:2px; background:var(--accent); color:#fff;
  font-weight:900; font-size:12.5px; padding:9px 11px; border-radius:999px; box-shadow:0 2px 0 var(--accent-d);
  letter-spacing:-.2px; white-space:nowrap}
.btn .ar{font-size:11px}
.btn:active{transform:translateY(1px); box-shadow:0 1px 0 var(--accent-d)}
.nbtn{flex:0 0 auto; width:27px; height:27px; border-radius:9px; background:var(--green); color:#fff;
  display:inline-flex; align-items:center; justify-content:center; font-weight:900; font-size:13.5px; box-shadow:0 2px 0 #029a46}
.nbtn:active{transform:translateY(1px); box-shadow:0 1px 0 #029a46}
@media(max-width:380px){
  .thumb{width:76px; height:76px}
  .btn{font-size:11.5px; padding:8px 10px}
  .price strong{font-size:14.5px}
  .price .orig{display:none}
}

/* 영상 딥링크(?p=SSMW-xxx) — 그 상품을 맨 위 첫 카드로 크게 강조 */
.deep-pin{display:none; padding:8px 0 2px}
.deep-pin.show{display:block}
.dp-head{display:flex; align-items:center; flex-wrap:wrap; gap:6px; margin:0 0 9px; font-size:14px; font-weight:900; letter-spacing:-.3px}
.dp-tag{background:var(--accent); color:#fff; font-size:11.5px; font-weight:900; padding:3px 8px; border-radius:999px}
.deep-pin .card{border:3px solid var(--accent); padding:12px; box-shadow:0 12px 28px -10px rgba(232,69,44,.45)}
.deep-pin .thumb{width:104px; height:104px}
.deep-pin .name{white-space:normal; display:-webkit-box; -webkit-line-clamp:2; -webkit-box-orient:vertical; font-size:16px}
.dp-arrow{text-align:center; font-size:12.5px; color:var(--accent); font-weight:900; margin:12px 0 4px}

/* 하단 CTA · 안내 */
.cta-foot{margin:22px 0 0; padding:20px 16px; background:#fff; border-radius:20px; text-align:center;
  box-shadow:0 1px 2px rgba(120,90,20,.06), 0 8px 18px -12px rgba(120,90,20,.28)}
.cta-foot .cta-title{margin:0; font-size:17px; font-weight:900; letter-spacing:-.4px}
.cta-foot .cta-desc{margin:5px 0 12px; font-size:13px; color:var(--sub); line-height:1.5}
.cta-search{display:inline-flex; align-items:center; justify-content:center; gap:6px; padding:13px 18px;
  background:linear-gradient(135deg,#1d6ff2 0%,#1558c7 100%); color:#fff; font-size:15.5px; font-weight:900;
  border-radius:999px; box-shadow:0 3px 0 #0f3f94; letter-spacing:-.3px}
.cta-search:active{transform:translateY(1px); box-shadow:0 2px 0 #0f3f94}
footer{margin:22px 0 0; padding:18px 0 26px; border-top:1px solid #ecdfc4; color:#6f6248; font-size:12px; line-height:1.65}
footer .disc{color:#2b2415; font-weight:800}
footer strong{color:#2b2415}
footer a{color:#b0492f; text-decoration:underline; text-underline-offset:2px}
.top-link{display:inline-block; margin-top:10px; font-size:12.5px; color:#b0492f; font-weight:800}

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
<body>

<div class="page" id="top">

<header class="profile">
  <div class="cover"></div>
  <img class="avatar" src="img/og-starbag.jpg" alt="차현픽 - 노란 별 가방" width="86" height="86">
  <h1 class="pname">차현픽</h1>
  <p class="ptag">매일 생활꿀템 모음</p>
  <p class="pdesc">매일 아침·저녁, 직접 써 보거나 입소문 난 가성비 생활꿀템만 골라 담았어요.<br>번호나 상품명으로 바로 찾아보세요.</p>
  <div class="plinks">
    <a href="https://www.youtube.com/@chahyun_pick26" rel="noopener"><span aria-hidden="true">▶</span> 유튜브 꿀템</a>
    <a href="https://www.tiktok.com/@eomeona_pick" rel="noopener"><span aria-hidden="true">♪</span> 틱톡 @eomeona_pick</a>
  </div>
  <p class="fc-top">이 포스팅은 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다.</p>
</header>

<nav class="sticky" aria-label="번호·상품명 검색과 카테고리">
  <div class="wrap">
    <div class="searchrow">
      <span class="ico" aria-hidden="true">🔍</span>
      <input id="q" type="search" inputmode="search" enterkeyhint="search" placeholder="번호(예: 12) 또는 상품명 입력" aria-label="번호 또는 상품명 검색" autocomplete="off">
      <button type="button" class="clr" id="qclr" aria-label="검색어 지우기">✕</button>
    </div>
    <div class="chips" id="chips" aria-label="카테고리">
{{CHIPS}}
    </div>
  </div>
</nav>

<main class="wrap">
  <section class="deep-pin" id="deepPin" aria-label="영상에서 소개한 상품">
    <p class="dp-head"><span class="dp-tag">영상에서 소개한 상품</span> 아래 버튼을 누르면 바로 이동해요</p>
    <div class="list" id="deepGrid"></div>
    <p class="dp-arrow">▼ 아래는 다른 상품들</p>
  </section>

  <p class="resultline" id="resultline" aria-live="polite"></p>

  <div class="listhead" id="listhead"><span>전체 <b>{{TOTAL}}</b>개</span><span class="rh">최신 번호가 위 · 번호 내림차순</span></div>

  <div class="list" id="list">
{{CARDS}}
  </div>

  <div class="empty" id="empty">검색 결과가 없어요.<br>다른 번호나 키워드로 찾아보세요.<br><a class="cta-search" href="https://link.coupang.com/a/jElbsh9mhw" rel="sponsored"><span aria-hidden="true">🔍</span> 쿠팡에서 직접 찾아보기</a></div>

  <div class="cta-foot">
    <p class="cta-title">찾는 물건이 없나요?</p>
    <p class="cta-desc">쿠팡에서 바로 찾아보세요.</p>
    <a class="cta-search" href="https://link.coupang.com/a/jElbsh9mhw" rel="sponsored"><span aria-hidden="true">🔍</span> 쿠팡에서 찾아보기 <span aria-hidden="true">→</span></a>
  </div>

  <p class="admin-entry"><button type="button" class="admin-link" id="sourcingOpen">🔐 관리자 · 소싱 후보 올리기</button></p>
</main>

<footer>
  <div class="wrap">
    <p class="disc">이 포스팅은 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다.</p>
    <p>가격·할인율·배송 정보는 작성 시점(2027.1.1) 기준이며, 쿠팡·알리익스프레스 정책에 따라 예고 없이 달라질 수 있습니다. 상품 문의·교환·환불은 각 상품 페이지 또는 판매처 고객센터를 이용해 주세요.</p>
    <p>세상만물 스토어 상품은 판매자 <strong>세상만물</strong>(대표 김차현 · 219-16-02374)이 쿠팡·네이버 스마트스토어에서 직접 판매합니다.</p>
    <p>▶ 유튜브 <a href="https://www.youtube.com/@chahyun_pick26" rel="noopener">꿀템 (@chahyun_pick26)</a> · ♪ 틱톡 <a href="https://www.tiktok.com/@eomeona_pick" rel="noopener">@eomeona_pick</a></p>
    <p>© 차현픽</p>
    <a class="top-link" href="#top" onclick="window.scrollTo({top:0,behavior:'smooth'});return false;">▲ 맨 위로</a>
  </div>
</footer>

</div>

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
/* 번호·키워드 즉시 검색 + 카테고리 필터 (2027-01-01 인포크 스타일 개편) */
(function(){
  var list = document.getElementById('list');
  var cards = Array.prototype.slice.call(document.querySelectorAll('.card'));
  var chips = document.querySelectorAll('.chip');
  var q = document.getElementById('q');
  var qclr = document.getElementById('qclr');
  var empty = document.getElementById('empty');
  var rline = document.getElementById('resultline');
  var state = {cat: '전체', kind: '', tag: '', q: ''};
  var total = cards.length;
  var pinned = null;

  /* 카드마다 번호(no)와 검색용 문자열(hay)을 미리 계산 — 번호 없는 카드가 새로 들어와도 자동으로 번호를 붙인다 */
  var maxNo = 0;
  for (var i=0;i<cards.length;i++){ var n0 = parseInt(cards[i].getAttribute('data-no') || '0', 10) || 0; if (n0 > maxNo) maxNo = n0; }
  for (var i=0;i<cards.length;i++){
    var el = cards[i];
    var n = parseInt(el.getAttribute('data-no') || '0', 10) || 0;
    if (!n){
      n = ++maxNo;
      el.setAttribute('data-no', String(n));
      var noEl = el.querySelector('.no');
      if (noEl) noEl.textContent = '#' + n;
      else { var nb = el.querySelector('.body') || el; var ns = document.createElement('span'); ns.className = 'no'; ns.textContent = '#' + n; nb.insertBefore(ns, nb.firstChild); }
    }
    el._no = String(n);
    var nmEl = el.querySelector('.name');
    el._hay = ((el.getAttribute('data-search') || '') + ' ' + (el.getAttribute('data-cat') || '') + ' ' + (nmEl ? nmEl.textContent : '')).toLowerCase().replace(/\s+/g, '');
  }

  /* 🎯 영상 딥링크 ?p=SSMW-xxx → 그 상품을 맨 위 첫 카드로 크게 강조 (2026-12-29) */
  (function(){
    var raw = '';
    try { raw = new URLSearchParams(location.search).get('p') || ''; } catch (e) {}
    if (!raw) {
      var m = (location.hash || '').match(/#(?:p=)?([A-Za-z0-9_-]+)/i);
      if (m) raw = m[1];
    }
    if (raw && (location.hash || '').toLowerCase().indexOf('sourcing') !== -1) return;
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
    if (nm) document.title = nm.textContent.trim().slice(0, 40) + ' | 차현픽 · 매일 생활꿀템 모음';
  })();

  function apply(){
    var raw = (state.q || '').trim().toLowerCase();
    var numQ = raw.replace(/^#/, '').replace(/번$/, '').replace(/\s+/g, '');
    var numeric = raw.length > 0 && /^[0-9]+$/.test(numQ);
    var toks = raw.replace(/\s+/g, ' ').split(' ').filter(Boolean);
    var exact = false;
    if (numeric) {
      for (var e=0;e<cards.length;e++){ if (cards[e]._no === numQ) { exact = true; break; } }
    }
    var shown = 0;
    for (var i=0;i<cards.length;i++){
      var el = cards[i];
      var okCat = (state.cat === '전체') || (el.getAttribute('data-cat') === state.cat);
      var okKind = !state.kind || (el.getAttribute('data-kind') === state.kind);
      var okTag = !state.tag || (' ' + (el.getAttribute('data-tags') || '') + ' ').indexOf(' ' + state.tag + ' ') !== -1;
      var okQ = true;
      if (raw){
        if (numeric){ okQ = exact ? (el._no === numQ) : (el._no.indexOf(numQ) === 0); }
        else { for (var t=0;t<toks.length;t++){ if (el._hay.indexOf(toks[t]) === -1) { okQ = false; break; } } }
      }
      var show = (pinned === el) || (okCat && okKind && okTag && okQ);
      el.classList.toggle('hide', !show);
      if (show) shown++;
    }
    for (var j=0;j<chips.length;j++){
      var c = chips[j];
      var on = c.hasAttribute('data-tag') ? (state.tag === c.getAttribute('data-tag'))
        : c.hasAttribute('data-kind') ? (state.kind === c.getAttribute('data-kind') && !state.tag)
        : (!state.kind && !state.tag && c.getAttribute('data-cat') === state.cat);
      c.classList.toggle('on', on);
    }
    empty.classList.toggle('show', shown === 0 && !pinned);
    var filtering = !!state.kind || !!state.tag || state.cat !== '전체' || !!raw;
    var lh = document.getElementById('listhead');
    if (lh) lh.classList.toggle('off', filtering);
    rline.classList.toggle('show', filtering);
    if (filtering) rline.textContent = (numeric && exact ? '#' + numQ + '번 상품 · ' : '') + '조건에 맞는 상품 ' + shown + '개 (전체 ' + total + '개)';
    qclr.classList.toggle('show', q.value.length > 0);
  }

  for (var k=0;k<chips.length;k++){
    chips[k].addEventListener('click', function(){
      if (this.hasAttribute('data-tag')) { state.tag = this.getAttribute('data-tag'); state.kind = ''; state.cat = '전체'; }
      else if (this.hasAttribute('data-kind')) { state.tag = ''; state.kind = this.getAttribute('data-kind'); state.cat = '전체'; }
      else { state.tag = ''; state.kind = ''; state.cat = this.getAttribute('data-cat'); }
      apply();
    });
  }
  if (q) q.addEventListener('input', function(){ state.q = this.value; apply(); });
  if (qclr) qclr.addEventListener('click', function(){ q.value = ''; state.q = ''; apply(); q.focus(); });

  /* 공유 링크 ?q=12 로 바로 검색 */
  try {
    var q0 = new URLSearchParams(location.search).get('q');
    if (q0) { q.value = q0; state.q = q0; }
  } catch (e) {}
  apply();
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
      <a class="auxbtn" href="docs/direct-sales-2026-12.pdf?v=202612311305" target="_blank" rel="noopener noreferrer">📄 직접판매 12월 보기</a>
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
