# 01b_근거조사_fable (김샅샅·Fable, 확인 날짜 2026-12-09, 김팀장 저장)

> 01_근거조사.md의 dacon.io 근거는 아래 3절 정정 목록대로 범위를 줄여 쓴다.

## 결론
1. 데이커 참가자 독립 후기(블로그·커뮤니티)는 0건. daker.ai 커뮤니티 안내 글(작성 주체 확인 안 됨)과 다른 해커톤 후기를 간접 근거로 정리.
2. daker.ai 커뮤니티에 대회별 "마감 전 확인", "갤러리 확인법", "공지부터 보는 순서" 글이 수십 건 있다 → 기획 ①·③과 겹칠 수 있음. 반대로 "안내가 대회 페이지 밖 커뮤니티 글로 흩어져 있고 글마다 숫자가 다르다"는 문제 근거도 됨.
3. 앞 조사 Top 5 중 1~4번은 dacon.io 알고리즘 대회 얘기라 데이커 근거로 쓰기 어렵다(데이커는 기획서 PDF·웹 링크·시연 영상 제출, 결과물은 갤러리·쇼케이스).
4. daker.ai 본문은 스크립트 렌더링이라 직접 못 열었다. daker.ai 내용은 검색 색인 제목·요약이며 원문 대조 필요(김뚝딱 렌더링).

