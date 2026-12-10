# 6장 개편용 data6.js (김파고, 2026-12-10)

## 결론
- `html\data6.js`(55,869 bytes, 707행 × 15열)를 `html\build_data6.py`로 만들었다. assert 전부 통과. [사실]
- 값은 `eval\test_predictions.csv`(저장된 test 예측)에서만 옮겼다. test 정답 원파일 재열람 0, 새 모델·새 예측 0. 누적 test 열람 1회(2026-12-09 15:10:34) 그대로(스크립트에서 `test_conditions.json` count == 1 확인). [사실]
- 자동 재생 샘플(FD001): **unit 4 → unit 2 → unit 25** (±20 안 / ±20 밖 / 실제 125 초과). [사실(규칙 적용 결과)]
- `data.js`·`build_data.py`는 고치지 않았다(data.js는 TEST 대조용으로 읽기만). 상태 3단계 열·센서 추세는 형님 결정 (가)·(ㄱ)이라 넣지 않았다.

## 파일
| 파일 | 내용 |
|---|---|
| `C:\Users\이건열\Desktop\agent\분석\cmapss\html\build_data6.py` | 생성 스크립트. data6.js가 있으면 실행 거부(build_data.py와 같은 방식). 실행: `python -X utf8 build_data6.py` |
| `C:\Users\이건열\Desktop\agent\분석\cmapss\html\data6.js` | `window.COLS6`(열 이름), `window.ENG6`(묶음별 배열, unit 순), `window.META6`(묶음 상수), `window.SAMPLE6`(자동 재생 샘플) |

`ENG6[FD][i]` = unit i+1 (TEST와 같은 순서, assert로 확인).

## 열 정의 (`ENG6` 15열, 출처는 모두 `eval\test_predictions.csv`)
| # | 열 | 단위 | 원 컬럼 / 계산 | 비고 |
|---|---|---|---|---|
| 0 | unit | — | `unit` | |
| 1 | obs_len | cycle | `obs_len` | 타임라인 "지금" 위치 |
| 2 | short_obs | bool | `short_obs` | obs_len ≤ 32, 19대 |
| 3 | out_of_range | bool | `out_of_range` | 80대 |
| 4 | n_oor_rows | 행 | `n_oor_rows` | |
| 5 | rul_pred | cycle | `rul_pred` 소수 3자리 | HGB, 0~125 클립. 125면 "125 이상" |
| 6 | rul_pred_ridge | cycle | `rul_pred_ridge` 소수 3자리 | |
| 7 | rul_true | cycle | `rul_true` | 상한 없음 |
| 8 | rul_true_capped | cycle | `rul_true_capped` | 125 상한 |
| 9 | err | cycle | `rul_pred − rul_true_capped`(반올림 전 값으로 뺀 뒤 3자리) | + = 늦은 예측 |
| 10 | hit20 | bool | `abs(err) ≤ 20`, **반올림 전 값으로 판정** | T7, eval/evaluate.py 62행. 등급 [사실(계산)] |
| 11 | hit20_uncapped | bool | `abs(rul_pred − rul_true) ≤ 20` | 등급 [추정, 결과를 본 뒤 추가] |
| 12 | ae_first_alarm_cycle | cycle / null | `ae_first_alarm_cycle` | null = AE 경보 없음(`ae_alarm`과 1:1 assert) |
| 13 | base_first_alarm_cycle | cycle / null | `base_first_alarm_cycle` | null = 단순 규칙 경보 없음(`base_alarm`과 1:1 assert) |
| 14 | last_recon_error | 무단위 | `last_recon_error` 소수 4자리 | 임계값은 META6 |

`META6[FD]`: n, rul_pred_dummy(묶음 상수, 3자리), ae_threshold(4자리), train_range_cycle·rul_model·seed(`eval\test_conditions.json`), hit20_n, hit20_uncapped_n.
묶음 성적(RMSE·95% 구간 등)은 넣지 않았다. 설계안 4-1절대로 `content.js` CARDS6를 쓴다.

정답으로 만든 컬럼(`*_rul_at_alarm`, `*_early_alarm`)은 넣지 않았다(조사 1절).

