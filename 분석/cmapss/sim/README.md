# C-MAPSS 시뮬레이터 (김뚝딱, 2026-12-09)

## 무엇·왜
김파고의 예측 함수 `../model/predict.py`의 `run_engine`을 **고치지 않고 그대로** 불러, 조건(엔진 이력)을 넣고 보고서·HTML 예측 장용 그래프를 저장한다.
HTML 7장 "직접 해보기"용 미리 계산한 표(JSON)도 여기서 만든다(HTML 제작은 다음 단계).

## 파일
| 파일 | 내용 |
|---|---|
| `simulator.py`, `simulator_output.txt` | 전체 실행·콘솔 기록 |
| `conditions.csv` | 그래프마다 넣은 조건(입력·진행도·뽑은 unit·상태). 범위 밖으로 막힌 입력도 여기 남김 |
| `figs/a_전형엔진_FD00x.png` | 열화 진행도 0/25/50/75/100% 지점 표시한 전형 엔진 RUL 예측 + 재구성 오차·임계값·AE 경보 |
| `figs/b_fit엔진_FD00x_unitN.png` | fit 엔진 실제 이력 8대: 실제 RUL(상한/미적용) vs 예측, AE 경보 vs 기준 IQR 3×3 경보 |
| `figs/c1_test_실제vs예측.png` | test 실제 vs 예측(위: 정답 125 상한, 아래: 상한 없음), 정답 >125는 주황 삼각형, Ridge(기준 모델, test_predictions.csv rul_pred_ridge)는 회색 점 |
| `figs/c2_test_경보.png` | 정답 RUL ≤ 10 미경보(AE 15/49, 기준 0/49)와 울린 엔진 중 이른 경보(AE 14/156, 기준 38/230) |
| `check_samples.csv` | `model/sim_samples.csv` 92행을 시뮬레이터로 다시 돌린 대조표 |
| `check_numbers.csv` | 그래프에 쓴 숫자 128개 대조. 열 뜻은 행마다 `note`에 적었다(기본: readme = README 값, eval_file = 파일 값, recomputed = test_predictions.csv 재계산). a 임계값·진행도 예측, b 경보 cycle·실제 RUL, c1 서브셋별 그림·뺀·x=125 수, c2 서브셋 막대 값 포함 |
| `web/degradation_table.json` | 서브셋별 열화 진행도 0~100%(1% 단위, 404점) → rul_pred·recon_error·threshold·alarm·out_of_range |
| `web/check_json.csv` | JSON 값 vs 파이썬 run_engine 결과 vs `model/sim_slider_degradation.csv` 저장 출력 대조 |

## 사용법
실행 순서 (cycle_shift.py가 `web/degradation_table.json`을 대조용으로 읽으므로 simulator.py가 먼저다):
1. `cd 분석/cmapss/sim && python -W ignore -X utf8 simulator.py > simulator_output.txt`
2. `rm web/cycle_shift_table.json web/check_cycle_json.csv` (cycle_shift.py는 덮어쓰기를 막아 두었다) 후 `python -W ignore -X utf8 cycle_shift.py > cycle_shift_output.txt`
- simulator.py는 대조 3종(샘플·숫자·JSON) 중 하나라도 어긋나면, cycle_shift.py는 4,848점 대조가 어긋나면 마지막 assert에서 멈춘다.

## 전제
- 읽는 데이터: fit 엔진(`prep/train_prep.csv` + `split_engines.csv`의 part=fit), `model/sim_*.csv`, test는 저장 결과(`eval/test_predictions.csv`, `eval_rul.csv`, `review_*.csv`)만. val 엔진·test 원본·cmapss_test_rul.csv는 읽지 않는다(test 새 열람 0).
- 열화 진행도 p → cycle = round(31 + p/100 × (수명 중앙값 − 31)) (`sim_handoff.py`와 같은 정의). 진행도 p의 출력 = 전형 이력 1~cycle 행을 넣은 run_engine 마지막 행.
- b의 엔진 선택: `np.random.default_rng(42)` 하나로 FD001→FD004 순서로 서브셋마다 fit unit 2대를 뽑음 → FD001 10·76, FD002 115·260, FD003 9·74, FD004 27·126. 학습에 쓴 엔진이라 **성능 근거 아님**(그림 제목에 표기).
- 기준 IQR 경보는 `common.iqr_flag`(초기 IQR 밖 센서 3개 이상) & cycle > 30이 3 cycle 연속(M10, predict_test.py와 같은 규칙).
- c1에서 짧은 관측(19대)·학습 범위 밖(80대) 엔진은 **점을 그리지 않았다**(두 조건 겹침 0대, 19+80=99대 제외, 608대 표시). 패널 제목 RMSE는 그 엔진을 포함한 `eval_rul.csv` 707대 주 지표 값이고 "전체 기준"이라 적었다. 별도 줄 성적은 그리지 않았다.
- 모든 그림에 "합성 데이터, 시드 42 모델 하나", "125 상한 기준", 늦은 예측 주석("실제 남은 수명 0~30 구간 +1.79[추정], 31~60 구간 +4.23[확인됨] (test, 125 상한 기준)", 출처 eval/review_bands_ci.csv 전체 행). 0~60을 합친 값은 출처가 없어 쓰지 않는다(김따짐 보고서 비판 4번).
- 학습 범위 밖(out_of_range) 행이 하나라도 있으면 그리지 않고 `conditions.csv`에 경고만 남긴다. 시연 2건(cycle +1000, sensor_11 학습 최대+1)이 실제로 막힌 기록이 있다.

