# 마음장부 QA — Appium 자동화 테스트 (Android)

경조사 장부 앱 [마음장부](https://github.com/cwi112/app-maeum-book)를 실제 에뮬레이터에서 자동으로 조작해 확인하는 테스트입니다. Python + pytest + Appium(UiAutomator2)으로 만들었고, 화면별 조작을 페이지 객체로 나눴습니다.

테스트 케이스(102개)는 엑셀로 따로 관리합니다. 자동화 시나리오는 그 테스트 케이스 중 반복 확인이 필요한 것부터 옮겼습니다.

## 자동화한 시나리오

| 테스트 | 확인하는 것 |
|---|---|
| `test_보낸기록_추가하면_목록에_보인다` | 보내요 기록을 추가하면 "기록했어요" 알림이 뜨고 목록에 이름이 보인다 |
| `test_이름없이_저장하면_저장되지_않는다` | 필수 값(이름)을 비우고 저장하면 안내 문구가 뜨고 입력 화면에 남는다 |

## 실행 결과

Android 에뮬레이터(Pixel 7 Pro)에서 실행한 화면입니다. 테스트 코드가 직접 누르고 입력합니다.

| 보낸 기록 추가 → 목록에 표시 | 이름 없이 저장 → 막힘 |
|:---:|:---:|
| <img src="docs/images/add_entry.gif" width="240" alt="보낸 기록을 추가하면 기록했어요 알림이 뜨는 테스트 화면"> | <img src="docs/images/empty_name.gif" width="240" alt="이름 없이 저장하면 이름을 입력해 주세요 안내가 뜨는 테스트 화면"> |

pytest-html 보고서입니다 (2개 통과, 2026-12-04).

<img src="docs/images/report.png" width="720" alt="테스트 2개가 모두 통과한 pytest-html 보고서">

## 왜 Appium인가

마음장부는 Flutter 앱이라 Flutter에 들어 있는 통합 테스트(`integration_test`)로도 같은 시나리오를 자동화할 수 있었습니다. 그래도 Appium을 고른 이유는 QA 입장에서 테스트하고 싶었기 때문입니다.

| | Flutter 통합 테스트 | Appium |
|---|---|---|
| 테스트 위치 | 앱 프로젝트 안 (Dart) | 앱과 분리된 별도 저장소 (Python) |
| 필요한 것 | 앱 소스 | 설치할 APK만 |
| 조작 방식 | 앱 내부에서 위젯을 직접 조작 | 사용자처럼 화면 바깥에서 누르고 입력 |
| 앱 밖 화면 (권한 창, 외부 로그인, 다른 앱) | 기본 기능으로는 다루기 어려움 | 다룰 수 있음 |
| 다른 앱에 적용 | Flutter 앱만 | Android·iOS, 네이티브·하이브리드 앱 |

- 소스를 모르는 앱도 같은 방법으로 자동화할 수 있어야 한다고 생각했습니다. 이 저장소는 앱 코드를 가져오지 않고, APK 파일 하나(`MAEUM_BOOK_APK`)로 테스트합니다.
- 화면 요소는 앱에 붙여 둔 자동화용 ID로 찾습니다. ID가 없어도 화면 글자로 찾을 수는 있지만, 문구가 바뀌면 테스트가 깨집니다. 그래서 실무처럼 개발 쪽에 ID를 붙여 달라고 요청하는 방식을 택했고, 이 앱에서는 직접 붙였습니다.
- 앱 저장소의 단위·위젯 테스트(Flutter)는 개발 단계의 로직 확인을, 이 저장소의 Appium 테스트는 설치된 앱을 사용자 흐름대로 확인하는 일을 맡도록 나눴습니다.

## 폴더

```
qa-maeum-book/
├─ conftest.py          앱 연결/종료 (모든 테스트 공통 준비·정리)
├─ pytest.ini           pytest 실행 설정 (보고서 위치 등)
├─ requirements.txt     필요한 Python 패키지
├─ pages/               화면별 조작 모음 — "어떻게 누르나"
│  ├─ base_page.py      공통: 찾기 · 누르기 · 입력 · 글자 읽기
│  ├─ login_page.py
│  ├─ ledger_page.py
│  └─ entry_form_page.py
├─ tests/               시나리오 — "무엇을 확인하나"
│  └─ test_add_entry.py
├─ tools/
│  └─ make_gif.py       테스트 녹화(mp4) → README용 GIF
└─ docs/images/         README에 넣은 실행 결과 화면
```

## 실행

이 저장소와 앱 저장소(`app-maeum-book`)를 같은 폴더 안에 나란히 받아 둔다고 가정합니다.

1. 앱 저장소 폴더에서 디버그 APK 빌드: `fvm flutter build apk --debug --dart-define-from-file=.env`
2. 창 하나에서 Appium 서버 실행: `appium`
3. 다른 창에서 이 저장소 폴더로 이동한 뒤
   - 처음 한 번: `py -m venv .venv` → `.venv\Scripts\python -m pip install -r requirements.txt`
   - 실행: `.venv\Scripts\python -m pytest`
4. 결과: `reports/report.html`

에뮬레이터가 꺼져 있으면 Appium이 켭니다. 테스트마다 앱 데이터를 지우고 새로 시작합니다.

| 환경 변수 | 기본값 | 바꿀 때 |
|---|---|---|
| `MAEUM_BOOK_APK` | `../app-maeum-book/build/app/outputs/flutter-apk/app-debug.apk` | APK를 다른 곳에 두었을 때 |
| `APPIUM_AVD` | `Pixel_7_Pro` | 다른 에뮬레이터를 쓸 때 (`emulator -list-avds`로 이름 확인) |
| `APPIUM_UDID` | 없음 | 이미 켜져 있는 기기에 바로 붙을 때 (`adb devices`의 번호, 예: `emulator-5554`) |
| `RECORD_SCREEN` | 없음 | `1`이면 테스트마다 화면을 녹화해 `reports/videos/`에 저장 |

### 실행 결과 화면 다시 만들기

1. 녹화하며 실행: PowerShell에서 `$env:RECORD_SCREEN="1"; .venv\Scripts\python -m pytest`
2. 처음 한 번: `.venv\Scripts\python -m pip install -r tools\requirements.txt`
3. GIF 만들기: `.venv\Scripts\python tools\make_gif.py` → `docs/images/`에 저장됨 (파일 이름은 `make_gif.py`의 `GIF_NAMES`)

## 화면 요소 이름(ID)은 어디서 보나

| 방법 | 언제 |
|---|---|
| 앱 코드 `lib/core/define/test_ids.dart` | 이름 목록 전체. `TestIds.formSave` → `'form_save'` 문자열이 그대로 ID |
| 앱 코드에서 `.testId(TestIds.xxx)` 검색 | 그 ID가 어느 화면의 어떤 위젯에 붙었는지 |
| Appium Inspector | 실제 화면에 지금 무엇이 있는지. 요소를 클릭하면 오른쪽에 `resource-id`, `content-desc`, `clickable`이 보인다 |
| `adb shell uiautomator dump /sdcard/ui.xml` → `adb pull /sdcard/ui.xml` | Inspector 없이 지금 화면 구조를 XML 파일로 |
| 코드에서 `print(driver.page_source)` | 테스트 도중 특정 순간의 화면 구조 |

ID에 번호·값이 붙는 것도 있습니다: 경조사 종류 칩 `form_event_type_1` (번호는 앱 코드 `lib/data/database/tables/event_types_table.dart`), 금액 버튼 `form_amount_add_50000`.

## Flutter 앱을 자동화하며 겪은 것

- `AppiumBy.ID`로는 요소를 찾지 못했습니다. Flutter는 resource-id를 `login_guest`처럼 그대로 노출하는데, `AppiumBy.ID`는 앞에 `패키지명:id/`를 붙여 찾기 때문입니다. 그래서 XPath `//*[@resource-id="login_guest"]`로 찾도록 했습니다 (`base_page.py`의 `_by`).
- 화면 글자는 `text`가 아니라 `content-desc`에 들어 있었습니다 → `//*[contains(@content-desc, "홍길동")]`.
- 버튼은 ID가 붙은 상자 안쪽에 실제 `Button`이 있었습니다 (상자는 `clickable=false`). 같은 자리라서 상자를 눌러도 버튼이 눌립니다.
- 입력 칸은 ID가 `EditText`에 바로 붙어 있습니다. 칸을 누르면 키보드가 올라오며 화면이 다시 그려져, 찾아 둔 요소가 사라지는 일이 있었습니다(`StaleElementReferenceException`). 그래서 누른 뒤 다시 찾도록 했습니다.
- 키보드가 아래쪽 버튼을 가리면 그 요소가 화면 구조에서 아예 빠졌습니다. 그래서 누르기 전에 키보드를 내립니다.

## 새 테스트를 짤 때 순서

1. 수동으로 시나리오를 한 번 해 보며 테스트 케이스 엑셀의 단계를 확인한다.
2. Inspector로 각 화면의 ID를 확인한다. 없으면 앱 코드에 `.testId(...)`를 붙인다 (`test_ids.dart`에 이름 추가).
3. 필요한 조작을 `pages/`에 함수로 만든다 (화면 하나 = 클래스 하나).
4. `tests/`에 `test_`로 시작하는 함수로 준비 → 실행 → 확인(`assert`) 순서로 쓴다.
5. 실패하면 오류 맨 아래 `E  ...` 줄과 우리 파일 줄 번호(`tests\...py:15`, `pages\...py:33`)를 본다.

## 참고 자료

| 무엇 | 어디 |
|---|---|
| Appium 전체 문서 | https://appium.io/docs/en/latest/ |
| UiAutomator2 드라이버 (접속 설정 항목 전체) | https://github.com/appium/appium-uiautomator2-driver |
| Python 클라이언트 (예제 코드) | https://github.com/appium/python-client |
| 기다리기(`WebDriverWait`)·조건(`expected_conditions`) | https://www.selenium.dev/documentation/webdriver/waits/ |
| 오류 종류별 해결 | https://www.selenium.dev/documentation/webdriver/troubleshooting/errors/ |
| XPath 문법 | https://developer.mozilla.org/ko/docs/Web/XML/XPath |
| pytest (fixture, assert) | https://docs.pytest.org/ |
| Appium Inspector | https://github.com/appium/appium-inspector |
