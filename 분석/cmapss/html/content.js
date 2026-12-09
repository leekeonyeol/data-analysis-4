// 장별 내용 (문장·숫자 출처: 분석/cmapss/report.md, README.md, 김샅샅 현장 지식 satsat_field.md)
// 구역 배열 하나를 탭·3D 클릭·투어·인트로 카메라 경로가 같이 쓴다. pos = 3D 목표 지점, cam = 목표에서 카메라까지.
window.ZONES = [
  { no: 1, name: "비행 중 엔진(시뮬레이션)", eng: "IN FLIGHT",
    desc: "엔진이 한 사이클 돌 때마다 스냅숏 한 줄이 남는다. 연속 측정이 아니다.",
    sensors: "sensor_1~21(표면 센서와 계산·명령값, 3장 참고) · 운전 조건 3개",
    columns: ["unit", "cycle", "op_setting_1~3", "sensor_1~21"],
    failure: "HPC 열화(네 묶음 모두), 팬 열화(FD003·004)",
    pos: [-40, 28, -150], cam: [70, 40, 120] },
  { no: 2, name: "엔진 상태 감시 센터", eng: "MONITORING CENTER",
    desc: "사이클 기록을 받아 센서 추세를 보고, AI가 남은 수명(RUL)을 예측하고 경보를 낸다.",
    sensors: "센서 추세 화면, AI 예측·경보",
    columns: ["sensor 추세", "op_setting_1~3", "RUL 예측·정답", "subset(FD 세트)"],
    failure: "예측 대상: 운전 여유(실속·EGT 여유 중 최솟값)가 0이 되는 시점",
    pos: [-150, 8, -30], cam: [-45, 45, 95] },
  { no: 3, name: "격납고(점검·장탈)", eng: "HANGAR",
    desc: "예측으로 점검 일정을 잡고, 보어스코프로 보고, 슬링·호이스트로 엔진을 내려 운반 스탠드에 싣는다.",
    sensors: "데이터 없음(예측값을 받아 행동)",
    columns: ["RUL 예측값(활용만)"],
    failure: "",
    pos: [-60, 8, -40], cam: [55, 55, 90] },
  { no: 4, name: "엔진 공장: 입고·분해", eng: "ENGINE SHOP · TEARDOWN",
    desc: "스탠드·트레일러로 들어온 엔진을 모듈 단위로 나눈다. 천장 크레인은 예시 배치다.",
    sensors: "데이터 없음",
    columns: ["데이터 없음"],
    failure: "",
    pos: [-15, 5, 75], cam: [-40, 50, 75] },
  { no: 5, name: "모듈 정비(팬·압축기·연소기·터빈)", eng: "MODULE REPAIR",
    desc: "모듈을 세척·검사·수리한다. HPC·팬 열화(블레이드 침식·팁 간극 증가·오염)의 실제 모습이 보이는 곳이다.",
    sensors: "데이터 없음",
    columns: ["데이터 없음"],
    failure: "HPC·팬 열화의 실제 모습(데이터 없음)",
    pos: [55, 5, 75], cam: [45, 50, 75] },
  { no: 6, name: "엔진 시험동(test cell)", eng: "TEST CELL",
    desc: "실내 시험동. 흡입부 → 시험부(천장 추력대에 엔진을 매닮) → 배기 augmenter. 시험동 자체 계측을 쓴다.",
    sensors: "시험동 계측(C-MAPSS 데이터 아님)",
    columns: ["데이터 없음"],
    failure: "",
    pos: [140, 8, 10], cam: [80, 50, 70] },
  { no: 7, name: "출고·재장착", eng: "RELEASE · REINSTALL",
    desc: "정비가 끝난 엔진은 운반 스탠드에 실려 계류장으로 나가고, 그곳에서 기체에 다시 단다.",
    sensors: "데이터 없음",
    columns: ["데이터 없음"],
    failure: "",
    pos: [-28, 4, -84], cam: [60, 45, 85] }
];