## assert 결과 (전부 통과, 실행 출력 "ALL ASSERTS PASSED")
| 점검 | 기대 | 결과 |
|---|---|---|
| 행 수 | 707 | 707 |
| 묶음별 대수 | 100 / 259 / 100 / 248 | 같음. unit 1부터 연속, (subset, unit) 중복 0 |
| ±20 안(상한) | 89 / 218 / 91 / 210, 합 608 | 같음 (`eval\review_hit.csv` test_hit_capped_n와도 같음) |
| ±20 안(상한 없이) | 합 509 | 같음 (review_hit test_hit_uncapped_n 묶음별 84·177·88·160과도 같음) |
| 전체 RMSE | 13.34 | 13.3375, `eval\eval_rul.csv` 전체 rmse와 1e-9 안 |
| 전체 상한 미적용 RMSE | 23.23 | 같음 |
| 묶음별 HGB·Ridge·Dummy RMSE | eval_rul.csv rmse·ridge_rmse·dummy_rmse | 1e-9 안 |
| AE 경보 / 단순 규칙 경보 | 156 / 230 | 같음 |
| 짧은 관측 / 범위 밖 / 겹침 | 19 / 80 / 0 | 같음. short_obs = (obs_len ≤ 32) |
| 실제 > 125 | 150 | 같음 |
| AE 임계값 | test_conditions.json | 같음 |
| data.js TEST와 대조 | 정답·상한 정답·HGB·Ridge·짧은 관측·범위 밖 | 707행 전부 같음(예측은 1e-3 안) |
| 3자리 반올림 뒤 적중 표시 | 반올림 전 판정과 같음 | 같음. |오차|가 정확히 20인 엔진 0 |

## 자동 재생 샘플 3대 (FD001)
규칙(값을 보기 전에 정함, 스크립트가 적용):
1. FD001에서 짧은 관측·학습 범위 밖 엔진을 뺀다.
2. 남은 엔진을 unit 번호 순으로 보고, 처음 나오는 ① ±20 안이면서 실제 ≤ 125, ② ±20 밖, ③ 실제 > 125(①②와 다른 엔진)를 고른다.
3. 재생 순서는 ① → ② → ③.

이유:
- 설계안 6-2절 예시(±20 안·밖·125 초과)를 그대로 쓴다. 세 경우가 6장에서 화면이 다르게 그려지는 세 가지라 한 번씩 보인다(○ 배지 / × 배지 / "125 상한 기준 ○·상한 없이 ×" 배지 둘).
- "unit 번호가 가장 작은 것"은 값을 골라 쓰지 않는 규칙이다. 오차가 가장 큰·작은 엔진을 고르면 성적이 실제보다 좋거나 나빠 보인다.
- 짧은 관측·범위 밖은 해석 보류 집단이라 첫 인상용 샘플에서 뺐다.

결과:
| 순서 | unit | 관측 | 예측 | 실제(상한) | 오차 | ±20 | 상한 없이 | 경보 |
|---|---|---|---|---|---|---|---|---|
| ① | 4 | 106 | 88.9 | 82 (82) | +6.9 | 안 | 안 | AE·단순 규칙 모두 없음 |
| ② | 2 | 49 | 121.0 | 98 (98) | +23.0 | 밖 | 밖 | 모두 없음 |
| ③ | 25 | 48 | 119.6 | 145 (125) | −5.4 | 안 | 밖 | 모두 없음 |

`window.SAMPLE6 = {"subset":"FD001","units":[4,2,25], "rule": …}` 로 data6.js에 넣었다.

## 설계안과 다르게 한 곳
1. 열 구성: 설계안 4-1절 컬럼 중 `ae_alarm`·`base_alarm`은 열로 두지 않고 첫 경보 cycle의 null 여부로 대신했다(1:1 assert). `rul_pred_dummy`·`ae_threshold`는 묶음 상수라 `META6`로 뺐다. 그 대신 `err`·`hit20`·`hit20_uncapped`를 미리 넣어 브라우저 계산과 반올림 어긋남을 없앴다. 그래서 15열이다.
2. ±20 판정을 브라우저가 아니라 스크립트에서 반올림 전 값으로 했다(조사 7절은 "브라우저에서 계산"). 결과는 같다.
3. 묶음 성적은 data6.js에 없다. CARDS6를 그대로 쓴다(설계안 4-1절과 같음, 중복 방지).

## 주의
- 샘플 3대 모두 두 경보가 없어 타임라인의 경보 삼각형은 자동 재생에서 보이지 않는다. 규칙을 결과 보고 바꾸지 않았다. 경보 표시를 자동 재생에 보여야 하면 규칙을 새로 정해야 한다(김팀장 결정).
- 샘플 ②③은 관측 49·48 cycle로 짧은 편이다(짧은 관측 기준 32 초과라 규칙상 포함).
- 기준 날짜: 없음(날짜 컬럼 없음). 입력 파일은 2026-12-09 저장본.
- 브라우저에서 띄워 본 적은 없다(index.html에 script 태그 추가는 김뚝딱 몫).

- 2026-12-10 수정: 엔진별 rul_pred·rul_pred_ridge·err·last_recon_error를 3·4자리로 자르지 않고 원값으로 저장(자른 값을 화면이 다시 반올림하면 csv와 끝자리 1 차이: 예측 6·Ridge 3·재구성 오차 24대). data6.js 지우고 재생성(87,938 bytes, 열·구조·행 순서 같음, 임계값·Dummy는 META6 그대로). csv 1·3자리 반올림 == data6 같은 자릿수 반올림 707대 assert 추가, 전부 통과. node toFixed 대조도 707대 불일치 0. test 재열람 0. [사실]
