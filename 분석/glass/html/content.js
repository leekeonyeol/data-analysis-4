// 화면 문장·이름. 문장은 html_plan/08_김술술_화면문구.md 바탕에 13(고도화)·15(비판 반영)·16(처음 보는 사람 점검 반영) 문구를 넣은 것이다(03 결정 17 반영).
// 숫자는 여기 직접 쓰지 않는다 — {G_META.rows}처럼 glass_data.js 경로를 적으면 app.js fill()이 값을 넣는다.
//   {경로}      값 그대로(1,000 이상 정수는 쉼표)      {경로|2}  소수 둘째 자리 고정      {경로|j}  배열을 "·"로 이음
//   {V.이름}    glass_data.js 값으로 app.js가 계산한 값(분 환산 등. app.js 맨 위 V 참고)
//   {i:확인됨}  등급 낱말 + 정보 아이콘(장마다 처음 나온 곳에만 쓴다)
(function () {
  function R(i, d) { d = d ? "|" + d : ""; return "{G_INPUTS." + i + ".fit_min" + d + "}~{G_INPUTS." + i + ".fit_max" + d + "}"; }  // 학습 구간 최소~최대
  var N = "{G_META.n_inputs}", NP = "{G_META.n_points}", NF = "{G_META.n_features}";

  window.C = {
    site: "가상의 디스플레이 유리 기판 공장", siteShort: "가상의 유리 기판 공장",
    names: ["인트로", "현장", "성형 설비", "데이터 흐름", "AI 학습", "예측 결과", "직접 해보기"],
    h1: ["{G_META.h_sec}초 뒤를 예측했지만", "직전 값이 더 정확했다"],
    sub1: "AI 예측은 직전 값 유지(지금 값을 {G_META.h_sec}초 뒤 값으로 씀)와 견줬다. 가장 단순한 예측이라, AI는 적어도 이보다 나아야 쓸모가 있다.",
    h2: {
      2: "원료가 판이 되는 {G_ZONES.length}구역, 측정은 성형 바로 아래", 3: "녹은 유리는 홈통을 넘쳐 한 장의 판이 된다",
      4: "기록 " + N + "칸마다 지난 60초·300초 평균을 더해 " + NF + "개가 된다", 5: "앞 {V.fitMin}분으로 배우고, 뒤 {V.testMin}분으로 시험했다",
      6: "AI 모델은 {G_META.n_eval_test}곳 모두 직전 값보다 오차가 컸다", 7: "학습 끝을 {G_TRY7.summary.cut_test.T_range_min.0}~{G_TRY7.summary.cut_test.T_range_min.1}분 중 어디로 옮겨도 20분 안에 못 본 값이 나왔다"
    },
    facts: [
      "원료가 녹고, 기포가 빠지고, 섞인 뒤 긴 통을 넘쳐 판이 된다. 판 바로 아래(설명용 배치)에서 " + NP + "곳을 1초마다 잰다. 단, 이 값(mm)은 유리가 아닌 다른 제조 공정의 공개 데이터다.",
      "AI(인공지능)가 앞 {V.fitMin}분의 입력 " + N + "가지(원료 성질·공정 값·온도)로 {G_META.h_sec}초 뒤 측정값을 예측했다.",
      "같은 날 뒤 {V.testMin}분, " + NP + "곳 중 빈 값이 적은 {G_META.n_eval_test}곳 모두 직전 값 유지보다 오차가 컸다고 {i:확인됐다}. 대표 지점 0의 평균 오차는 AI {G_PRED6.p0.hgb|3}mm, 직전 값 유지 {G_PRED6.p0.persist|3}mm로 {i:추정된다}."
    ],
    src1: "출처: 공개 데이터 사이트 Kaggle의 Liveline 다단 연속 공정 데이터(liveline.csv) · 시험 채점 결과(eval/test_summary_run2.csv) · 유리 공정 데이터 아님 · 공장은 적용 예시",
    gradeBtn: "등급 뜻 보기",
    grade: {
      "확인": "기준을 정한 데이터와 다른 데이터에서도 같은 방향이 나왔다는 뜻입니다.",
      "추정": "결과를 보기 전에 정한 조건을 같은 데이터로 잰 값이라는 뜻입니다.",
      "해석 보류": "표본이 부족하거나, 결과를 보고 고른 조건을 다시 재지 않았다는 뜻입니다."
    },
    tag: {
      3: "설명용 예시: 투입 3계통 갈래·유리 색(온도 실측 아님)·측정 지점 배치",
      4: "설명용 예시: 센서 모양·위치(원래 데이터에 설비 위치 없음) · 수집함·서버 모양",
      5: "개념 시각화: 실제 모델 내부 구조가 아님",
      6: "설명용 예시: 지점 배치 · 유리 두께 아님",
      7: "설명용 예시(모델 예측) · HGB 지점 0"
    },
    tag5: { 3: "실제 값: test 처음 2분, 10초 평균", 4: "실제 값: 지점 0 test 평균 오차(mm)" },   // 5장 3D 칸 꼬리: 04·05 단계만 실제 값(나머지는 tag[5])

    // ---------- 2장 구역(탭·3D 클릭·이름표가 같이 쓰는 배열. G_ZONES와 같은 순서). pos = 카메라 목표점(12 고도화지침 2-2. 거리·각도·투명 건물은 scene.js ZV, 인트로 경로는 scene.js introPath) ----------
    zones: [
      { tab: "원료 투입", pos: [-85, 12, -33], h3: "원료 가루를 정한 양만큼 넣는다", band: "기록 {G_ZONES.0.col_ranges.0.0}~{G_ZONES.0.col_ranges.0.1}번 · {G_ZONES.0.n_cols}칸 중 모델 입력 {G_ZONES.0.n_model_inputs}개",
        desc: "저장 통의 원료 가루를 투입 장치가 용해로로 보낸다. 데이터의 기계 1~3호를 투입 세 갈래로 놓은 것은 설명용 예시다. 기계마다 원료 성질 4칸과 공정 값 8칸이 있다.",
        more: "{V.nConst}칸은 학습 구간에서 값이 하나뿐이라 뺐다(1호 원료 성질 1·2·4). 원래 칸 이름: Machine1~3." },
      { tab: "용해로", pos: [-39, 47.3, -31], h3: "가루가 녹아 유리가 된다", band: "기록 {G_ZONES.1.col_ranges.0.0}번 · 온도 {G_ZONES.1.n_cols}칸",
        desc: "버너와 바닥 전극이 탱크를 데워 원료를 녹인다. 이 데이터의 온도 1칸을 이 구역에 짝지었다(설명용 예시). 원본에 단위가 없어 °C로 읽지 않는다." },
      { tab: "청징조", pos: [-19, 47.3, -31], h3: "백금 관에서 기포가 빠진다", band: "기록 {G_ZONES.2.col_ranges.0.0}번 · 온도 {G_ZONES.2.n_cols}칸",
        desc: "청징은 녹은 유리에서 기포를 빼 맑게 하는 일이다. 가로로 누운 백금 관에 전기를 흘려 데운다. 온도 1칸을 짝지었고, 단위는 없다." },
      { tab: "교반조", pos: [-6, 48.3, -31], h3: "날개가 돌며 고르게 섞는다", band: "기록 {G_ZONES.3.col_ranges.0.0}번 · 온도 {G_ZONES.3.n_cols}칸",
        desc: "교반은 젓는다는 뜻이다. 세로 통 안의 날개가 천천히 돌며 줄무늬를 없앤다. 유리는 위에서 아래로 지나간다." },
      { tab: "성형부", pos: [15, 40.56, -32], h3: "넘친 유리가 한 장의 판이 된다", band: "대응하는 기록 칸 없음",
        desc: "녹은 유리가 긴 홈통(위가 트인 통)을 채우고 양쪽으로 넘친다. 두 줄기가 쐐기 양면을 타고 내려와 아래 끝에서 합쳐진다. 이 구역의 기록은 데이터에 없다.",
        more: "이 방식을 퓨전(넘침 성형)이라 부른다. 판 바깥면이 설비에 닿지 않는다." },
      { tab: "성형 직후 측정", pos: [15, 30.16, -32], h3: "판이 생기자마자 " + NP + "곳을 잰다", band: "기록 {G_ZONES.5.col_ranges.0.0}~{G_ZONES.5.col_ranges.0.1}번 · 측정값 " + NP + " + 목표값 " + NP,
        desc: "막 생긴 판(리본)을 가로지르는 스캐너 바가 값을 읽는다. 원래 데이터는 1단 출력 " + NP + "개(mm)다. 무엇을 잰 값인지 적혀 있지 않아 두께라고 단정하지 않는다.",
        more: NP + "곳 중 {G_META.n_eligible}곳이 예측 대상이다. {G_PRED6.excluded_points.length}곳은 측정 누락이 많아 뺐다. 목표값(setpoint)은 공정이 맞추려는 값이다. 지점 배치는 설명용 예시다." },
      { tab: "서냉·절단", out: "범위 밖", pos: [15, 10, -18], h3: "식히고 자르는 곳은 분석 밖이다", band: "기록 {G_ZONES.6.col_ranges.0.0}~{G_ZONES.6.col_ranges.1.1}번 · {G_ZONES.6.n_cols}칸 · 이번 분석 범위 밖",
        desc: "서냉은 판을 천천히 식히는 일이다. 판은 타워 안을 내려가며 식고, 아래에서 잘린다. 이 구역의 기록 {G_ZONES.6.n_cols}칸은 이번 분석에 쓰지 않았다." }
    ],
    zoneSrc: "적용 예시 현장(데이터 출처: Liveline 다단 연속 공정, Kaggle) · 구역↔칸: glass/README 전제 표",
    lead2: ["기판은 디스플레이 화면에 쓰는 얇은 유리 판이다.", "성형은 녹은 유리로 판을 만드는 일이다.", "칸은 1초마다 남는 기록 한 줄 속 값 하나다."],
    // 전체 보기 카드(html_plan/13_김술술_고도화문구.md 1절)
    zoneAll: { eye: "전체", h3: "입력은 투입·온도, 정답은 성형 직후 측정", band: "기록 1~{G_META.data_cols}번 · {G_META.data_cols}칸 중 모델 입력 {G_META.n_inputs}개",
      desc: "원료는 녹고, 기포가 빠지고, 섞인 뒤 성형부에서 판이 된다. AI 입력은 투입·온도 기록 {G_META.n_inputs}개, 정답은 판을 잰 {G_META.n_points}곳의 값이다. 구역과 기록 칸, 측정 자리를 짝지은 것은 설명용 짝짓기다. 성형부는 기록 칸이 없고, 서냉·절단 {G_ZONES.6.n_cols}칸은 분석 밖이다.",
      more: "건물 벽 습도·온도({G_ENV.col_ranges.0.0}~{G_ENV.col_ranges.0.1}번)는 주 모델에서 뺐다. 측정 자리는 성형 바로 아래로 그렸지만, 실제 자리는 원본에 없다." },
    help2: "구역을 누르면 건물 안이 보입니다. 끌어서 돌리고 +·−로 키웁니다.",
    envLbl: "건물 벽 습도·온도({G_ENV.col_ranges.0.0}~{G_ENV.col_ranges.0.1}번) · 주 모델에서 뺌",

    // ---------- 3장 노드. io = 입력 / 작동 과정 / 출력 ----------
    nodes3: [
      { id: "00", key: "all", name: "전체", title: "원료가 네 번 바뀌어 판으로", core: "원료 가루가 녹고, 기포가 빠지고, 섞인 뒤 판이 된다. 기록이 남는 곳은 투입·온도 3곳·성형 직후 측정이다. 마지막 성형부에서 유리가 홈통(위가 트인 긴 통)을 넘쳐 판이 된다.",
        io: ["원료 가루 세 갈래", "녹이기→맑히기→섞기", "판 리본 한 장"],
        more: ["리본은 성형부에서 막 나와 아래로 이어지는 얇은 판이다. 서냉·절단은 분석 범위 밖이라 흐리게 그렸다. 세 갈래 투입과 유리 색은 설명용 예시다."] },
      { id: "01", key: "feed", name: "원료 투입", title: "세 갈래 원료가 한 입구로", core: "투입 장치가 원료를 정한 양만큼 용해로에 넣는다. 데이터의 기계 3대를 투입 세 갈래로 그렸다(설명용 예시).",
        io: ["저장 통의 원료 가루", "모터로 정한 양씩 투입", "용해로로 가는 원료"],
        more: ["기록 {G_NODES3.0.n_cols}칸 = 기계마다 원료 성질 4 + 공정 값 8. 칸 이름에서 짐작한 이름이며 원본에 정의는 없다. 아래는 학습 구간(앞 {V.fitMin}분)의 범위다(단위 미상).",
          "투입량(FeederParameter): 1호 " + R(6) + " · 2호 " + R(18) + " · 3호 " + R(30),
          "모터 회전수(MotorRPM): 1호 " + R(10) + " · 2호 " + R(22) + " · 3호 " + R(34, 2)] },
      { id: "02", key: "melt", name: "용해로", title: "가루가 녹아 유리가 된다", core: "버너와 바닥 전극이 탱크를 데워 원료를 녹인다. 온도 1칸을 이 구역에 짝지었다(설명용 예시).",
        io: ["원료 가루", "버너·전극으로 가열", "기포 섞인 녹은 유리"],
        more: ["온도1 칸({G_INPUTS.38.no}번)의 학습 구간 범위는 " + R(38) + "다. 원본에 단위가 없어 °C로 읽지 않는다. 온도 3칸을 세 설비에 하나씩 둔 것은 순서대로 놓은 배치다."] },
      { id: "03", key: "fine", name: "청징조", title: "백금 관에서 기포가 빠진다", core: "가로로 누운 백금 관에 전기를 흘려 데운다. 녹은 유리 속 기포가 떠올라 빠져나간다.",
        io: ["기포 섞인 녹은 유리", "관을 데워 기포 빼기", "기포 빠진 유리"],
        more: ["청징 = 맑게 한다는 뜻이다. 온도2 칸({G_INPUTS.39.no}번)의 학습 구간 범위는 " + R(39) + "다(단위 미상)."] },
      { id: "04", key: "stir", name: "교반조", title: "날개가 돌며 고르게 섞는다", core: "세로 통 안의 축과 날개가 돌아 줄무늬를 없앤다. 유리는 위에서 아래로 지나간다.",
        io: ["기포 빠진 유리", "날개를 돌려 섞기", "고르게 섞인 유리"],
        more: ["교반 = 젓는다는 뜻이다. 온도3 칸({G_INPUTS.40.no}번)의 학습 구간 범위는 " + R(40, 2) + "다(단위 미상). 화면의 회전 속도는 공개 특허를 참고한 그림이다."] },
      { id: "05", key: "form", name: "성형부", title: "넘친 두 줄기가 한 장으로", core: "유리가 긴 홈통을 채우고 양쪽 둑을 넘는다. 두 줄기가 쐐기 양면을 타고 내려와 아래 끝에서 판 한 장이 된다.",
        io: ["고르게 섞인 유리", "넘쳐 흘러 합쳐짐", "판 리본 한 장"],
        more: ["이 방식을 퓨전(넘침 성형)이라 한다. 판 바깥면이 설비에 닿지 않는다. 가장자리 롤이 폭을 잡고 아래 롤이 끌어내린다. 크기·비율은 눈으로 보기 위한 근사이며 실제 사양이 아니다. 이 구역 값은 데이터에 없다."] },
      { id: "06", key: "meas", name: "직후 측정", title: "바 하나가 " + NP + "곳을 읽는다", core: "판이 생긴 바로 아래에서 폭을 가로질러 잰다. " + NP + "곳 중 {G_META.n_eligible}곳이 예측 대상이다. 목표값이 지점마다 {V.spMin}~{V.spMax}mm라, 값 크기가 유리 판과 맞지 않는다.",
        io: ["막 생긴 판 리본", "폭을 가로질러 읽기", NP + "곳 측정값(mm)"],
        more: ["원래 데이터는 1단 출력 " + NP + "개(mm)다. 무엇을 잰 값인지 적혀 있지 않아 두께라고 단정하지 않는다.",
          "점 색: 빨강 = 대표 지점 0, 흰색 = 예측 대상, 회색 × = 누락이 많아 제외({G_PRED6.excluded_points|j}).",
          "0.001mm 이하 값은 측정 누락으로 보았다.",
          "지점 0의 목표값(setpoint)은 {G_POINTS.0.setpoint}mm, 학습 구간 측정값 가운데값은 {G_POINTS.0.fit_median}mm다.",
          "목표값은 공정이 맞추려는 값이다. 지점 배치는 설명용 예시다."] }
    ],
    tail3: ["범위 밖: 서냉·절단", "→ 4장으로 값 " + N + "개"],
    tail3tip: "판을 식히고 자르는 구간입니다. 이번 분석에 쓰지 않았습니다.",
    help3: "노드나 설비를 누르면 그 설비로 다가갑니다. 끌어서 돌려 보세요.",
    src3: "출처: 공개 특허(01_김샅샅_현장확인.md) · prep/prep_log.txt · prep/input_columns.csv",
    lbl3: { feed: "투입 1·2·3", meas: "성형 직후 측정 지점 " + NP + "곳(원래 데이터: 1단 출력 " + NP + "개, mm)", cool: "분석 범위 밖" },
    btn3: ["분해", "조립", "흐름 멈춤", "흐름 재생"],

    // ---------- 4장: 수집(왼쪽 꼬리) + 01~08(G_FLOW4 순서). ba = 전→후 판 한 줄 ----------
    flow4: [
      { tab: "원본 복사", title: "원본은 고치지 않는다", core: "받은 파일을 그대로 복사하고, 두 파일이 같은지 지문 값으로 대조했다.", io: ["원본 csv", "그대로 복사·지문 대조", "작업용 사본"], next: "02 점검",
        ba: "{G_FLOW4.0.before.0}행 × {G_FLOW4.0.before.1}열 → {G_FLOW4.0.after.0}행 × {G_FLOW4.0.after.1}열",
        more: ["지문 값(SHA-256)은 내용이 한 글자만 달라도 바뀌는 값이다. 원본과 사본의 지문이 같았다. 1행이 1초이고, 기간은 {G_META.start}~{V.endTime}({V.spanTxt})이다."] },
      { tab: "점검", title: "빈칸·중복 없이 1초 간격", core: "빈칸, 숫자 아닌 글자, 중복 행, 시간 간격을 확인했다. 고친 값은 없다.", io: ["작업용 사본", "빈칸·중복·간격 확인", "점검 기록"], next: "03 시간 나누기",
        ba: "변화 없음({G_FLOW4.1.after.0}행 × {G_FLOW4.1.after.1}열)",
        more: ["빈칸 0, 중복 0. 시간 간격은 1초 {G_META.gap_sec.1}번, 0초 {G_META.gap_sec.0}번, 2초 {G_META.gap_sec.2}번이다."] },
      { tab: "시간 나누기", title: "시간 순서대로 나눈다", core: "앞에서부터 60%·20%·20%로 잘라 학습·확인·시험 구간을 정했다. 행을 섞지 않았다.", io: ["{G_META.rows}행", "앞 60·20·20%로 자름", "구간 표시 칸"], next: "04 입력 고르기",
        ba: "행 그대로 · 학습(fit) {G_SPLIT.rows.fit} / 확인(val) {G_SPLIT.rows.val} / 시험(test) {G_SPLIT.rows.test}행",
        more: ["fit은 모델이 배우는 구간, val은 고른 설정을 확인하는 구간이다. test는 마지막에 예측을 실제 값과 견주는 채점 구간이다. 목표값이 0인 행 {V.spZero}개는 지우지 않고 표시만 했다."] },
      { tab: "입력 고르기", title: "값이 하나뿐인 {V.nConst}칸을 뺀다", core: "학습 구간에서 값이 한 번도 바뀌지 않은 칸은 입력에서 뺐다.", io: ["공정 기록 {G_FLOW4.3.before_cols}칸", "값 하나뿐인 칸 제외", "입력 후보 {G_FLOW4.3.after_cols}개"], next: "05 누락·지점",
        ba: "{G_FLOW4.3.before_cols}열 → {G_FLOW4.3.after_cols}열", more: ["뺀 칸은 1호 기계의 원료 성질 1·2·4다."] },
      { tab: "누락·지점", title: "{G_FLOW4.4.before_cols}곳 중 {G_FLOW4.4.after_cols}곳을 예측한다", core: "0.001mm 이하 값은 측정 누락으로 보고 빈칸으로 바꿨다. 누락 20% 이하 등 세 조건을 넘은 {G_FLOW4.4.after_cols}곳만 남겼다.",
        io: ["측정 {G_FLOW4.4.before_cols}곳(학습 구간)", "누락→빈칸, 지점 고르기", "예측 대상 {G_FLOW4.4.after_cols}곳"], next: "06 저장·잠금", ba: "{G_FLOW4.4.before_cols}곳 → {G_FLOW4.4.after_cols}곳",
        more: ["학습 구간에서 빈칸으로 바꾼 칸은 {V.missCells}칸이고, 지점 0은 {G_POINTS.0.missing_cells}칸이다. 남은 곳은 {V.eligList}번이다. 대표 지점 0은 성능을 보고 고른 것이 아니다."] },
      { tab: "저장·잠금", title: "시험 정답은 잠가 둔다", core: "시험 구간의 정답은 따로 잠근 파일에 두었다. 모델을 다 만든 뒤 마지막에만 열었다.", io: ["앞 단계 결과", "시험 정답 따로 보관", "파일 3개"], next: "07 정답 만들기",
        ba: "{G_META.cols}열 → {V.f6.0.1}열 / {V.f6.1.1}열 / {V.f6.2.1}열",
        more: ["fitval_prep {V.f6.0.0}행 × {V.f6.0.1}열, test_inputs {V.f6.1.0}행 × {V.f6.1.1}열, test_labels_locked {V.f6.2.0}행 × {V.f6.2.1}열."] },
      { tab: "정답 만들기", title: "정답은 {G_META.h_sec}초 뒤 측정값", core: "지금 기록을 보고 {G_META.h_sec}초 뒤 측정값을 맞히도록 정답을 붙였다. 습도·주변 온도는 주 모델에서 뺐다.",
        io: ["입력 후보 {G_FLOW4.6.before_cols}개", "2칸 빼고 정답 붙이기", "입력 {G_FLOW4.6.after_cols}개 + 정답"], next: "08 과거 평균",
        ba: "{G_FLOW4.6.before_cols}열 → {G_FLOW4.6.after_cols}열 · 지점 0 정답 {G_LEARN5.supervised.train_rows_fit.0}행(학습 구간 {G_SPLIT.rows.fit}행 중)",
        more: ["측정 누락 앞뒤 5초는 정답에서 뺐다. events_r1.csv(정상 행·확인 구간 표시)는 prep/review_checks.py가 만들었다."] },
      { tab: "과거 평균", title: "과거 평균을 더해 " + NF + "개", core: "입력마다 지금 값, 지난 60초 평균, 지난 300초 평균을 만든다. 미래 값은 쓰지 않는다.",
        io: ["입력 {G_FLOW4.7.before_cols}개", "지금 값 + 과거 평균 2개", "모델 입력 {G_FLOW4.7.after_cols}개"], next: "5장 학습", ba: "{G_FLOW4.7.before_cols}열 → {G_FLOW4.7.after_cols}열",
        more: ["모델이 받는 값 하나하나를 피처라고 부른다.", "예: 온도1 칸의 학습 구간 범위(단위 미상)",
          "지금 값 {G_FLOW4.7.example.fit_min_max.cur.0}~{G_FLOW4.7.example.fit_min_max.cur.1} → 60초 평균 {G_FLOW4.7.example.fit_min_max.m60.0}~{G_FLOW4.7.example.fit_min_max.m60.1} → 300초 평균 {G_FLOW4.7.example.fit_min_max.m300.0|2}~{G_FLOW4.7.example.fit_min_max.m300.1|2}",
          "평균을 길게 낼수록 폭이 좁아진다."] }
    ],
    io4: ["입력 데이터", "처리 과정", "출력 데이터"],
    tail4: ["← 3장 설비에서", "→ 5장 학습으로 " + NF + "개"],
    help4: "단계를 누르면 처리 전·후가 나란히 보입니다. 센서를 누르면 그 칸의 범위가 나옵니다.",
    more4: "{n}칸 중 앞 4칸만 보입니다.", ba4: "크기 변화: ", code4: "처리한 코드: ",
    no3d: "3D 화면을 불러오지 못했습니다. 3D 그림은 인터넷에 연결해야 받아 옵니다. 글과 탭·버튼은 그대로 쓸 수 있습니다.",
    strip4: "칸 = 기록 속 값 하나 · 밝은 칸 = 이 단계에서 쓰는 칸 · 숫자 = 학습 구간 최소~최대",
    src4: "출처: make_csv.py, prep/preprocess.py(prep_log.txt), model/common.py",
    // 센서 이름(08 문서 "센서 라벨"). 번호는 G_ZONES·G_ENV에서 app.js가 붙인다
    // 고도화(12 지침 4-2): 원료 성질 기록 단말(prop)과 공정 값 계기 상자(feed)를 나눴다. sensBtn4 = 패널 단추에 쓰는 짧은 이름
    sensors4: { env: "건물 벽 습도·온도", prop: "원료 성질(검사 기록, 기록 시각 미상)", feed: "기계 1~3호 공정 값", t1: "온도 1", t2: "온도 2", t3: "온도 3", scan: "1단 출력 " + NP + "곳", out: "이번 분석 밖" },
    sensBtn4: { prop: "원료 성질" },
    sensNote: { env: "주 모델에서 뺌", prop: "단위 미상", feed: "단위 미상", t1: "단위 미상", t2: "단위 미상", t3: "단위 미상", scan: "mm", out: "" },

    // 4장 고도화 문구(12 지침 4절). hub4 = 수집함·서버 이름표, x4 = 멈춤 표시, ans4 = 정답 쪽 길 이름표, end4 = 끝 문
    hub4: ["현장 수집함(설명용 예시)", "기록 서버 — 1초에 한 줄, {G_META.data_cols}칸"], x4: "× 주 모델에서 뺌", ans4: ["정답 쪽: {G_FLOW4.4.before_cols}곳→{G_FLOW4.4.after_cols}곳", "{G_META.h_sec}초 뒤 정답"], end4: "예측(6장)",
    // 설비를 눌렀을 때 패널(12 지침 4-4 표). parts·data·job = 지침 문구, 뒤에 S가 붙은 것 = 3칸에 넣으려고 줄인 글(16자 이하)
    equip4: { io: ["주요 부품", "측정 데이터", "하는 일"],
      feed: { title: "공정 값 {V.nProc}칸, 설명용 짝짓기", name: "투입기 3대 + 호퍼", parts: "호퍼, 스크루 투입기, 구동부, 투입구", partsS: "호퍼, 스크루 투입기 등", data: "기계 1~3호 공정 값(이름에서 짐작한 뜻, 단위 미상). MotorAmperage·MotorRPM 칸이 들어 있다. 원료 성질 칸은 옆 기록 단말에 따로 보인다.", dataS: "공정 값(원료 성질 따로)", job: "원료를 정한 양만큼 용해로에 넣는다", jobS: "정한 양만큼 넣는다", sen: "feed" },
      melt: { title: "기록은 온도 1칸, 단위 없음", name: "용해로", parts: "내화벽돌 탱크, 아치 천장, 버너, 바닥 전극, 버팀 철골", partsS: "내화벽돌 탱크, 버너 등", data: "Combiner 온도1({G_ZONES.1.col_ranges.0.0}번, 설명용 배치, 단위 미상)", dataS: "온도 1(단위 미상)", job: "원료를 녹인다", sen: "t1" },
      fine: { title: "온도 2 한 칸만 기록된다", name: "청징관", parts: "백금 관, 가스 빼는 구멍, 플랜지", partsS: "백금 관, 플랜지 등", data: "Combiner 온도2({G_ZONES.2.col_ranges.0.0}번, 단위 미상)", dataS: "온도 2(단위 미상)", job: "기포를 뺀다", sen: "t2" },
      stir: { title: "남는 값은 온도 3 한 칸", name: "교반조", parts: "백금 통, 교반 날개, 구동부", partsS: "백금 통, 교반 날개 등", data: "Combiner 온도3({G_ZONES.3.col_ranges.0.0}번, 단위 미상)", dataS: "온도 3(단위 미상)", job: "섞어서 고르게 한다", sen: "t3" },
      form: { title: "{G_ZONES.length}구역 중 유일하게 기록 없음", name: "성형부", parts: "아이소파이프, 머플, 엣지 디렉터, 엣지·당김 롤", partsS: "아이소파이프, 머플 등", data: "이 구역 기록은 데이터에 없음", dataS: "없음", job: "넘친 유리를 판으로 만든다" },
      meas: { title: "정답 값을 이 자리에 짝지었다", name: "스캐너 바", parts: "측정 머리 {G_META.n_points}개, 바 몸체", partsS: "측정 머리 {G_META.n_points}개, 바 몸체", data: "1단 출력 {G_META.n_points}곳 Actual·Setpoint(mm, 정답 쪽, {G_ZONES.5.col_ranges.0.0}~{G_ZONES.5.col_ranges.0.1}번)", dataS: "1단 출력 {G_META.n_points}곳(mm)", job: "판 값을 {G_META.n_points}곳에서 읽는다", sen: "scan" },
      env: { title: "주 모델 입력에서 뺐다", name: "환경 센서", parts: "상자 1개", partsS: "상자 1개", data: "{G_ENV.col_ranges.0.0}~{G_ENV.col_ranges.0.1}번(주 모델에서 뺌)", dataS: "{G_ENV.col_ranges.0.0}~{G_ENV.col_ranges.0.1}번(주 모델에서 뺌)", job: "건물 안 습도·온도", sen: "env" },
      hub: { title: "기록 {G_META.rows}행이 쌓인 곳", name: "현장 수집함·서버", parts: "함, 랙", partsS: "함, 랙", data: "{G_META.data_cols}칸 한 줄(liveline.csv)", dataS: "{G_META.data_cols}칸 한 줄", job: "1초마다 한 줄씩 모은다" } },
    help4e: "설비를 누르면 부품과 측정 데이터가 나옵니다.",

    // ---------- 5장 ----------
    learn5: [
      { tab: "입력", title: "지점마다 " + NF + "개 값을 받는다", core: "공정 기록 " + N + "개를 지금 값과 과거 평균 2개로 늘린 " + NF + "개다. 직전 측정값은 일부러 입력에서 뺐다.",
        io: ["공정 기록 " + N + "개", "지금·60초·300초 평균", "입력 " + NF + "개"], more: ["측정 전에 공정 값만으로 미리 아는 예측이 목표였다.", "측정기가 없거나 늦는 상황을 가정했고, 그 상황은 이 데이터로 검증하지 않았다.", "직전 측정값을 넣은 판도 확인 구간(val) {G_META.n_eligible}곳 모두 직전 값 유지보다 오차가 컸다고 추정된다.", "4장 08 단계와 같은 값이다."] },
      { tab: "데이터 나누기", title: "세 구간은 겹치지 않는다", core: "시간 순서대로 학습(fit)·확인(val)·시험(test) 구간을 둔다. 구간 경계 {V.purgeMin}분씩은 평가에서 뺐다.",
        io: ["{G_META.rows}행(1초씩)", "시간 순서로 자르기", "fit·val·test"],
        more: ["fit {G_SPLIT.rows.fit}행(약 {V.fitMin}분), val 평가 {G_SPLIT.rows.val_eval}행(약 {V.valEvalMin}분).", "test는 {V.testMin}분 중 앞 {V.purgeMin}분을 빼고 {G_SPLIT.rows.test_eval}행을 채점했다.",
          "fit 안에서는 {G_SPLIT.folds.length}겹으로 설정을 골랐다. 겹은 학습 구간을 나눠 앞으로 배우고 뒤로 확인하는 시험이다."] },
      { tab: "학습", title: "정답을 쓰나, 안 쓰나", core: "위 HGB는 정답을 보고 판단 나무를 차례로 쌓는다. 아래 오토인코더는 정답 없이 입력을 줄였다 되살린다.",
        io: ["입력 " + NF + "개 + 정답", "판단 나무를 쌓음", "지점별 모델 {G_META.n_eligible}개"],
        cmp: { head: ["항목", "지도학습: HGB", "비지도학습: 오토인코더"], rows: [
          ["정답", "{G_META.h_sec}초 뒤 측정값(mm)", "쓰지 않음"], ["입력", NF + "개(지금 값 + 과거 평균)", "지금 값 {G_LEARN5.unsupervised.n_inputs}개"],
          ["학습 행", "지점 0: {G_LEARN5.supervised.train_rows_fit.0}행", "{G_LEARN5.unsupervised.train_rows}행(정상으로 정한 행)"],
          ["내놓는 것", "{G_META.h_sec}초 뒤 예측값(mm)", "입력과 되살린 값의 차이"], ["이번 쓰임", "6장 예측 결과", "표시용 · 성능 판정 없음"]] },
        more: ["학습 행은 HGB가 지점 0에서 {G_LEARN5.supervised.train_rows_fit.0}행, 오토인코더가 {G_LEARN5.unsupervised.train_rows}행(정상으로 정한 행)이다.", "HGB는 지점마다 학습 속도·잎 수를 따로 골랐고, 최대 {G_LEARN5.supervised.max_iter}번 쌓았다.", "오토인코더의 실제 층은 16-4-16이다. 그림의 구 개수는 개념 시각화다.",
          "오토인코더 표시는 val·test 평가 행 {V.flagPct}%에서 켜졌다.", "단순 범위 규칙도 {V.flagPct}%라 견줄 수 없어, 이 표시는 {i:해석 보류다}.", "두 모델은 하는 일이 달라 어느 쪽이 낫다고 매기지 않았다."] },
      { tab: "예측", title: "{G_META.h_sec}초 뒤 값을 지점마다 낸다", core: "학습을 끝낸 모델을 고정하고 뒤 구간 기록을 넣었다. 같은 시점의 직전 값 유지 예측도 함께 만든다.",
        io: ["뒤 구간 입력 " + NF + "개", "고정된 모델로 계산", "{G_META.h_sec}초 뒤 예측(mm)"],
        more: ["직전 값 유지는 {G_META.h_sec}초 뒤도 지금 측정값 그대로라고 보는 가장 단순한 예측이다. 그림의 점 12개는 test 평가 처음 2분(10초 평균)이다."] },
      { tab: "평가", title: "오차는 mm, 기준은 직전 값",
        core: "지점 0의 test 평균 오차는 HGB {G_PRED6.p0.hgb|3}mm, 직전 값 유지 {G_PRED6.p0.persist|3}mm로 {i:추정된다}. 기술점수는 test {G_LEARN5.metrics.skill.test_n}곳·val {G_LEARN5.metrics.skill.val_n}곳 모두 0보다 작았다. 유지를 못 이긴 방향은 같은 날 안에서 {i:확인됐다}.",
        metrics: { head: ["지표", "무엇을 재나", "높고 낮음의 뜻", "왜 중요한가"], rows: [
          ["MAE(평균 절대 오차)", "예측과 실제의 차이를 부호 없이 평균낸 값", "낮을수록 실제에 가깝다", "단위가 mm라 현장 말로 바로 읽힌다"],
          ["기술점수", "1 − MAE(HGB) ÷ MAE(직전 값 유지)", "0보다 크면 유지를 이김, 작으면 못 이김", "미리 정한 합격선(유지보다 10% 나음)에 못 미쳤고, 부호도 전부 음수였다"],
          ["95% 구간", "오차 차이(HGB − 유지)가 우연히도 나올 폭", "아래 끝이 0보다 크면 HGB가 더 나쁜 것이 뚜렷", "5분 덩어리 {G_LEARN5.metrics.CI.n_blocks}개뿐이라 폭이 거칠다는 한계도 보여 준다"]] },
        foot: "95% 구간은 5분 덩어리를 1,000번 다시 뽑아 잰 범위다. 지점 0은 +{G_LEARN5.metrics.CI.p0_test.0|3}~+{G_LEARN5.metrics.CI.p0_test.1|3}mm.",
        more: ["val에서도 같은 방향이었다(HGB {G_LEARN5.metrics.MAE.p0_val.hgb}, 유지 {G_LEARN5.metrics.MAE.p0_val.persist}mm, 지점 0 단독은 구간이 0을 걸침). 기술점수 크기는 화면에 싣지 않는다."] },
      { tab: "활용", title: "결과는 6장, 조작은 7장", core: "6장은 지점별 예측과 실제를 견준다. 7장은 시간을 옮기며 학습 때 못 본 입력 수를 본다.",
        io: ["고정된 모델 {G_META.n_eligible}개", "결과 보기·직접 조작", "6장·7장"],
        more: ["가장 약한 가정: 원료 성질 9칸은 언제 기록됐는지 원본에 없다.", "측정 뒤에 몰아 적은 값이면 결과가 달라질 수 있다."] }
    ],
    tail5: ["← 4장에서 입력 " + NF + "개", "→ 6장 예측으로"],
    help5: "단계를 누르거나 ←·→로 넘깁니다. 03에서는 두 모델을 따로 볼 수 있습니다.",
    btn5: ["지도학습", "비지도학습", "나란히"],
    src5: "출처: model/common.py, model/cv_choice.json, model/final_val.csv, eval/test_summary_run2.csv",
    lbl5: { sup: "지도학습: 정답을 보고 배운다", ans: "정답 = {G_META.h_sec}초 뒤 측정값", unsup: "비지도학습: 정답 없이 입력의 모양을 배운다", chip: "표시용 · 성능 판정 없음", noans: "정답 안 씀",
      fit: "학습(fit) {V.fitMin}분", purge: "경계 {V.purgeMin}분", val: "확인(val) {V.valEvalMin}분", test: "시험(test, 잠금)", fold: "학습 구간 안 설정 고르기 {G_SPLIT.folds.length}겹",
      act: "실제", hgb: "HGB 예측", per: "직전 값 유지", bHgb: "HGB {G_PRED6.p0.hgb|3}mm", bPer: "직전 값 유지 {G_PRED6.p0.persist|3}mm", axY: "측정값 (mm)", axX: "시간", axis: "평균 오차 (mm)", to6: "6장 예측 결과", to7: "7장 직접 해보기", in1: "입력 " + NF + "개 = " + N + " × 3" },

    // ---------- 6장 ----------
    ch6: {
      rep: "대표", excl: "누락이 많아 제외한 지점 {G_PRED6.excluded_points.length}곳({G_PRED6.excluded_points|j})",
      help3d: "빨간 고리 = 고른 지점 · 회색 × = 제외 지점 · 휠로 확대", help: "지점을 누르면 결과 칸과 그래프가 그 지점으로 바뀝니다.",
      chartKey: "HGB 평균 오차 {hgb}mm", chartKeySub: "(직전 값 유지 {per}mm)",
      lines: ["직전 값 유지 오차(기준)", "HGB 오차"], chartTitle: "고른 지점의 10초 평균 예측 오차: HGB 대 직전 값 유지", axY: "오차 (mm)", axX: "지난 시간 (분)",
      cond: "test 평가 구간 · 10초 평균 {G_PRED6.series.length}점 · 오차 = 예측과 실제의 차이(부호 없음)",
      condMore: "가로축은 데이터 시작부터 지난 분이고, 7장 슬라이더와 같은 축이다. 점은 예측한 시점이고, 실제 값은 60초 뒤에 잰 값이다. 1초 오차를 10초씩 평균했고, 마지막 점은 8초 평균이다. 10초 칸들을 행 수만큼 다시 평균하면 위 평균 오차와 같다. 측정 누락으로 빈 칸은 선을 끊었다.",
      endDrop: "기록 끝 {V.dropSec}초에 지점 0의 실제 값이 {V.dropFrom}mm에서 {V.dropTo}mm로 떨어졌다. 지점 {V.dropAlso}도 같이 떨어졌고, 원인은 {i:해석 보류다}.",
      p1Btn: "누락 {V.p1Miss}%",
      bigName: "HGB 예측 오차", baseName: "기준: 직전 값 유지", maeNote: "평균 오차(MAE) = 예측과 실제 차이의 평균, 낮을수록 좋다.",
      interp: ["HGB는 판단 나무를 차례로 쌓는 예측 모델이다.", "앞 {V.fitMin}분으로 배워 고정한 HGB를 같은 날 뒤 {V.testMin}분에서 채점했다(예측을 실제 값과 견줌).", "평가한 {G_META.n_eval_test}곳 모두 직전 값 유지보다 오차가 컸고, 이 방향은 {i:확인됐다}.",
        "지점 0의 오차 크기는 {G_PRED6.p0.hgb|3}mm 대 {G_PRED6.p0.persist|3}mm로 {i:추정된다}. 그래프 선은 1초 오차를 10초씩 평균한 것이다."],
      other: { "뚜렷": "HGB 오차가 {diff}mm 큰 것으로 추정된다.", "0에 붙음": "HGB 오차가 {diff}mm 컸지만 구간이 0에 붙어 차이는 작다.", "걸침": "차이 {sdiff}mm, 95% 구간이 0을 걸쳐 크다고 말할 수 없다." }, otherCls: " — 아래 표 참고",
      views: ["결과", "학습 범위와 비교"], whyTitle: "뒤 구간에는 학습 때 못 본 입력 값이 늘 있었다", whyBars: ["확인(val)", "시험(test)"], whyAxis: "학습 범위 밖 입력 수 (개, " + N + "개 중)", barNames: ["최소", "중앙값", "최대"],
      whyNote: ["막대 = 평가 행(1초)마다 센 학습 범위 밖 입력 수의 최소·중앙값·최대.", "중앙값은 평가 행의 절반이 이 값 이하인 값이다.", "학습 범위는 칸마다 학습 구간의 최소~최대다."],
      oor: "뒤 약 {V.evalMin}분(val·test 평가 행 합계)은 매초 학습 범위 밖 입력이 적어도 1개 있었다.",
      after: "범위 안 행이 0개라 오차와 견줄 수 없어, 둘의 관계는 해석 보류다.",
      lotSeen: "학습 때 본 원료가 쓰인 시간에도 {G_META.n_eval_test}곳 모두 HGB 오차가 직전 값 유지보다 컸다고 추정된다.",
      dummy: "학습 평균만 내는 예측(Dummy)도 {G_META.n_eval_test}곳 중 {G_PRED6.facts.dummy.points.length}곳에서 HGB보다 오차가 작았다.",
      ridge: "단순 선형 모델(Ridge)은 {G_META.n_eval_test}곳 모두 가장 나빴고(지점 2는 {G_PRED6.ridge_p2}mm), 원인은 해석 보류다.",   // mm 괄호는 03 결정 22-3으로 남김
      src: "출처: eval/test_summary_run2.csv, eval/test_predictions_run2.csv(10초 평균), model/val_ae_flags.csv, eval/test_ae_flags_run2.csv",
      srcView: ["출처: eval/test_summary_run2.csv, eval/test_predictions_run2.csv(10초 평균)", "출처: model/val_ae_flags.csv, eval/test_ae_flags_run2.csv, eval/test_summary_run2.csv"],   // 카드 맨 아래: 그 화면이 쓴 파일만(전체는 서랍 src)
      cls: { "뚜렷": ["차이가 뚜렷함", "95% 구간 아래 끝이 0.01mm보다 큽니다."], "0에 붙음": ["차이가 0에 가까움", "95% 구간 아래 끝이 0과 0.01mm 사이입니다."], "걸침": ["차이가 불분명함", "95% 구간이 0을 걸칩니다."] },
      handle: "평가한 {G_META.n_eval_test}곳 모두 보기", handleSub: "{G_META.n_eval_test}곳 중 {V.nWorse}곳에서 HGB 오차가 더 큼",
      th: ["지점", "평가 행", "차이 (mm)", "95% 구간 (mm)", "분류"], thMore: ["직전 값 유지 오차 (mm)", "HGB 오차 (mm)"],
      thNote: "차이 = HGB 오차 − 직전 값 유지 오차. 0보다 크면 HGB가 더 많이 틀렸다.",
      limit: "5분 덩어리가 {G_LEARN5.metrics.CI.n_blocks}개뿐이고 여러 지점을 함께 본 보정이 없어, 몇 곳이 의미 있게 다르다고 말하지 않는다."
    },
    // ---------- 7장 ----------
    ch7: {
      lead: "학습 범위는 배운 구간에서 칸마다 본 최소~최대 값입니다. 시간을 옮기면, 그 시점 공정 기록 " + N + "개 중 범위 밖 값이 몇 개인지 보입니다.",
      slider: "데이터 시작부터 지난 시간", help: "손잡이를 끌거나 ←·→로 시간을 옮겨 보세요.",
      band: { fit: "학습 구간(0~{V.fitMin}분)", purge: "경계 {V.purgeMin}분", val: "확인(val)", test: "시험(test)" },
      bandTip: "이 구간의 최소~최대를 학습 범위로 정해서, 여기서는 못 본 입력이 늘 0개입니다.",
      rows: ["학습 때 못 본 입력", "묶음별", "지금 구간", "{G_META.h_sec}초 뒤 예측(지점 0)"],
      rowNote: ["학습 구간의 최소~최대 밖으로 나간 입력 수", "", "입력 원본 값은 싣지 않고 범위 밖인지만 보여 줍니다.", "세 값 모두 10초 평균이다. 한 점으로 맞고 틀림을 가리지 않는다(오차는 6장)."],
      real: "실제", noReal: "실제 값 없음(쓰지 않은 구간)", noRealEnd: "기록 끝(60초 뒤 값 없음)", tail: "test에서 직전 값 유지보다 오차 큼", fitZero: "정의상 0(이 구간으로 범위를 정함)",
      cutNote: ["{G_TRY7.summary.cut_test.T_range_min.0}~{G_TRY7.summary.cut_test.T_range_min.1}분 사이 1분마다 학습을 끝내 봐도 {G_TRY7.summary.cut_test.n_cuts}번 모두 20분 안에 학습 범위 밖 입력이 나왔다.", "처음 나오기까지 걸린 시간의 중앙값은 {G_TRY7.summary.cut_test.first_sec_median}초였다.", "범위는 칸마다 최소~최대로 정해, 1초짜리 튐도 범위 밖으로 센다."],
      grp: ["원료 성질", "공정 값", "온도"], part: { fit: "학습(fit)", val_purge: "경계", val: "확인(val)", test_purge: "경계", test: "시험(test)" },
      chipIn: "학습 범위 안", chipOut: "학습 범위 밖", base: "기준: 직전 값 유지",
      fitTail: "학습에 쓴 구간 — 예측력 아님", noBase: "기준 없음(평가 행 밖)",
      gA: { title: "학습 범위 밖 입력 수", lines: ["못 본 입력 수(범위 고정)", "넓혀 가는 범위(보조)"], auxNote: "흐린 선 = 범위를 그때까지 본 최소~최대로 매초 넓힐 때, 60초 중 범위 밖이 나온 초 수.", short: "처음 몇 분은 이력이 짧음", y: "입력 수 (개)", x: "지난 시간 (분)", note: "확인·시험 구간에서 한 번이라도 범위 밖으로 나간 입력은 " + N + "개 중 {G_TRY7.summary.out_cols_ever.length}개다." },
      // 경보 패널(고도화. 12 지침 5~7절, 03 결정 27·28·31). 판정은 관리도 규칙이고 AI 모델 판정이 아니다. {p}·{v}·{lim}·{lo}·{hi}·{min}·{from}·{to}·{kind}는 app.js가 G_ALARM7 값으로 채운다. "{m}:SS" = 측정 시각(슬라이더 시각 + {G_META.h_sec}초 + SS초, 분:초. app.js mt). {V.a…} 숫자는 app.js가 G_ALARM7에서 센다(html_plan/14 값과 다르면 콘솔 오류). 문구: html_plan/15
      alarm: {
        tabs: ["경보 패널", "범위·예측 그래프"], snd: ["소리 꺼짐", "소리 켜짐"], sndS: ["꺼짐", "켜짐"], sndAria: ["경보음 꺼짐", "경보음 켜짐"],
        none: "값 없음", banner: "위험 · 측정 {m}:00~{m}:09 · 지점 {p} {v} mm · 위험 경계 {lim} mm 넘음 · 관리도 규칙", bannerS: "위험 · 측정 {m}:00~09 · 지점 {p} · 관리도 규칙", beep: "경보음 1회",
        desc: ["라인 상태 = {G_ALARM7.point_order.length}곳 중 가장 나쁜 곳", "슬라이더 {min}분 시점 · 값은 60~69초 뒤 실측"],
        basis: [["판정: 관리도 규칙(AI 모델 판정 아님)", " · ", "값: 그 시점의 60~69초 뒤 실측 10초 평균"], ["주의 ±1σ·경고 ±2σ는 설명용 기준", ", ", "위험은 학습 구간 허용 범위(±3σ) · σ = 학습 구간 1초 오차의 강건 표준편차(중앙값 기준)"]],   // [앞, 이음, 뒤]: 넓은 화면은 2줄, 좁은 화면은 뜻 단위 4줄
        basisS: " · 10초 평균",   // 좁은 화면(1100px 이하)에서 "값: …" 줄을 빼는 대신 첫 줄 끝에 붙는 낱말(09 7차 C-2. 문구는 김술술 확인)
        sigmaTip: "강건 표준편차는 튀는 값에 덜 흔들리게 중앙값으로 잰 흩어짐 폭이다. 오차는 측정값에서 목표값을 뺀 값이다.",
        // d28: ①②④는 보이는 글, ③은 ② 뒤 ⓘ, ⑤⑥은 ④ 뒤 ⓘ(결정 32-①)
        d28: ["학습 구간도 값 있는 60초 표본 {V.aFitN}칸 중 {V.aFitRisk}칸({V.aFitPct}%)이 위험이었다.", "학습 뒤 평가 구간은 {V.aAftN}칸 중 {V.aAftRisk}칸({V.aAftPct}%)이 위험이었다.", "뒤 구간에 위험이 많은 원인은 해석 보류다.", "이 기준은 '평소와 다름'을 가리는 경보로 쓸 수 없다고 추정된다.", "이 판정 규칙(A1)은 모델링 때 다른 규칙(R1)으로 바꾼 옛 정의다.", "이 패널은 경보 성능을 주장하지 않는다."],
        range: ["입력 학습 범위(입력의 최소~최대)와 출력 허용 범위(측정값 ±3σ)는 다르다.", "그래서 같은 시점에 '학습 범위 안'과 '위험'이 함께 나올 수 있다."],   // 왼쪽 열 맨 아래 한 줄(둘째 문장은 ⓘ)
        autoNote: ["단계 보기용으로 고른 칸이다.", "실제 데이터는 그사이 주의로 한 번 돌아갔다."],   // 자동 재생 4칸 동안 슬라이더 아래 도움말 자리에
        limit: ["60초 표본 {V.aRows}칸에서 라인 상태가 {V.aChg}번 바뀌었다.", "위험에 새로 들어간 것은 {V.aRiskIn}번이다.", "지연(늦춤)·불감대(작은 흔들림 무시 폭) 없이 칸마다 바로 판정한다."],   // 이력 서랍 맨 아래
        pt: "지점 {p}", sel: "지점 {p} · {v} mm · 위험 경계 {lo}~{hi} mm", selNone: "지점 {p} · 값 없음", selEx: "지점 {p} · 누락이 많아 제외",
        hist: "측정 {m}:00 {from}→{to} {kind} · 지점 {p}", histNone: "측정 {m}:00 {from}→{to} · {kind}", histFirst: "측정 {m}:00 {first} · {to} · {kind}", first: "처음 상태", histEmpty: "아직 바뀐 적 없음", histBtn: "이력 전체 ▸", kinds: ["나빠짐", "나아짐", "정상 복귀", "값 없음", "값 다시 생김", "시작"],   // 순서 = app.js hkind(html_plan/14 4절 규칙)
        th: ["측정 시작(분:초)", "바뀜", "구분", "가장 나쁜 지점"], hcap: "라인 상태가 바뀐 측정 시각(10초 평균 시작, 점 색 = 바뀐 뒤 상태)", hnote: "60초 표본 사이의 1초 변화는 모름", srcPre: " · 경보: "
      },
      gB: { title: "{G_META.h_sec}초 뒤 예측(지점 0, 10초 평균)", lines: ["HGB 예측", "직전 값 유지", "실제(60초 뒤)"], y: "측정값 (mm)", x: "지난 시간 (분)", fit: "학습에 쓴 구간 — 예측력 아님", note: "학습 뒤 지점 0 예측은 {G_TRY7.summary.pred_p0_after_fit.0|2}~{G_TRY7.summary.pred_p0_after_fit.1|2}mm 사이에서 움직였다. 점은 10초 평균이라 그 안의 1초 튐은 묻힌다.", off: "축 밖" }
    }
  };
})();