// 3장 모듈. 고장 정의(김팀장이 원문 PDF 대조, 07_html_sulsul_text.md 5절) (센서 이름 출처: satsat_field.md 센서 21개 표, 2차 학술 2건 일치, 원 논문 직접 대조 못 함)
window.MODULES = [
  { key: "전체", eng: "TURBOFAN", title: "터보팬 엔진 전체",
    desc: "고압 터빈이 고압 압축기를, 저압 터빈이 팬·저압 압축기를 돌린다(축 2개). 빨간 점 = 센서 자리, 탭을 누르면 이름이 보인다.",
    sensors: [],
    calc: ["sensor_10 epr", "sensor_12 phi", "sensor_13 NRf", "sensor_14 NRc", "sensor_15 BPR", "sensor_16 farB", "sensor_18 Nf_dmd", "sensor_19 PCNfR_dmd"],
    fail: "대상: 대형 상업용 터보팬(추력 약 90,000 lb급, data.gov)",
    margin: ["여유는 팬·저압·고압 압축기의 실속 여유와 배기가스 온도(EGT) 여유다. [사실]", "실속 여유가 15%, EGT 여유가 약 2% 줄면 0으로 본다. 폭발·파손이 아니다. [사실]",
      "여유 값은 데이터에 없다. 모델은 센서만 보고 이 시점을 맞힌다. [사실]", "출처: Saxena et al. 2008 (NASA NTRS 20090029214) Table 2·IV-D절"] },
  { key: "팬", eng: "FAN · BYPASS", title: "팬과 바이패스",
    desc: "팬이 빨아들인 공기 대부분은 바이패스 덕트로 돌아 나가고, 일부만 코어로 들어간다.",
    sensors: ["sensor_1 T2", "sensor_5 P2", "sensor_6 P15", "sensor_8 Nf"],
    fail: "팬 열화 — FD003·004(엔진별 구분 없음). sensor_1·5는 값이 변하지 않아 모델에서 뺐다." },
  { key: "저압 압축기", eng: "LPC", title: "저압 압축기(LPC)",
    desc: "팬 뒤에서 코어 공기를 먼저 누른다. 팬과 같은 저압 축으로 돈다.",
    sensors: ["sensor_2 T24"],
    fail: "C-MAPSS 고장 모드 없음 · 온도 단위 °R" },
  { key: "고압 압축기", eng: "HPC · 네 묶음 모두의 열화 모듈", title: "고압 압축기(HPC)",
    desc: "공기를 단계별로 눌러 압력·온도를 올린다. 고압 압축기(HPC) 출구 값이 연소기 앞 상태다.",
    sensors: ["sensor_3 T30", "sensor_7 P30", "sensor_11 Ps30", "sensor_9 Nc", "sensor_17 htBleed"],
    top: "센서 11은 모델이 cycle과 함께 가장 많이 본 센서다(5장). [사실]",
    fail: "HPC 열화 — 네 묶음 모두(시뮬레이션: 효율·유량 감소). htBleed 위치는 근거 약함." },
  { key: "연소기", eng: "COMBUSTOR", title: "연소기",
    desc: "압축된 공기에 연료를 넣어 태운다. 연공비 farB(sensor_16)는 표면 센서가 아니라 계산값이다.",
    sensors: [],
    calc: ["sensor_16 farB", "sensor_12 phi"],
    fail: "C-MAPSS 고장 모드 없음" },
  { key: "터빈", eng: "HPT · LPT · NOZZLE", title: "고압·저압 터빈과 노즐",
    desc: "뜨거운 가스가 터빈을 돌려 압축기와 팬을 구동한다. T50은 저압 터빈 출구 온도다(EGT라 부르지 않음). 원 논문은 EGT를 T48로 적는다. [사실]",
    sensors: ["sensor_4 T50", "sensor_20 W31", "sensor_21 W32"],
    top: "센서 4도 모델이 가장 많이 본 센서 중 하나다(5장). [사실]",
    fail: "C-MAPSS 고장 모드 없음 · 온도 단위 °R" }
];

