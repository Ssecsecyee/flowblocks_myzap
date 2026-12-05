# Flowblocks MyZap

개인용 블록 기반 자동화 도구 프로토타입입니다. 첫 흐름은 **Google Forms → Firebase Firestore 라우터 → Notion 캘린더 → Slack**입니다.

## 개발 브랜치

- `main`: 문서와 확인된 안정 버전
- `develop`: 기능 구현 및 노트북 검증

## 첫 실습 경로

1. Python 가상환경을 만들고 `pip install -r requirements.txt`를 실행합니다.
2. `.env.example`을 `.env`로 복사해 연동 설정을 채웁니다. 토큰, OAuth 파일, 서비스 계정 키는 커밋하지 않습니다.
3. Firestore Emulator를 실행합니다: `firebase emulators:start --only firestore --project demo-flowblocks`
4. `notebooks/01_google_forms.ipynb`부터 순서대로 실행합니다. Notion 페이지 생성, Slack 게시, 외부 API 라우팅은 각 노트북에서 기본적으로 꺼져 있습니다.

JupyterLab 실행 명령: `jupyter lab`

## 디렉터리 구조

```text
docs/                  제품·아키텍처·커넥터 설계
notebooks/             연동별 확인 노트북 (01 → 05)
src/flowblocks/         이벤트 모델, 커넥터, Firestore, 라우터
scripts/               노트북 생성 보조 스크립트
```

## 노트북 순서

| 파일 | 확인 내용 |
| --- | --- |
| `01_google_forms.ipynb` | OAuth로 폼 응답 읽기 |
| `02_normalize_and_map.ipynb` | 질문 ID를 내부 필드로 바꾸고 공통 이벤트 생성 |
| `03_notion_calendar.ipynb` | Notion 데이터 소스 구조 확인 및 테스트 페이지 생성 |
| `04_slack_message.ipynb` | 테스트 채널에 메시지 게시 |
| `05_firebase_router.ipynb` | 이벤트·실행 상태 저장, Notion → Slack 라우팅 |

현재 Google Forms 입력은 응답 목록을 가져오는 방식입니다. 새 응답을 자동으로 받는 구독, 재시도, 중복 실행 방지는 다음 개발 단계에서 구현합니다.
