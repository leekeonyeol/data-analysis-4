# 08 김샅샅 — cycle 정의·고장 기준 원문 확인 (2026-12-10, 김팀장이 보고 원문 요약 저장)

출처: Saxena, Goebel, Simon, Eklund 2008, NTRS 20090029214 원문 PDF
(https://ntrs.nasa.gov/api/citations/20090029214/downloads/20090029214.pdf),
data.nasa.gov CMAPSS 데이터셋 페이지 readme 문장(https://data.nasa.gov/dataset/cmapss-jet-engine-simulated-data).

## 1. cycle = 비행 1회 — 써도 됨, "이륙~착륙"은 빼기
- 원문 V절: "This allows us to take one measurement snapshot per flight to characterize the engine health during or right after that flight."
- 초록: "Output of the model was the time series (cycles) of sensed measurements..."
- Figure 5: 가로축 "Time (Cycles)", 캡션은 flight 단위로 서술.
- readme: "Each row is a snapshot of data taken during a single operational cycle" (flight라는 말은 없음).
- 주의: 논문 시나리오는 PHM08 대회 데이터 기준. FD001~004에서 1 cycle = 1 flight인 것은 같은 논문을 인용하므로 같은 방식으로 추정(readme로 직접 확인 안 됨).
- 화면 제안: "cycle = 비행 1회. 비행마다 측정 스냅숏 한 줄이 남는다." / content.js:5·85 "한 사이클 돌 때마다" → "비행 한 번마다".

## 2. "실속 여유가 15%, EGT 여유가 약 2% 줄면 0" (content.js:55) — 숫자 맞음, 절 번호 고칠 것
- 원문 V-D절: "...zero denotes a system whose stall margin has reduced by a specified limit." "For the challenge data this limit was set at 15% for HPC, LPC and fan stall margins and about 2% for the EGT margin."
- V-C절: "Stop when health H= 0 (this is our failure criterion)."
- 고칠 것: content.js:56 "Table 2·IV-D절" → "Table 2·V-D절".
- 확인 안 됨: 15%가 상대값인지 %포인트인지(원문에 없음) → "15%"라고만 쓴다.
- 확인 안 됨: 뒤 문장 "폭발·파손이 아니다. [사실]"은 원문에 없음(정의에서 추론) → 등급은 김파고 판단.
- 확인 안 됨: FD001~004에도 같은 기준인지(readme에 재기재 없음).
- 맞음: content.js:14 "운전 여유(실속·EGT 여유 중 최솟값)가 0이 되는 시점", content.js:76 "원 논문은 EGT를 T48로 적는다".

## 못 연 것
DASHlink(연결 거부), IEEE Xplore(구독), Academia.edu(403), readme 원본 zip(내려받지 않음).