## 기획서에 바로 쓸 근거 Top 5
| # | 근거 | 출처 | 확신 |
|---|---|---|---|
| 1 | 대회마다 단계·제출물·팀 규정이 다르다. 월드컵 전술 챌린지: 기획서 → 웹 링크·시연 영상 → 1차 대중 투표 → 2차 내부 평가. 이번: 기획서 → UX/UI → 프로토타입 → 발표 자료 → 오프라인 심사. 팀 최대 인원 2명/5명/2~4명 | [PyTorchKR 공고](https://discuss.pytorch.kr/t/topic/11103), [티저](https://teaser.daker.ai/dacon-human-in-the-loop), [daker 커뮤니티](https://daker.ai/community/material-ai-hackathon-team-apply-nov13) | 일정 확인됨(직접), 팀 인원은 검색 요약 |
| 2 | 신청과 제출 간격이 크다: 월간 해커톤 277명·제출 69건(2026-09-28), K-Health 445명·제출 14건(2026-08-12, 마감 D-2), 소재연구데이터 18명·신청서 0건 | [월간](https://daker.ai/community/monthly-hackathon-submissions-deadline-update), [K-Health](https://daker.ai/community/k-health-d2-14-visible-submissions), [소재연구](https://daker.ai/community/material-ai-hackathon-team-apply-nov13) | 검색 요약, 마감 전 중간 시점. 같은 날 69건·64건으로 글마다 다름. 최종 미제출률 확인 안 됨 |
| 3 | 공개 온라인 해커톤 등록 대비 제출 이탈 흔히 60~80%(HackerEarth 2020 내부 자료, 200건 이상). Opportunity Hack 12년 21회: 등록 4,076명 → 제출 1,080개(26.5%) | [HackerEarth](https://www.hackerearth.com/blog/remote-hackathons), [Opportunity Hack](https://www.ohack.dev/12-years-of-social-good) | 확인됨(직접), 운영사 자체 집계 |
| 4 | 데이커에서 막히는 지점: 팀장이 '팀으로 전환'을 눌러야 팀 제출 / '최종' 상태여야 심사 대상 / 암호 PDF·개인정보·분량 초과는 심사 제외 / 공식 답변은 대회 게시판에서만 | [팀 전환](https://daker.ai/community/team-leader-activates-team), [최종 상태](https://daker.ai/community/d-1-final-check-gallery-llm-eval-status), [공식 답변](https://daker.ai/community/official-replies-forum) | 검색 요약, 작성 주체 확인 안 됨 |
| 5 | 비교 플랫폼에 "참가자용 대회 요약 + 지난 수상작 요약 + FAQ 자동화" 묶음은 못 찾음. Devpost는 갤러리 수상작 배너만, DoraHacks Hackathon AI는 주최자용 | [Devpost 도움말](https://help.devpost.com/article/80-what-is-the-project-gallery), [DoraHacks 위키](https://hellodorahacks.github.io/dorahacks-wiki/features/hackathon-ai) | 확인됨(직접). "없다"가 아니라 "못 찾음" |

## 1. 참가자가 겪는 어려움
### 1-1. 독립 참가 후기
- 데이커 월간 해커톤(긴급 인수인계, 투자 대시보드, 웹 미니게임, 월드컵 전술, 바이브 코딩 개선) 후기: 0건(검색어 7개).
- 네이버 블로그: 검색 도구 접근 불가, 확인 안 됨. 링커리어: 공고만.

### 1-2. daker.ai 커뮤니티 안내 글의 걸림돌 (검색 요약, 작성 주체 확인 안 됨)
| # | 걸림돌 | 내용 | 출처 |
|---|---|---|---|
| 1 | 팀 구성 | 팀장이 대회 안내 페이지에서 "팀으로 전환"을 눌러야 그 대회 팀. 안 누르면 개인 제출 처리 가능 | [링크](https://daker.ai/community/team-leader-activates-team), [링크](https://daker.ai/community/participant-return-link) |
| 2 | 팀 종류 | 해커톤 팀은 첫 제출 때 구성원 고정, 오픈 팀은 자유 | [링크](https://daker.ai/community/hackathon-open-team-division) |
| 3 | 제출 상태 | "초안"이거나 파일이 비면 심사 대상 아님. 갤러리 노출 ≠ 제출 완료 | [링크](https://daker.ai/community/d-1-final-check-gallery-llm-eval-status), [링크](https://daker.ai/community/daker-miss-deadline-lock-submission-tab) |
| 4 | 마감 시각 | 공지 "오전 10시", 스테이지 종료 09:59 | [링크](https://daker.ai/community/monthly-hackathon-submissions-deadline-update) |
| 5 | 기획서 조건 | AI 유도·숨은 문구, 개인정보, 암호 PDF, 용량·분량 초과는 심사 제외 | [링크](https://daker.ai/community/remove-ai-prompts-hidden-text-idea-proposals), [링크](https://daker.ai/community/proposal-no-personal-information) |
| 6 | 질문 창구 | 공식 답변은 대회 게시판에서만. 메일은 일부 대회에만 | [링크](https://daker.ai/community/official-replies-forum) |
| 7 | 공지·일반 글 구분 | 웹 미니게임 게시판 18건에서 고정 공지와 복기 글을 나눠 읽으라고 안내 | [링크](https://daker.ai/community/daker-minigame-challenge-split-official-reviews) |
| 8 | 평가 구조 오해 | 1차 대중 투표와 2차 내부 평가 별도, 최종 순위는 내부 평가 | 7번 글, [링크](https://daker.ai/community/daker-internal-evaluation-beyond-voting-screen) |
| 9 | 지난 결과물 열람 기간 | 월간 해커톤 갤러리 9/28 12:00~10/6 23:59만 열렸다고 적힘. 종료 뒤 열람 가능 여부 확인 안 됨 | [링크](https://daker.ai/community/gallery-entry-details-view) |

### 1-3. 다른 해커톤 후기 (간접, 본인 주장)
- 2024 조코딩 AI 해커톤(1인): 자유 주제인 줄 알았다가 심사 기준을 뒤늦게 알았고 마감 1시간 전 제출. [브런치 2024-08-05](https://brunch.co.kr/@mymicrodesign/50) (직접)
- 딸깍톤: 협업 규칙이 없어 결과물 합치기 어려움. [velog](https://velog.io/@d159123/%EB%82%98%EC%9D%98-%EC%B2%AB-%ED%95%B4%EC%BB%A4%ED%86%A4-%EB%94%B8%EA%B9%8D%ED%86%A4) (검색 요약)

## 2. 데이커 기능·운영·결과물 공개
| 주장 | 출처 | 확신 |
|---|---|---|
| 데이커는 참가자가 AI 서비스·앱을 만들고 심사위원 평가, 데이콘은 리더보드 자동 순위 | [deck.daker.ai](https://deck.daker.ai/) | 확인됨(직접, 기준일 없음) |
| 운영 4단계 기획 → 모집 → 평가 → 결과 활용. 평가 기록·결과 리포트 발주처 인계, 입상자 채용 연결 | 같음 | 확인됨(회사 설명) |
| 학습: 데이스쿨, 데이커 학습(바이브 코딩 교재 51종) | 같음 | 확인됨(회사 설명) |
| 2026-01-19 베타 오픈 | [dacon 공지 128](https://dacon.io/en/more/notice/128) | 제목만 |
| 팀빌딩 = 베이스캠프("모험가 찾기", "팀 만들기", 역할 슬롯, 팀장 승인), 참가 흐름: 참가 신청 → 팀 구성 → 작전실에서 제출 | [초보자 활용법](https://daker.ai/community/daker-beginners-guide-hackathon-showcase) | 검색 요약 |
| LLM 항목별 자동 채점 + 1:1 비교 ELO 피어평가 + 전문가 심사, 중복·복제 제출 자동 차단. 세 대회(AI 신약개발, 금융 AI Challenge, K-Health) 857팀, 상금 7,600만원 | [머니투데이 2026-08-04](https://www.mt.co.kr/industry/2026/08/04/2026080412140740440) | 확인됨(직접, 회사 발표) |
| 제출 마감 뒤 갤러리 열림·LLM 평가 시작, 점수는 리더보드, 카드에서 기획서 PDF·폼 항목 열람 | [링크](https://daker.ai/community/llm-ai-evaluation-gallery-leaderboard-scores), [링크](https://daker.ai/community/gallery-entry-details-view) | 검색 요약 |
| 쇼케이스 페이지 | [daker.ai/public/showcase](https://daker.ai/public/showcase) | URL만 |
| 운영자 업무: 대회 페이지·일정·공지·제출 안내 등록, 참가자 문의 응대, 운영 이슈 조율, 종료 뒤 결과 자료 정리, 오프라인 발표평가·시상식 지원 | [원티드 채용 공고](https://www.wanted.co.kr/wd/394731) | 확인됨(직접, 게시일 없음) |
| 월간 해커톤은 매월 여는 바이브 코딩 해커톤 | [3/9](https://www.mt.co.kr/industry/2026/03/09/2026030914145953720), [4/6](https://www.mt.co.kr/industry/2026/04/06/2026040613323082857) | 확인됨(직접) |
| robots.txt는 /admin, /api/, /expert, /login, /profile, /my-profile만 막음 | [daker.ai/robots.txt](https://daker.ai/robots.txt) | 확인됨(직접). 약관 재사용 금지는 별개 |

주의: 857은 8/4 기사(세 대회 857팀) 문맥만 쓴다(4/6 기사엔 다른 대회 857명). 630명은 긴급 인수인계가 아니라 피싱·스캠 예방 대회 참가자.
운영자 채용 공고 = "운영 효율" 근거(문의 응대·공지 작성이 명시된 업무).

## 3. 앞 조사(01) 정정
| 위치 | 판정 | 이유·대안 |
|---|---|---|
| Top5-1 외부 데이터 질문 | 데이커에 안 맞음 | 알고리즘 대회 쟁점. 대안 1-2 표 1·3·5번 |
| Top5-2 csv 제출 오류 | 안 맞음 | 데이커 제출물은 PDF·링크·영상. 대안: 암호 PDF·분량·최종 상태 |
| Top5-3 초보 베이스라인 포기 | 안 맞음 | 모델링 대회 후기 |
| Top5-4 코드 공유 탭 | 안 맞음 | 데이커는 갤러리·리더보드·쇼케이스. 대안 1-2 표 9번 |
| Top5-5 규모 숫자 | 낡음 | 첫 화면 수치(266,543+명, 349+회, 255팀)로. 상금 30억+(첫 화면)과 31억+(덱)은 출처·날짜 함께 |
| "회원 1616만" 제외 | 유지 | 덱 "1,600만 명 이상"은 첫 화면 16만+과 100배 차이, 표기 오류로 보임 |
| 2절 dacon 토크 20건 | 범위 축소 | "같은 회사의 다른 플랫폼에서도 규칙 질문이 반복되고 운영진이 재공지한다" 한 문장만 |
| 1절 페이지 구성 | 안 맞음 | 데이커 탭은 김뚝딱 결과로 |
| 3절 robots | 대상 다름 | daker.ai robots.txt 따로 확인 |
| 4절 Kaggle 등 비교 | 대상 다름 | Devpost, DoraHacks, Devfolio로 |
| 결론3 팀원 연결 겹침 | 맞음·보강 | 베이스캠프 존재, 이번 대회 1인 참가라 팀빌딩 확장안 쓸모 약함 |
| 6절 일정·조건 | 맞음 | 티저 재확인 |

## 4. 초보·비개발자 이탈 일반 근거
| 주장 | 숫자 | 출처 | 확신 |
|---|---|---|---|
| 원격 해커톤 등록 대비 제출 이탈 | 흔히 60~80% | [HackerEarth 2021-02](https://www.hackerearth.com/blog/remote-hackathons) | 확인됨, 통제 측정 아닌 내부 관찰 |
| 이탈 줄이는 방법 | 명확한 행사 설명, 참가자 Q&A 채널, 단계별 안내 메일 5통 이상 | 같음 | 확인됨(운영사 의견) |
| 등록 대비 제출 | 4,076명 → 1,080개(26.5%), 2025년 39.2% | [Opportunity Hack](https://www.ohack.dev/12-years-of-social-good) | 확인됨(자체 집계) |
| 등록 시점별 완주율 | 당일~하루 전 등록 44%, 31~60일 전 등록 18% | 같음 | 확인됨. 미국 사회공헌 해커톤 한 곳 자료 |
| 경쟁형 해커톤이 초보 위축 | 숫자 없음 | [arXiv 2512.20181](https://arxiv.org/abs/2512.20181) | 초록에 없음, 확인 안 됨 |
| MLH 첫 참가자 50% | 2차 인용 | 검색 요약 | 확인 안 됨, 쓰지 않음 |

이번 대회 접수 12/2~1/4(한 달 이상) → 일찍 신청한 사람의 이탈 위험 근거로 18% 대 44% 사용 가능(출처 한계 함께 표기).

## 5. 비슷한 기능과 차별점
| 서비스 | 있는 것 | 못 찾은 것 | 출처 | 확신 |
|---|---|---|---|---|
| Devpost | 대회별 프로젝트 갤러리, 수상작 winner 배너·상단, 검색·정렬, Updates·Discussions | 대회 요약, 비슷한 지난 대회 수상작 묶음, FAQ 자동화 | [도움말](https://help.devpost.com/article/80-what-is-the-project-gallery) | 확인됨 |
| DoraHacks Hackathon AI | 주최자용 설정·심사 자동화·메시지·분석 | 참가자용 요약·FAQ·수상작 추천 | [위키](https://hellodorahacks.github.io/dorahacks-wiki/features/hackathon-ai) | 확인됨 |
| Devfolio | AI 기능 안내 페이지 | 내용 | [노션](https://devfolio.notion.site/AI-features-on-Devfolio-to-boost-Builder-s-Day-35156997768d8040b736d300e0956b8f) | 열람 실패 |
| Bolt 해커톤 사례 | 공식 문서 학습 24시간 Q&A 도우미 | 플랫폼 기본 기능인지 | 검색 요약 | 확인 안 됨 |
| 데이커 | 갤러리, 리더보드, 쇼케이스, 대회 게시판, 커뮤니티 안내 글 | 대회 페이지 안 요약·지난 수상작 묶음·FAQ 탭 | 1~2절 | 검색 요약, 탭은 김뚝딱 결과로 확정 |

차별점 문장: "다른 플랫폼의 AI는 주최자 쪽(심사·운영)에 붙어 있고, 참가자가 시작하기 전에 보는 화면에는 갤러리만 있다." "세계 최초" 표현 금지.

## 김팀장 판단 필요
1. 커뮤니티 안내 글과의 중복 → 제안: "흩어진 글 대신 대회 페이지 안 한 탭, 운영진 확인을 거친 한 벌(HUMAN IN THE LOOP)". 글마다 숫자가 다른 점이 근거.
2. 그 글의 작성 주체(운영진/자동 생성) → 김뚝딱 렌더링으로 확인.
3. 지난 대회 갤러리가 지금도 열리는지 → 김뚝딱 렌더링으로 확인.

## 못 본 곳
daker.ai 본문 전체(스크립트 렌더링), dacon 공지 128 본문, 네이버 블로그(검색 도구 접근 불가), 디시 후기(404), Devfolio 노션, 네이트 5/29 기사(글자 깨짐). 로그인 시도 없음.

## 못 찾은 것
데이커 참가자 독립 후기, 대회별 최종 미제출률, 신규·비개발자 비율, 지난 수상작 공개 방식 공식 설명, 데이커 공식 FAQ 페이지, 국내 플랫폼의 같은 기능.

## 쓴 검색어 (28개)
데이커 해커톤 참가 후기 daker.ai / 데이콘 월간 해커톤 후기 기획서 제출 바이브코딩 데이커 / 데이콘 데이커 출시 해커톤 플랫폼 팀빌딩 베이스캠프 LLM 채점 / daker.ai hackathon platform Dacon launch ELO peer review / DAKER 초보자 활용법(daker.ai 한정) / DAKER 월간 해커톤 제출 건수 참가팀 마감 전 확인할 것 기획서(daker.ai 한정) / "데이커" 월간 해커톤 참가 후기 블로그 + 대회명 / 데이콘 공지 데이커 베타 오픈 / hackathon participant dropout rate no submission study Devpost / hackathon newcomers barriers study / "월간 해커톤" 데이콘 후기 "긴급 인수인계" / 데이커 daker 해커톤 후기 velog·tistory / DAKER 대회판·팀장 전환 버튼 / DAKER 쇼케이스 갤러리 수상작 리더보드 / DAKER 해커톤 게시판 질문 FAQ 제출 오류 / Devpost project gallery past winners FAQ AI assistant / deck.daker.ai / DAKER 공지부터 보는 이유·갤러리 공개 확인법 / MLH first-time hackers percentage / DAKER 웹 미니게임 게시판 18건 / DAKER 제출 탭 마감 전 잠금 / "daker.ai" 해커톤 후기 회고 / Devpost help project gallery winners / 해커톤 플랫폼 AI FAQ 챗봇 Devfolio·DoraHacks·lablab.ai·Taikai / "DAKER 베타 서비스 오픈 안내" / 데이콘 바이브코딩 해커톤 참가 후기 2026 / "DAKER" hackathon review / K-Health D-2 445명 14건
