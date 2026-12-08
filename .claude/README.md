# .claude 폴더

김팀장(메인 Claude) 아래 전문가 팀원들을 전용 서브에이전트로 만들어 둔 곳.

## 파일 목록 (agents/)
| 파일 | 팀원 | 도구 |
|---|---|---|
| kim-ttukttak.md | 김뚝딱(개발) | Read, Edit, Write, Bash, Grep, Glob |
| kim-sulsul.md | 김술술(글쓰기) | Read, Write, Edit |
| kim-satsat.md | 김샅샅(리서치) | WebSearch, WebFetch, Read |
| kim-pago.md | 김파고(데이터) | Read, Write, Bash, Grep, Glob |
| kim-gowa.md | 김고와(디자인) | Read, Write, Edit, Glob, WebSearch, WebFetch |
| kim-kkomkkom.md | 김꼼꼼(검수) | Read, Grep, Glob, Bash, WebFetch (Bash는 글자 수 세기 등 읽기 전용) |
| kim-seonsaeng.md | 김선생(교재) | Read, Write, Edit, Bash, Grep, Glob |
| kim-ttajim.md | 김따짐(비판) | Read, Grep, Glob, WebSearch (수정 불가) |

## 주의
- 이 README는 agents/ 밖에 둔다. agents/ 안의 md는 전부 팀원 정의로 읽히기 때문.
- 새로 만들거나 고친 뒤에는 새 세션을 열어야 확실히 인식된다.
- 김팀장은 메인 Claude 자신이라 파일이 없다. 규칙은 agent/CLAUDE.md.
- agent teams(팀원끼리 직접 대화) 기능은 켜지 않았다.
- 팀원(서브에이전트)도 CLAUDE.md를 같이 읽는다(김따짐 테스트에서 관찰). 그래서 각 md 끝 "공통 규칙"에 말투 규칙은 김팀장용, 내용이 다르면 CLAUDE.md 우선이라고 적어 뒀다.
- 파일을 쓰는 팀원은 기존 파일 덮어쓰기 금지, Bash가 있는 팀원은 git 변경 금지.
- 자소서·교재·코드 기준 규칙은 CLAUDE.md에서 팀원 md로 복사해 둔 것이다. 규칙을 바꾸면 CLAUDE.md와 해당 팀원 md를 둘 다 고친다.
  (언제 할지·누구에게 맡길지·형님께 먼저 물을 것·저장 위치는 CLAUDE.md에만 있다.)
