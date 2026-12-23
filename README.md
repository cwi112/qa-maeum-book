# 마음장부 QA 자동화

경조사 장부 앱 [마음장부](https://github.com/cwi112/app-maeum-book)를 Android 에뮬레이터에서 자동으로 조작해 확인하는 테스트입니다.

| 보낸 기록 추가 → 목록에 표시 | 이름 없이 저장 → 막힘 |
|:---:|:---:|
| <img src="docs/images/add_entry.gif" width="240" alt="보낸 기록을 추가하는 테스트 화면"> | <img src="docs/images/empty_name.gif" width="240" alt="이름 없이 저장하면 안내가 뜨는 테스트 화면"> |

## 사용 기술

Python, pytest, Appium(UiAutomator2), pytest-html

## 특징

- 앱 소스 없이 APK 파일만으로 테스트합니다.
- 화면별 조작(`pages/`)과 확인할 내용(`tests/`)을 나눴습니다.
- 문구가 바뀌어도 깨지지 않게 자동화용 ID로 화면 요소를 찾습니다.
- 결과는 HTML 보고서로 남습니다. ([보고서 화면](docs/images/report.png))

## 실행

앱 저장소에서 디버그 APK를 만들고 `appium` 서버를 켠 뒤 실행합니다.

```powershell
py -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m pytest
```

환경 변수, 새 테스트 작성 순서, 겪은 문제는 [안내 문서](docs/GUIDE.md)에 있습니다.