## 주의
- a는 **설명용 예시(전형 엔진, 모델 예측)**다. 전형 엔진은 RUL별 센서 중앙값이라 실제 엔진보다 매끈하고 단일 운전 조건이다. test 성적처럼 쓰지 말 것.
- FD002 전형 엔진은 100%까지 AE 경보가 없다(마지막 오차가 임계 1.086을 넘지만 3 cycle 연속 미충족). JSON에서도 FD002 alarm은 전부 false다.
- `degradation_table.json`은 진행도(센서+cycle 묶음)만 담는다. cycle만 옮긴 값은 `web/cycle_shift_table.json`(추가 1)에 있다. cycle만 옮기면 예측이 단조롭지 않다(model README S1). HTML에서 "AI가 나이를 읽는다"로 쓰지 말 것.
- matplotlib 흰 바탕 그림이다. HTML(검정 바탕)에서는 JSON·csv로 다시 그린다. Malgun Gothic에 없는 유니코드 빼기 기호(−)는 그림 글자에 쓰지 않는다(네모로 깨짐).

## 추가 1: 7장 보조 슬라이더 "cycle만 옮기기" 표 (김고와 지침 v2 7절 (가)안)
| 파일 | 내용 |
|---|---|
| `cycle_shift.py`, `cycle_shift_output.txt` | 생성·대조 스크립트와 콘솔 기록 |
| `web/cycle_shift_table.json` | 서브셋별 진행도 0~100%(1%) × cycle 이동량 12단계 = 1,212점(4 서브셋 4,848점). 범위 밖 점은 `out_of_range: true`이고 값은 null |
| `web/check_cycle_json.csv` | JSON 값 vs 파이썬 run_engine 결과(4,848점), shift 0은 `degradation_table.json`과도 대조 |
- 정의: 진행도 p의 전형 이력(1~base_cycle 행)에서 센서는 그대로 두고 **모든 행의 cycle에 shift를 더해** run_engine에 넣은 마지막 행. last_cycle = base_cycle + shift.
- 이동량 단계 = **0, +50, …, +550 (50 간격, 12단계)**. 이유:
  - 학습 cycle 최대(FD001 362 ~ FD004 543)를 넘기려면 진행도 0%(cycle 31)에서 최대 +513이 필요하다. 그래서 +550까지 넣어 **네 서브셋 모두 같은 진행도에서 범위 안·밖이 둘 다 나오게** 했다.
  - 50 간격이면 범위 경계 앞뒤가 모두 들어간다. 예: FD001에서 범위 밖이 시작되는 진행도는 +200이면 79%, +300이면 19%, +350이면 0%다(cycle_shift_output.txt).
  - **음수 이동은 뺐다.** 앞쪽 행의 cycle이 0 이하가 돼 실제 이력으로 성립하지 않는다. 이때 run_engine은 그 행들을 범위 밖으로 표시하지만 마지막 행 값은 나온다(model README 김꼼꼼 지적 10). 이것은 "범위 밖"과 "값 있음"이 섞이는 경우라 HTML 경고 규칙이 애매해진다.
- out_of_range = 입력 행 중 하나라도 학습 범위 밖이면 true다. shift ≥ 0이면 마지막 행 판정과 같고(assert), last_cycle > 학습 최대와 정확히 같다(assert).
- 관찰 [해석 보류, 설명용]: 센서를 고정하고 cycle만 늘리면 예측이 커진다. 예: FD001 진행도 50%는 cycle 115 → 165 → 215에서 103.0 → 113.5 → 124.3이다. 그래서 HTML에 "예측이 단조롭게 줄지 않음 — 'AI가 나이를 읽는다'는 뜻 아님"을 같이 둔다(JSON meta.note).
- 결과: 4,848 / 4,848 일치, shift 0 = degradation_table.json 404 / 404. JSON 845,077 bytes(공백 없이 저장).

