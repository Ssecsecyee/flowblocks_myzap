# 멀티 워크플로 연결 설계

한 연결을 여러 워크플로에서 재사용한다. 연결에는 서비스별 계정 또는 워크스페이스와 비밀 참조를 저장하고, 각 블록에는 `connectionId`와 실행 대상을 저장한다. 토큰은 서버에서 관리하고, 워크플로 문서와 클라이언트 응답에는 포함하지 않는다.

| 서비스 | 연결 범위 | 블록에서 선택할 대상 |
| --- | --- | --- |
| Google Forms | Google 계정과 전용 Drive 폴더 하나 | 폴더 바로 아래에 있는 폼과 질문 |
| Notion | 워크스페이스별 내부 통합 | 통합에 공유된 데이터 소스와 제목·날짜 속성 |
| Slack | 워크스페이스별 앱 설치 | 봇이 참여한 채널과 메시지 템플릿 |

Google 폴더에 폼을 추가하면 설정 화면에서 선택할 수 있다. 워크플로에는 고른 `formId`를 저장하므로, 폴더에 새 폼을 넣는 동작만으로 자동화가 시작되지는 않는다. Notion 대상은 `dataSourceId`, Slack 대상은 `channelId`로 저장한다. 화면에는 이름을 표시하고 재실행에는 저장된 ID를 사용한다. Google Drive 목록 API 호출은 등록된 폴더의 직계 항목과 Google Forms MIME 유형으로 제한한다.

같은 Slack 워크스페이스에서 채널을 바꾸면 봇을 새 채널에 초대한 뒤 블록의 대상을 변경한다. 같은 Notion 워크스페이스에서 캘린더를 바꾸면 해당 데이터 소스를 통합에 공유한 뒤 블록의 대상과 속성 매핑을 변경한다. 다른 워크스페이스를 사용하려면 별도의 Slack 앱 설치 또는 Notion 내부 통합을 연결로 추가한다.

## 실행 모델

예약 함수가 활성 워크플로의 Forms 응답을 조회한다. Forms의 질문 ID로 응답을 매핑하고, Notion 페이지를 만든 뒤, 해당 URL을 Slack 메시지 입력으로 전달한다. 실행 기록은 워크플로 ID·폼 ID·응답 ID 조합으로 식별한다. 블록별 상태와 결과를 기록해서 Slack만 실패한 경우 저장된 Notion URL을 재사용한다. 예약 실행이 겹쳤을 때 같은 응답을 동시에 처리하지 않도록 실행 등록은 원자적으로 처리한다.

첫 검증은 샘플 입력으로 블록의 입력과 출력부터 확인한 뒤 테스트 대상으로 실제 전송한다. 현재 노트북은 `.env`에 지정된 단일 대상을 검증하며, Firebase에 배포된 `check_scheduler`는 실행 로그를 남기는 테스트 함수다. 멀티 워크플로 실행과 대상 목록 조회는 이 문서의 구현 범위다.

## 인증 정보와 대상 ID

| 서비스 | 인증 정보와 권한 | 설정에 저장할 값 |
| --- | --- | --- |
| Google | 기존 OAuth 클라이언트와 오프라인 실행용 refresh token. 응답 조회 `forms.responses.readonly`, 질문 조회 `forms.body.readonly`, 폴더 내 폼 목록 조회 `drive.metadata.readonly`. Drive API도 활성화하고 범위를 추가한 뒤 다시 동의한다. | Drive 폴더 ID, 폼 ID, 질문 ID |
| Notion | 기존 `myzap_test` 통합 토큰과 콘텐츠 읽기·삽입 권한. 기존 페이지 수정 블록을 추가할 때 콘텐츠 업데이트 권한을 사용한다. | 데이터 소스 ID, 속성 매핑 |
| Slack | 기존 FlowBlocks 봇 토큰과 `chat:write`. 공개 채널 목록에 `channels:read`, 비공개 채널 목록이 필요한 경우 `groups:read`를 추가하고 앱을 재설치한다. | 채널 ID |
| Firebase | 배포 계정은 Firebase CLI로 로그인한다. 배포 함수는 런타임 서비스 계정으로 Firestore와 필요한 Secret Manager 항목에 접근한다. | 프로젝트 ID `flowblocks-myzap` |

`drive.metadata.readonly`는 Google 계정이 접근할 수 있는 파일 메타데이터를 포함하는 범위다. 전용 폴더는 FlowBlocks의 조회 조건으로 적용한다. Google OAuth 앱이 외부 사용자용 `Testing` 상태라면 Forms 같은 범위로 발급한 refresh token이 7일 후 만료될 수 있으므로 상시 실행 전에 동의 화면 상태를 확인한다.

로컬 개발에는 `.env`와 기존 Google OAuth 파일을 사용한다. 클라우드 실행에는 Google의 오프라인 OAuth 자격 증명과 Notion·Slack 토큰을 Secret Manager에 등록하고 함수에 연결한다. 새 Firebase API 키나 서비스 계정 JSON은 이 배포 방식에 필요하지 않다.

- [Google OAuth 범위](https://developers.google.com/identity/protocols/oauth2/scopes) · [Google OAuth 토큰 만료](https://developers.google.com/identity/protocols/oauth2)
- [Notion 데이터 소스](https://developers.notion.com/guides/get-started/upgrade-guide-2025-09-03) · [Slack 채널 목록](https://docs.slack.dev/reference/methods/conversations.list/)
- [Firebase 함수의 비밀 설정](https://firebase.google.com/docs/functions/config-env)