// 4장 6단계 (문장 출처: report.md "HTML 장별 짧은 문장" 4장, 2장)
window.FLOW = [
  { t: "사이클 한 줄", zone: "① 비행 중 엔진", cols: "unit · cycle · op_setting_1~3 · sensor_1~21",
    s: "엔진이 한 사이클 돌 때마다 센서 21개와 운전 조건 3개가 한 줄로 남는다.", g: "사실" },
  { t: "감시 센터 수신", zone: "② 엔진 상태 감시 센터", cols: "같은 컬럼 + subset(FD001~004)",
    s: "데이터는 ① 비행 중 엔진에서 생기고, ② 엔진 상태 감시 센터에서 예측·경보로 바뀐다.", g: "사실" },
  { t: "상수 센서 빼기", zone: "② 감시 센터", cols: "sensor_1·5·18·19 제외",
    s: "값이 변하지 않는 센서 4개를 빼고 15~17개를 쓴다.", g: "사실" },
  { t: "운전 조건 맞추기", zone: "② 감시 센터", cols: "op_setting_1~3 → 조건 번호",
    s: "운전 조건(최대 6가지)에 따른 센서 값 차이는 조건별 평균으로 지운다.", g: "사실" },
  { t: "모델 입력 만들기", zone: "② 감시 센터", cols: "센서별 5·30 cycle 평균, 30 cycle 기울기, cycle",
    s: "모델 입력은 센서마다 최근 5·30 cycle 평균과 30 cycle 기울기, 그리고 누적 cycle이다.", g: "사실" },
  { t: "예측·경보", zone: "② 감시 센터 → ③ 격납고", cols: "rul_pred(0~125) · recon_error · alarm",
    s: "남은 수명 예측 모델(HGB)과 경보 모델(AE)이 결과를 낸다(5장). ③ 격납고부터는 이 예측을 받아 움직인다.", g: "사실" }
];

// 5장 카드 6장 (문장: report.md 5장, 07_html_sulsul_text.md 1-c·2-a·2-f / 숫자: 각 카드 src)
window.LEARN = [
  { tag: "STEP 01 · 엔진 나누기", title: "학습 567대로 만들고, test 707대로 채점",
    body: ["학습 엔진 567대로 남은 수명 예측 모델(HGB)을 묶음마다 하나씩 만들었다. [사실]", "확인용 142대는 세 번 읽었고, test 정답은 한 번 열었다. [사실]"],
    src: "README.md 해석 재료(fit 567 · val 142 · test 707) · report.md 1-3" },
  { tag: "STEP 02 · 정답 만들기", title: "125를 넘는 남은 수명은 125로",
    body: ["남은 수명 125를 넘는 구간은 \"125\"로 보고 가르쳤다. [사실]"],
    src: "README.md D6·G2 (그래프: 정의 그림, 수명 200 cycle 예)" },
  { tag: "STEP 03 · 남은 수명 모델", title: "cycle만이 아니라 센서도 본다",
    body: ["모델이 가장 많이 본 값은 누적 cycle과 센서 11·4번이다. 고장의 원인이라는 뜻은 아니다. [사실]",
      "센서를 넣은 모델은 cycle만 쓴 모델보다 오차(125 상한 RMSE)가 12.97~21.18 cycle 작았다. [추정]",
      "예를 들어 FD001은 27.83에서 13.35로 줄었다. 학습 데이터 안에서 검증한 값이다. [추정]"],
    src: "model/k6_sensor_group.csv · model/k_fitcv_results.csv, README K2" },
  { tag: "STEP 04 · 경보 모델", title: "건강한 30 cycle만 배운 AE",
    body: ["경보 모델(AE)은 엔진마다 처음 30 cycle의 건강한 패턴만 배우고, 그 패턴에서 벗어난 정도가 3 cycle 연속 기준을 넘으면 경보를 낸다. [사실]"],
    src: "그래프: sim/web/degradation_table.json FD001 전형 엔진(설명용 예시, 모델 예측)" },
  { tag: "STEP 05 · 비교 규칙", title: "비교용 단순 규칙(IQR)",
    body: ["처음 30 cycle의 정상 범위를 기준으로 잡는다. [사실]", "범위 밖 센서가 3개 이상인 상태가 3 cycle 연속이면 경보다. [사실]", "6장에서 AE 경보와 나란히 비교한다. [사실]"],
    src: "README.md V6·M10 (그래프: 규칙 그림, 값은 설명용 예시)" },
  { tag: "STEP 06 · 세 번 확인", title: "HGB가 Ridge보다 오차가 작다",
    body: ["HGB는 단순 선형 모델(Ridge)보다 오차가 작았다. 학습 데이터 안 검증, 확인용 엔진, test에서 모두 같은 방향이었다. [확인됨]",
      "test 오차(FD001 11.67)가 확인용(13.83)보다 작다. 평가 시점 분포 차이일 수 있다. [해석 보류]",
      "확인용은 정답 125 초과 행이 14~42%였고, test는 11~27%였다. [해석 보류]",
      "정답 125 초과 엔진을 125로 채점한 효과도 섞여 있다. 둘 중 무엇 때문인지는 가르지 못했다. [해석 보류]"],
    src: "FD001 RMSE: model/k_fitcv_boot.csv · model/final_rul_val.csv(시드 42) · eval/eval_rul.csv, 125 상한 기준 · model/k5_rul_band.csv · eval/eval_output.txt \"val vs test\"" }
];
// 5장 카드 3 그래프: cycle만 vs 센서 추가 RMSE (README "HTML 비판 반영(김파고 몫)" 2번, model/k_fitcv_results.csv, 학습 데이터 교차검증)
window.K2 = [["FD001", 27.83, 13.35], ["FD002", 28.90, 15.93], ["FD003", 34.19, 13.02], ["FD004", 35.45, 14.55]];

