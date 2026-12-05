# Flowblocks MyZap

개인용 Zapier 대체 자동화 프로젝트입니다. 첫 흐름은 **Google Forms → Firebase Firestore → Notion 캘린더 → Slack**입니다.

## 브랜치

- `main`: 안정화된 버전
- `develop`: 기능 개발 및 통합

## 개발 환경 준비 (Anaconda)

프로젝트 전용 Conda 환경은 `environment.yml`에 정의되어 있습니다. Python 3.11을 사용하며, Jupyter 및 연동 라이브러리 목록은 `requirements.txt`에서 관리합니다.

```bash
conda env create -f environment.yml
conda activate flowblocks-myzap
python -m pip install -r requirements.txt
python -m ipykernel install --user --name flowblocks-myzap --display-name "Python (flowblocks-myzap)"
jupyter lab
```

노트북을 열면 커널을 **Python (flowblocks-myzap)**으로 선택합니다. 이미 환경을 만든 뒤 의존성 파일을 수정했다면 아래 명령으로 반영합니다.

```bash
conda activate flowblocks-myzap
python -m pip install -r requirements.txt
```

## Firebase와 외부 서비스 설정

1. `.env.example`을 복사해 `.env`를 만들고 각 서비스의 테스트용 인증 정보를 입력합니다.
2. `.env`나 OAuth 토큰, 서비스 계정 키 파일은 Git에 올리지 않습니다.
3. Firestore Emulator를 사용하려면 Firebase CLI가 별도로 설치되어 있어야 합니다.

```bash
firebase emulators:start --only firestore --project demo-flowblocks
```

먼저 `notebooks/01_google_forms.ipynb`부터 순서대로 실행합니다. Notion 쓰기, Slack 메시지 게시, 외부 API 호출 셀은 실제 데이터를 변경할 수 있으므로 테스트 계정/채널에서 실행합니다.

## 폴더 구성

```text
docs/                  제품 범위, 아키텍처, 커넥터 및 데이터 계약 문서
notebooks/             단계별 연동 검증 노트북 (01~05)
src/flowblocks/         이벤트 모델, 커넥터, Firestore, 라우터
scripts/               노트북 생성 등 보조 스크립트
environment.yml        Conda 환경과 Python 버전
requirements.txt       Python 라이브러리 목록
```

## 노트북 안내

| 파일 | 내용 |
| --- | --- |
| `01_google_forms.ipynb` | Google Forms 응답 읽기 |
| `02_normalize_and_map.ipynb` | 폼 응답을 공통 이벤트 형식으로 변환 |
| `03_notion_calendar.ipynb` | Notion 캘린더 연결과 테스트 페이지 작성 |
| `04_slack_message.ipynb` | 테스트 채널에 Slack 메시지 게시 |
| `05_firebase_router.ipynb` | 이벤트를 Firestore에 저장하고 Notion/Slack으로 전달 |

첫 버전은 Google Forms 입력을 받아 공통 이벤트로 변환한 다음 목적지에 전달하는 최소 흐름입니다. 추후 커넥터와 블록을 단계적으로 추가합니다.