## 추가 2: 그래프 수정 (김고와 그래프 확인 7건 반영)
- 수정 전 옛 그림(v1·v2, 28장)과 옛 실행 기록은 형님 확인 후 삭제했다(2026-12-09). test 열람 증거가 아님(저장 파일만 읽음).
- 바뀐 것:
  - 각주·주석 9pt, 두 줄, 불투명 흰 배경. 주석 박스는 zorder 10이다.
  - a·b는 정답 점선을 예측선 위(zorder 3)에 그린다.
  - a는 진행도 라벨에 흰 배경을 깔고, 정답선이 점 위에 있으면 라벨을 점 아래로 둔다. y 최대는 165다.
  - b에서 AE와 기준 IQR이 같은 cycle이면(FD003 unit 9: 254, unit 74: 152) 선 하나와 "AE·기준 IQR 같은 cycle N" 글자를 쓴다. b 아래 패널은 로그 축이고, 범례는 축 밖 오른쪽에 둔다.
  - c1은 아래 범례에 "정답 125 경계"를 넣고, 위 패널에 "x=125에 N대"(11·44·15·52, 그림에 그린 엔진 기준)를 넣었다.
  - c2는 각주에 치우침 문구와 포함 범위를 넣었다. 왼쪽은 "AE n/N · IQR n/N", 오른쪽 막대에는 "이른/울림"을 적고, 제목에 이른 경보 정의를 넣었다.
- 로그 축 눈금의 수학 글꼴 빼기 기호(U+2212)가 깨져 일반 숫자 표기(0.1, 1, 10)로 바꿨다.
- **c1의 "그림 608대"와 "±20 안 608/707"은 뜻이 다른 숫자이고 우연히 같다.**
  - 그림 608대 = 짧은 관측·학습 범위 밖을 뺀 엔진 수(707 − 99)다.
  - ±20 안 608 = 707대 전체 중 |예측 − 125 상한 정답| ≤ 20인 엔진 수다.
  - 두 집합의 겹침은 514대다. 그림에 있지만 ±20 밖인 엔진이 94대, 그림에 없지만 ±20 안인 엔진이 94대다(test_predictions.csv로 확인).
- c2 포함 범위: `review_alarm.csv`는 test 707대 전체 기준이다. 짧은 관측 19대도 들어 있지만 구조상 경보를 낼 수 없고, 정답 RUL ≤ 10 엔진 중에는 0대다. 학습 범위 밖 80대도 포함되고, RUL ≤ 10 중에는 9대다.

## 추가 3: 김꼼꼼 대조 반영 (숫자 계산은 그대로)
- 등급 표시:
  - 늦은 예측 주석과 `degradation_table.json` meta.bias_note를 "0~30 +1.79[추정], 31~60 +4.23[확인됨]"으로 바꿨다. 옛 "+2~4 cycle(0~60)"은 출처가 없어 뺐다. check_numbers.csv에 +1.79 행을 더해 128행이 됐다.
  - c1 "상한 없이 509/707"과 c2 "AE 15/49"에 [추정, 결과 본 뒤 추가]를 붙였다.
  - c2 오른쪽에서 이른 경보 10건 미만 칸(AE 네 칸, 기준 IQR FD001·002)에 "해석 보류"를 붙였다.
- b 범례: 실제 RUL이 125를 넘으면 ", 상한 없음"을 붙인다(FD003 unit 9: 152).
- c2는 라벨이 겹쳐 그림 폭을 14에서 17로 넓혔다.
- c1 범례가 Ridge 점을 가려 그림 밖 오른쪽에 4패널 공통 범례 하나로 뺐다(폭 18→20). c2 오른쪽 제목 괄호는 "(AE가 적은 데는 덜 울린 것도 일부 작용)"으로 바꿨다(보고서 비판 2번: 울린 엔진 대비로도 AE가 낮음). degradation_table.json 해시는 그대로(`4da7a848…`)라 cycle_shift 대조 기록(16:07:07)이 유효하다.
- `check_numbers.csv`: 30행에서 128행으로 늘렸다(위 파일 표). 128/128 일치.
- 실행 순서 재확인(bias_note 변경 뒤): simulator.py 마지막 실행 2026-12-09 16:01(degradation_table.json 16:01:46, SHA-256 `4da7a848…`) 뒤 cycle_shift.py 16:07:07에 끝났다. 4,848/4,848 일치, shift 0 = degradation_table.json 404/404.
- 이번 수정은 형님 지시로 옛 그림 보존 폴더를 만들지 않았다.

## 미완
- HTML(6장 예측 그림 다시 그리기, 7장 직접 해보기)은 다음 단계다. 이 폴더는 그래프·JSON 데이터까지만 만든다.
- 그림 배치는 김고와 확인 기준이다. 새 등급 글자와 c2 폭 변경 뒤의 그림은 김고와가 아직 다시 보지 않았다.