// 6장 서브셋 카드 (eval/eval_rul.csv 소수 둘째 자리 반올림, eval/review_hit.csv). FD002·004(test 507대)를 앞에. Dummy: README "HTML 비판 반영(김파고 몫)" 3번 표. 구간 상한 FD001 13.54·FD003 14.88(report.md·README와 같음)
window.CARDS6 = [
  { s: "FD002", rmse: "13.45", ci: "11.98~14.78", unc: "25.88", ridge: "17.06", dummy: "44.96 (0.7배 31.47)", hit: "218/259", v: "통과" },
  { s: "FD004", rmse: "14.18", ci: "12.41~16.00", unc: "26.26", ridge: "20.81", dummy: "45.55 (0.7배 31.88)", hit: "210/248", v: "통과" },
  { s: "FD001", rmse: "11.67", ci: "9.84~13.54", unc: "13.09", ridge: "16.98", dummy: "41.83 (0.7배 29.28)", hit: "89/100", v: "통과" },
  { s: "FD003", rmse: "12.42", ci: "9.82~14.88", unc: "14.11", ridge: "17.98", dummy: "43.64 (0.7배 30.55)", hit: "91/100", v: "통과" }
];

// 7장 서브셋 설명 (README.md 서브셋 요약, 수명 중앙값: model/sim_handoff 정의)
window.SUBDESC = {
  FD001: "FD001 · 운전 조건 1개 · HPC 열화",
  FD002: "FD002 · 운전 조건 6개 · HPC 열화",
  FD003: "FD003 · 운전 조건 1개 · HPC·팬 열화(엔진별 구분 없음)",
  FD004: "FD004 · 운전 조건 6개 · HPC·팬 열화(엔진별 구분 없음)"
};

// 7장 주황 주석 예시: 진행도 70%의 예측 - 전형 수명 (eval/report_b1_progress.csv diff 열, 소수 첫째 자리)
window.B1_70 = { FD001: "+7.9", FD002: "+5.1", FD003: "+16.1", FD004: "+30.4" };
