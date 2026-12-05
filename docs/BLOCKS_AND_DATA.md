# 블록과 데이터 형식

## 블록 모델

블록은 `trigger` 또는 `action` 종류를 가진다. 각 커넥터는 블록의 설정 화면에 표시할 필드 정의, 입력 검증, API 변환 코드를 제공한다. Firestore에는 API 고유 페이로드 대신 블록 설정과 필드 연결식을 저장한다.

## 공통 이벤트 봉투

```json
{
  "eventId": "forms:FORM_ID:RESPONSE_ID",
  "source": {
    "app": "google_forms",
    "event": "response_submitted",
    "accountId": "connected-account-id"
  },
  "occurredAt": "2026-12-05T10:30:00Z",
  "data": {
    "formId": "FORM_ID",
    "responseId": "RESPONSE_ID",
    "answers": {
      "이름": { "type": "text", "value": "홍길동" },
      "희망 날짜": { "type": "date", "value": "2026-12-10" },
      "신청 항목": { "type": "choice", "value": "상담" }
    }
  }
}
```

폼의 질문 제목은 화면 표시용 이름이다. 내부 연결 안정성을 위해서는 질문 제목뿐 아니라 Google Forms의 item/question ID도 보관한다. 질문이 바뀌거나 이름이 겹쳐도 잘못 연결되지 않게 하기 위함이다.

## 필드 카테고리

MVP에서 우선 지원할 공통 형식:

- `text`: 짧은 문자열
- `long_text`: 긴 답변
- `email`: 이메일 주소
- `number`: 숫자 또는 평점
- `date`: 날짜
- `datetime`: 날짜와 시간
- `choice`: 단일 선택
- `multi_choice`: 여러 선택
- `boolean`: 참/거짓
- `url`: URL
- `file`: 파일 참조 또는 다운로드 정보

커넥터가 출력 필드의 이름, 타입, 설명, 예시 값을 제공하고 편집기가 이를 분류해 표시한다. 앱별 응답 구조는 커넥터 안에서 공통 타입으로 변환한다.

## 워크플로 설정 예시

```json
{
  "name": "폼 신청 알림",
  "enabled": false,
  "trigger": {
    "id": "trigger-1",
    "app": "google_forms",
    "event": "response_submitted",
    "config": { "formId": "FORM_ID" }
  },
  "steps": [
    {
      "id": "notion-1",
      "app": "notion",
      "action": "create_database_item",
      "input": {
        "databaseId": "NOTION_DATABASE_ID",
        "mapping": {
          "title": { "from": "trigger.data.answers.이름.value" },
          "date": { "from": "trigger.data.answers.희망 날짜.value" },
          "description": { "from": "trigger.data.answers.신청 항목.value" }
        }
      }
    },
    {
      "id": "slack-1",
      "app": "slack",
      "action": "send_message",
      "input": {
        "channelId": "SLACK_CHANNEL_ID",
        "textTemplate": "{{trigger.data.answers.이름.value}}님의 신청이 등록됐습니다. {{steps.notion-1.pageUrl}}"
      }
    }
  ]
}
```

`{{...}}` 표현은 편집기에서 필드 토큰으로 표시한다. 실제 실행 전에 경로 존재 여부와 타입이 대상 입력 형식과 호환되는지 검증한다.

## 실행 기록 예시

```json
{
  "runId": "run-id",
  "workflowId": "workflow-id",
  "eventId": "forms:FORM_ID:RESPONSE_ID",
  "status": "running",
  "steps": {
    "notion-1": { "status": "succeeded", "pageId": "page-id", "pageUrl": "https://notion.so/..." },
    "slack-1": { "status": "pending" }
  },
  "startedAt": "2026-12-05T10:30:02Z",
  "finishedAt": null
}
```
