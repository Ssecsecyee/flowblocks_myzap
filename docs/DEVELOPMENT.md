# 개발 및 브랜치 운영

## 브랜치

이 저장소는 `main`과 `develop` 두 브랜치만 사용한다.

- `main`: 검토와 확인이 끝난 안정 버전
- `develop`: 일상 개발과 기능 통합
- 별도의 feature 브랜치는 만들지 않는다.
- 일반 변경은 `develop`에서 진행한다.
- 배포하거나 안정 버전을 만들 때 `develop`의 검토된 커밋을 `main`에 반영한다.

## 작업 흐름

1. `develop`에서 변경한다.
2. 변경 내용을 검토하고 필요한 경우 로컬에서 확인한다.
3. 기능이 안정되면 `develop`을 `main`에 병합한다.
4. 각 브랜치의 원격 추적 상태를 확인한 뒤 푸시한다.

## 개발 순서

1. 블록 정의와 공통 필드 타입
2. 캔버스에 트리거·액션 블록 배치 및 연결
3. Google Forms 연결과 응답 필드 목록 읽기
4. Notion 데이터베이스 속성 읽기 및 날짜 항목 생성
5. Slack 채널 선택 및 메시지 전송
6. Firebase 실행 기록, 중복 감지, 오류 표시

## 설정 및 보안

- OAuth 클라이언트 비밀과 토큰을 Git에 올리지 않는다.
- `.env`와 로컬 설정 파일은 저장소에서 제외하고 `.env.example`에는 변수 이름만 기록한다.
- Firebase 보안 규칙은 사용자별 워크플로와 실행 기록 접근을 제한한다.
- 로컬 개발에는 Firebase Emulator Suite를 우선 사용한다.

## 저장소 URL

`https://github.com/Ssecsecyee/flowblocks_myzap.git`
