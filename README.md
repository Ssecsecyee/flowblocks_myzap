# FlowBlocks MyZap

개인용 블록 기반 자동화 도구입니다. Google Forms의 응답을 Firebase에서 받아 Notion 데이터베이스의 캘린더 항목으로 만들고, Slack에 알림을 보냅니다.

## 첫 번째 자동화 흐름

`Google Forms 새 응답 → Notion 캘린더 항목 만들기 → Slack 메시지 보내기`

Firebase는 서비스 사이의 라우터이자 실행 상태 저장소입니다. 각 연동은 서비스의 공식 API와 인증 절차를 사용합니다.

## 제품 방향

- 사용자가 트리거와 액션 블록을 캔버스에 배치해 자동화를 구성합니다.
- 블록을 선택하면 해당 서비스의 데이터 항목과 입력 형식을 보여줍니다.
- 이전 블록의 출력 필드를 다음 블록의 입력에 연결합니다.
- 커넥터를 추가할 수 있도록 공통 이벤트와 액션 인터페이스를 사용합니다.

## 문서

- [제품 범위와 MVP](docs/PRODUCT_SCOPE.md)
- [아키텍처](docs/ARCHITECTURE.md)
- [블록과 데이터 형식](docs/BLOCKS_AND_DATA.md)
- [초기 커넥터 명세](docs/CONNECTORS.md)
- [개발 및 브랜치 운영](docs/DEVELOPMENT.md)

## 저장소 브랜치

- `main`: 검토가 끝난 안정 버전
- `develop`: 다음 변경을 통합하는 개발 버전

초기 원격 저장소: https://github.com/Ssecsecyee/flowblocks_myzap
