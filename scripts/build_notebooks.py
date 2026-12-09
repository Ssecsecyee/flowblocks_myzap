"""Generate clean, output-free Jupyter notebooks for the first prototype."""
import json
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def md(source):
    cell_id = hashlib.sha1(("markdown\0" + source).encode("utf-8")).hexdigest()[:8]
    return {"cell_type": "markdown", "id": cell_id, "metadata": {}, "source": source.splitlines(keepends=True)}


def code(source):
    cell_id = hashlib.sha1(("code\0" + source).encode("utf-8")).hexdigest()[:8]
    return {"cell_type": "code", "execution_count": None, "id": cell_id, "metadata": {}, "outputs": [], "source": source.splitlines(keepends=True)}


def notebook(cells):
    return {"cells": cells, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python", "version": "3.11+"}}, "nbformat": 4, "nbformat_minor": 5}


setup = code('''from pathlib import Path
import os, sys
from dotenv import load_dotenv
START = Path.cwd().resolve()
ROOT = None
for base in (START, *START.parents):
    for candidate in (base, base / "flowblocks_myzap"):
        if (candidate / "environment.yml").is_file() and (candidate / "src" / "flowblocks").is_dir():
            ROOT = candidate.resolve()
            break
    if ROOT is not None:
        break
if ROOT is None:
    raise FileNotFoundError("Flowblocks 프로젝트 루트(environment.yml)를 찾지 못했습니다.")
sys.path.insert(0, str(ROOT / "src"))
os.chdir(ROOT)
load_dotenv(ROOT / ".env", override=True)
print("Project:", ROOT)
''')

books = {
"01_google_forms.ipynb": [
md("""# 01 · Google Forms 응답 읽기

첫 블록은 Google Form의 제출 응답을 읽습니다. 이 단계는 응답을 수정하지 않습니다. Forms API는 `questionId` 기준으로 답을 주므로, 다음 노트북에서 사람이 읽을 이름으로 매핑합니다.

## 처음 실행 전

1. Google Cloud에서 Forms API를 켜고 OAuth 데스크톱 클라이언트 JSON을 내려받아 프로젝트 루트에 `credentials.json`으로 둡니다.
2. `.env.example`을 `.env`로 복사하고 `GOOGLE_FORM_ID`를 채웁니다.
3. 첫 API 호출 시 브라우저에서 본인 계정으로 승인합니다. OAuth 토큰은 `token.json`에 생기며 Git에서 제외됩니다.

공식 API: [Google Forms responses.list](https://developers.google.com/workspace/forms/api/reference/rest/v1/forms.responses/list)
"""), setup,
code('''from flowblocks.connectors.google_forms import get_forms_service, list_responses

form_id = os.getenv("GOOGLE_FORM_ID", "")
if not form_id:
    raise ValueError(".env의 GOOGLE_FORM_ID를 먼저 설정하세요.")
service = get_forms_service()
responses = list_responses(form_id, service=service, page_size=100)
len(responses), responses[0].keys() if responses else "아직 제출 응답이 없습니다"
'''),
code('''# 응답자의 개인 정보가 화면에 노출되지 않도록 일부 필드만 확인합니다.
sample = responses[0] if responses else None
if sample:
    {"responseId": sample.get("responseId"), "lastSubmittedTime": sample.get("lastSubmittedTime"),
     "answer_question_ids": list(sample.get("answers", {}).keys())}
'''),
md("다음 단계: 질문 ID를 `02_normalize_and_map.ipynb`의 `QUESTION_MAP`에 연결합니다. 파일 업로드 답변은 Drive 파일 ID만 내려오므로, 파일 콘텐츠 접근은 별도 권한 단계로 둡니다.")
],
"02_normalize_and_map.ipynb": [
md("""# 02 · 폼 응답을 공통 이벤트로 바꾸기

각 서비스의 데이터 모양을 곧바로 서로 전달하지 않고, Flowblocks 공통 이벤트 봉투(`FlowEvent`)로 바꿉니다. 아래 예시는 샘플 데이터만 사용합니다. 실제 질문 ID를 확인했다면 `QUESTION_MAP`을 수정하세요.
"""), setup,
code('''from flowblocks.engine.normalize import make_event
from pprint import pprint

# Google Forms에서 받은 질문 ID를 안정적인 내부 필드명에 매핑합니다.
QUESTION_MAP = {"question-id-name": "name", "question-id-date": "event_date", "question-id-note": "note"}
sample_response = {
    "responseId": "sample-response-001",
    "createTime": "2026-12-05T00:00:00Z",
    "lastSubmittedTime": "2026-12-05T00:00:00Z",
    "answers": {
        "question-id-name": {"textAnswers": {"answers": [{"value": "샘플 일정"}]}},
        "question-id-date": {"textAnswers": {"answers": [{"value": "2026-12-10"}]}},
        "question-id-note": {"textAnswers": {"answers": [{"value": "테스트용 이벤트"}]}}
    }
}
event = make_event("sample-form", sample_response, QUESTION_MAP)
pprint(event.to_dict())
'''),
code('''# 실제 폼 응답을 정규화하려면 01 노트북에서 responses를 읽은 뒤 실행합니다.
# event = make_event(form_id, responses[0], QUESTION_MAP)
# event.to_dict()
'''),
md("이벤트 ID는 폼 ID와 응답 ID 조합으로 만들어 같은 응답을 다시 인식할 수 있게 했습니다. 다음 단계는 이 이벤트를 Notion 일정 속성에 매핑하는 것입니다.")
],
"03_notion_calendar.ipynb": [
md("""# 03 · Notion 캘린더에 페이지 만들기

Notion 캘린더는 데이터베이스의 날짜 속성을 캘린더 뷰로 보여주는 구조입니다. 먼저 데이터 소스 속성 이름을 읽고, 내 데이터베이스의 제목/날짜 속성 이름을 아래 변수에 지정합니다. API 연결에 해당 데이터베이스를 공유해야 합니다.

## Notion 연결 설정

1. 프로젝트 루트의 `.env`에 `NOTION_TOKEN`과 `NOTION_DATA_SOURCE_ID`를 저장하세요. 토큰은 노트북에 붙여넣거나 Git에 올리지 마세요.
2. Notion의 **데이터 소스 관리 → 데이터 소스 ID 복사**에서 ID를 가져오세요. URL의 `v=`는 보기 ID입니다.
3. 데이터베이스 페이지의 **··· → 연결**에서 토큰을 발급한 통합을 추가하세요. 속성 조회에는 콘텐츠 읽기, 일정 생성에는 콘텐츠 삽입 권한이 필요합니다.
4. 설정 셀부터 실행해 `title`과 `date` 속성 이름을 확인하고 `TITLE_PROPERTY`, `DATE_PROPERTY`를 맞추세요. `.env` 값을 바꿨다면 커널을 재시작하고 위부터 실행하세요.

기본값은 안전하게 조회만 합니다. 실제 페이지를 만들려면 `CREATE_TEST_PAGE = True`로 바꾸세요. 공식 API: [Retrieve a data source](https://developers.notion.com/reference/retrieve-a-data-source)
"""), setup,
code('''from flowblocks.connectors.notion import NotionClient

required_keys = ("NOTION_TOKEN", "NOTION_DATA_SOURCE_ID")
settings = {key: os.getenv(key, "").strip() for key in required_keys}
missing_keys = [key for key, value in settings.items() if not value]
if missing_keys:
    raise ValueError(f"프로젝트 루트의 .env에 다음 값을 설정하세요: {', '.join(missing_keys)}")

notion = NotionClient(token=settings["NOTION_TOKEN"])
data_source_id = settings["NOTION_DATA_SOURCE_ID"]
schema = notion.retrieve_data_source(data_source_id)
{name: prop.get("type") for name, prop in schema.get("properties", {}).items()}
'''),
code('''# 아래 두 이름을 위에서 출력된 스키마의 실제 속성 이름으로 바꾸세요.
TITLE_PROPERTY = "회의 이름"
DATE_PROPERTY = "날짜"
CREATE_TEST_PAGE = False

test_title = "Flowblocks 테스트 일정"
test_date = "2026-12-10"
properties = {
    TITLE_PROPERTY: notion.title(test_title),
    DATE_PROPERTY: notion.date(test_date),
}
if CREATE_TEST_PAGE:
    created_page = notion.create_page(data_source_id, properties)
    {"id": created_page.get("id"), "url": created_page.get("url")}
else:
    print("조회만 완료했습니다. 테스트 페이지 생성은 CREATE_TEST_PAGE=True로 바꾸세요.")
'''),
md("실제 이벤트에서 일정 제목/날짜/설명을 가져오려면 02 노트북에서 만든 `event.data['answers']`에 해당하는 내부 필드를 사용합니다. 다음 단계는 Slack 테스트 메시지입니다.")
],
"04_slack_message.ipynb": [
md("""# 04 · Slack 채널에 테스트 메시지 보내기

Slack 앱의 Bot Token에 `chat:write` 권한을 부여하고 테스트 워크스페이스에 설치합니다. 채널 ID(이름이 아닌 ID)를 `.env`에 저장합니다. 메시지 전송은 외부에 실제로 게시되는 동작이므로 기본값은 미실행입니다.

공식 API: [chat.postMessage](https://api.slack.com/methods/chat.postMessage)
"""), setup,
code('''from flowblocks.connectors.slack import post_message

channel_id = os.getenv("SLACK_CHANNEL_ID", "")
print("Slack channel configured:", bool(channel_id))
'''),
code('''SEND_TEST_MESSAGE = False  # 확인 후 True로 바꾸면 채널에 실제 게시됩니다.
if SEND_TEST_MESSAGE:
    if not channel_id or not os.getenv("SLACK_BOT_TOKEN"):
        raise ValueError("실제 전송에는 SLACK_CHANNEL_ID와 SLACK_BOT_TOKEN 설정이 필요합니다.")
    result = post_message(channel_id, "Flowblocks 테스트: Google Forms → Notion → Slack 연결 확인")
    {"channel": result.get("channel"), "ts": result.get("ts")}
else:
    print("메시지는 전송하지 않았습니다. 전송하려면 SEND_TEST_MESSAGE=True로 바꾸세요.")
'''),
md("연동 전용 테스트 채널에서 먼저 확인하세요. 다음 노트북에서는 각 실행 단계와 성공/실패 상태를 로컬 Firestore Emulator에 기록합니다.")
],
"05_firebase_router.ipynb": [
md("""# 05 · Firebase 라우터로 전체 흐름 연결

첫 전체 경로는 **Google Forms 응답 → 공통 이벤트 → Firestore → Notion 페이지 → Slack 알림 → Firestore 실행 상태 갱신**입니다.

먼저 로컬 Firestore Emulator를 띄우세요: `firebase emulators:start --only firestore --project demo-flowblocks`. 이 노트북은 Emulator 환경 변수가 없으면 연결을 거부하므로 실제 Firebase 프로젝트를 실수로 쓰지 않게 했습니다. 처음에는 샘플 이벤트와 가짜 커넥터로 라우팅을 확인합니다. 실제 API 작업은 `RUN_EXTERNAL_ACTIONS=True`로 바꾼 뒤에만 실행됩니다.
"""), setup,
code('''from flowblocks.engine.normalize import make_event
from flowblocks.engine.router import run_event
from flowblocks.storage.firestore import get_firestore_client, get_run
from flowblocks.connectors.notion import NotionClient
from flowblocks.connectors.slack import post_message

# Emulator 외의 Firebase 환경에는 연결되지 않습니다.
os.environ.setdefault("FIRESTORE_EMULATOR_HOST", "127.0.0.1:8080")
os.environ.setdefault("FIREBASE_PROJECT_ID", "demo-flowblocks")
db = get_firestore_client()
'''),
code('''sample = {
    "responseId": "router-demo-001", "lastSubmittedTime": "2026-12-05T00:00:00Z",
    "answers": {
        "q_title": {"textAnswers": {"answers": [{"value": "Flowblocks 라우터 데모"}]}},
        "q_date": {"textAnswers": {"answers": [{"value": "2026-12-10"}]}},
        "q_note": {"textAnswers": {"answers": [{"value": "로컬 실행 기록 확인"}]}}
    }
}
event = make_event("demo-form", sample, {"q_title":"title", "q_date":"event_date", "q_note":"note"})
RUN_EXTERNAL_ACTIONS = False

if RUN_EXTERNAL_ACTIONS:
    notion_client = NotionClient()
    source_id = os.getenv("NOTION_DATA_SOURCE_ID", "")
    title_prop, date_prop = "회의 이름", "날짜"  # Notion 데이터 소스 속성명
    def notion_step(evt):
        answers = evt["data"]["answers"]
        return notion_client.create_page(source_id, {
            title_prop: notion_client.title(str(answers["title"][0])),
            date_prop: notion_client.date(str(answers["event_date"][0]))
        })
    def slack_step(evt, page):
        answers = evt["data"]["answers"]
        msg = f"새 일정: {answers['title'][0]} ({answers['event_date'][0]})\\nNotion: {page.get('url','')}"
        return post_message(os.environ["SLACK_CHANNEL_ID"], msg)
else:
    def notion_step(evt): return {"id":"dry-run-page", "url":"https://notion.so/"}
    def slack_step(evt, page): return {"ts":"dry-run-message"}

run = run_event(db, event, notion_step, slack_step)
run
'''),
code('''# 실행 상태가 Emulator에 기록되었는지 확인합니다.
get_run(db, run["run_id"])
'''),
md("""## 현재 프로토타입의 경계

- 이벤트와 실행 상태 저장, 단계별 성공/실패 표시는 구현했습니다.
- 외부 서비스 호출과 Firestore 저장은 하나의 원자적 트랜잭션이 아닙니다. 중간 실패 후 재실행할 때 중복 페이지/메시지를 막는 재시도·중복 방지 처리는 다음 개선 단계입니다.
- 처음에는 샘플 이벤트 + Emulator + `RUN_EXTERNAL_ACTIONS=False`로 확인하고, 각 커넥터 노트북에서 개별 연결을 확인한 뒤 실제 전송을 켜세요.
""")
]
}

for filename, cells in books.items():
    (ROOT / "notebooks").mkdir(exist_ok=True)
    (ROOT / "notebooks" / filename).write_text(json.dumps(notebook(cells), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote notebooks/{filename}")
