# C-MAPSS 인터랙티브 HTML 보고서 (가상의 항공 엔진 정비 기지)

## 무엇을·왜
ML을 모르는 사람도 3분 안에 "엔진 센서 기록 → 남은 수명(RUL) 예측 → 경보" 흐름을 이해하도록 만든 7장짜리 인터랙티브 보고서.
분석 결과(report.md, eval/, model/, sim/web/)를 웹으로 보여 주는 해석·보고 단계 산출물이다.

## 파일
| 파일 | 내용 |
|---|---|
| index.html | 7장 본문 (인트로 → 정비 기지 3D → 엔진 해부 → 데이터 흐름 → AI 학습 → 남은 수명 → 직접 해보기) |
| style.css | 김고와 지침(gowa_guide.md, v2 우선) 값 |
| scene.js | three.js 3D (기지·엔진). 렌더러 하나를 인트로/2장/3장이 옮겨 씀 |
| content.js | 구역·모듈·흐름·학습 카드·6장 카드 문장 (report.md "HTML 장별 짧은 문장" 원문·등급) |
| app.js | 장 넘기기·자동 재생·차트·7장 슬라이더 |
| data.js | build_data.py가 분석 파일에서 뽑아 넣은 값 (fetch 대신 js — file://에서 fetch가 막힘) |
| build_data.py | data.js 생성기. data.js가 있으면 실행을 거부(덮어쓰기 방지) — 다시 만들려면 data.js를 먼저 치운다 |
| cap/ | 1440×900 전 장 캡처 + 00_전체_모음.png |
| check/ | 검증 도구·결과 (아래) |

check/: check_ch7.py·check_ch7.csv(7장 파이썬 vs 브라우저 404점 대조), browser_check.json(브라우저 표시 값), range_test_result.json(범위 밖·이상한 주소값), nav_autoplay_test_result.json(휠·키보드·자동 재생, jobs_nav.json으로 실행), offline_test_result.json·offline_02.png(CDN 차단), resize_1280x800_1024x768.png·resize_test_result.json(창 크기 변경 뒤 14px 하한·화면 밖 넘침), console_errors_final.json·console_errors_check.json(콘솔 오류), cdp_cap.mjs·jobs_*.json(헤드리스 Edge 캡처 스크립트; 실행하려면 `msedge --headless=new --remote-debugging-port=9333` 를 먼저 띄운다).

## 사용법
- index.html 더블클릭. 3D는 인터넷 필요(three.js r147, cdn.jsdelivr.net). 없으면 3D 자리에 안내 문구가 뜨고 나머지는 동작.
- 넘기기: 휠(1번=1장, 1초 잠금, 3D 위에서도 같음), ↑↓·PgUp/PgDn·Space·Home/End, 숫자 1~7, 오른쪽 점 메뉴. 3D 확대·축소는 Ctrl+휠, +/− 버튼, 두 손가락 핀치.
- 주소: `#장번호&옵션`. 옵션 sub=FD001~4, p=0~100(진행도, 밖이면 0·100으로 막음), zone=1~7, explode=1, mod=전체|팬|저압 압축기|고압 압축기|연소기|터빈, card=1~6(5장), flow=1~6(4장), tr=u10(4장 실제 기록 한 대), scat=ALL|FD001~4(6장 산점도), p6=0~3(6장 탭, 3=현장 조치), play=1(자동 재생), check=1(7장 대조값을 #check에 기록).
- 자동 재생: 장별 시간 [10,14,10,12,10,8,9]초 = 73초, 7장에서 FD001 진행도 0→90% 한 번 움직이고 멈춤. 아무 조작(휠·키·클릭)이나 하면 멈춤.

## 전제
- 현장: 엔진 정비 기지 (형님 확인: '응 엔진 정비 기지로 만들어줘'). 화면 이름은 가상의 항공 엔진 정비 기지. 데이터는 NASA C-MAPSS 시뮬레이션 → 2장에 "적용 예시 현장(데이터 출처: NASA C-MAPSS 시뮬레이션)" 표기. 특정 회사·공항 부지를 본뜨지 않음.
- 구역↔컬럼 (김샅샅 satsat_field.md):

| 구역 | 나오는 데이터 |
|---|---|
| ① 비행 중 엔진 | unit, cycle, op_setting_1~3, sensor_1~21 |
| ② 엔진 상태 감시 센터 | unit, cycle, op_setting_1~3, sensor_*, subset / 결과: rul_pred, rul_true, ae_alarm, last_recon_error |
| ③ 격납고 | RUL 예측값을 받아 활용만 (컬럼 없음) |
| ④ 입고·분해, ⑤ 모듈 정비, ⑥ 엔진 시험동, ⑦ 출고·재장착 | 데이터 없음 |

- 참고 사이트: https://www.genohco.com/kr/ (gdweb https://www.gdweb.co.kr/sub/view.asp?str_no=22060), 확인일 2026-12-09.
- test 열람: 분석 쪽에서 2026-12-09 15:10:34 1번. 이 HTML은 eval/test_predictions.csv(저장 파일)만 읽고 test 원본은 열지 않음.
- 6장 산점도: 707대 전부 그림, 짧은 관측 19대·학습 범위 밖 80대는 속 빈 표시.
- 6장 RMSE 95% 구간 상한 FD001 13.54·FD003 14.88은 eval_rul.csv 값을 소수 둘째 자리로 반올림한 것(report.md·분석 README와 같음).
- 7장: sim/web 미리 계산한 표만 보여 줌(보간 없음). 진행도 슬라이더는 degradation_table.json. 범위 밖 행이면 값 대신 "—"와 "학습 범위 밖".
- 7장 입력은 0~100%로 막혀 있어 진행도 표 안에는 학습 범위 밖 점이 없다(range_test_result.json oorPointsInTable 0). 그래서 cap/07_직접해보기_범위밖.png는 #7&p=150을 넣어 100%로 막힌 화면이다.

## 미완·주의점
- cycle 효과만 따로 보는 조작은 뺐다(현실에 없는 조합). 5장 카드 3 센서 추가 효과 한 줄로 대신한다. sim\web\cycle_shift_table.json은 기록용 보존.
- 오프라인이면 3D(인트로 배경·2장·3장)는 안 보임. three.js를 로컬에 두지 않았다.
- 글꼴은 웹폰트를 받지 않고 시스템 글꼴 순서대로 씀 — PC마다 글자 폭이 조금 다를 수 있다.
- 글·조작부는 1440×900 기준 상자를 화면 비율에 맞춰 줄이거나 키운다. 1024×768·1280×800은 확인, 세로로 긴 휴대폰 화면은 검증 안 됨.
- 3D 위 글자는 반투명 바탕으로 가독성을 맞췄지만 카메라 각도에 따라 대비가 약해지는 순간이 있다.
- 헤드리스 Edge(SwiftShader)에서만 확인. 실제 GPU 브라우저의 성능·프레임은 검증 안 됨.
- 김고와 지침과 다르게 한 곳: 1장 제목 위치(문장 4개 자리), 2장 자동 재생 14초, 3D 확대는 Ctrl+휠·+/− 버튼(휠은 3D 위에서도 장 넘김), 7장 예측 소수 1자리·모델/출처 줄을 바닥으로, 6장 설명 18px.
