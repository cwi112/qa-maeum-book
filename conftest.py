# pytest가 테스트 전에 자동으로 읽는 파일. 앱을 켜고 끄는 일을 맡는다.

# base64 글자 ↔ 바이트 변환 표준 도구 (화면 녹화 파일 저장용)
import base64
# 환경 변수(내 PC에만 있는 설정 값)를 읽는 표준 도구
import os
# 잠시 기다리기(sleep)용 표준 도구
import time
# 파일·폴더 경로를 다루는 표준 도구
from pathlib import Path

# 테스트 실행 도구. 여기서는 fixture(준비/정리 함수)를 만들 때 쓴다
import pytest
# Appium 서버에 접속하는 객체(webdriver)를 만드는 모듈
from appium import webdriver
# Android(UiAutomator2) 접속 설정을 담는 상자
from appium.options.android import UiAutomator2Options

# __file__ = 지금 이 파일(conftest.py)의 경로
# .resolve() = 전체 경로로 바꿈, .parent = 한 단계 위 폴더
# conftest.py → qa-maeum-book 폴더 → 그 위 폴더(workspace)
WORKSPACE = Path(__file__).resolve().parent.parent
# 앱 저장소(app-maeum-book)는 이 저장소와 나란히 있다고 보고, 거기서 만든 디버그 APK를 쓴다
# 상대 경로라서 내 PC 경로(C:\Users\...)가 코드에 남지 않는다
DEFAULT_APK = WORKSPACE / "app-maeum-book" / "build" / "app" / "outputs" / "flutter-apk" / "app-debug.apk"
# 환경 변수 MAEUM_BOOK_APK가 있으면 그 경로를, 없으면 위 기본 경로를 쓴다
APK_PATH = Path(os.environ.get("MAEUM_BOOK_APK", DEFAULT_APK))
# 사용할 에뮬레이터 이름(emulator -list-avds 결과). 환경 변수 APPIUM_AVD로 바꿀 수 있다
AVD_NAME = os.environ.get("APPIUM_AVD", "Pixel_7_Pro")
# 이미 켜져 있는 기기에 바로 붙을 때 쓰는 기기 번호(adb devices 결과, 예: emulator-5554). 있으면 AVD_NAME 대신 쓴다
DEVICE_UDID = os.environ.get("APPIUM_UDID")

# 내 PC에서 켜 둔 Appium 서버 주소 (appium 명령의 기본 포트 4723)
APPIUM_SERVER = "http://127.0.0.1:4723"
# 환경 변수 RECORD_SCREEN=1 이면 테스트마다 에뮬레이터 화면을 녹화한다 (README 실행 결과용)
RECORD_SCREEN = os.environ.get("RECORD_SCREEN") == "1"
# 녹화 파일을 저장할 폴더 (reports는 Git에서 제외됨)
VIDEO_DIR = Path(__file__).resolve().parent / "reports" / "videos"


# 이 함수를 fixture로 등록: 테스트 함수의 매개변수 이름이 driver이면 pytest가 자동 실행해 준다
# request = 지금 실행 중인 테스트 정보(이름 등)를 pytest가 넘겨 주는 값
@pytest.fixture
def driver(request):
    """테스트 하나마다 앱을 새로 설치·실행하고, 끝나면 종료한다."""
    # APK가 없으면 Appium 오류 대신 무엇을 해야 하는지 바로 알려 주고 멈춘다
    if not APK_PATH.exists():
        pytest.exit(
            f"APK가 없습니다: {APK_PATH}\n"
            "app-maeum-book 폴더에서 `fvm flutter build apk --debug --dart-define-from-file=.env`를 먼저 실행하세요.",
            returncode=1,
        )
    # 접속 설정 상자를 하나 만든다
    options = UiAutomator2Options()
    # 테스트할 운영체제
    options.platform_name = "Android"
    # Android 화면을 조작하는 Appium 드라이버 이름 (appium driver install uiautomator2로 설치한 것)
    options.automation_name = "UiAutomator2"
    # 표시용 기기 이름 (Android에서는 이 값으로 기기를 고르지 않음)
    options.device_name = "Pixel 7 Pro"
    if DEVICE_UDID:
        # 기기 번호를 줬으면 켜져 있는 그 기기에 바로 붙는다 (에뮬레이터 이름 확인 단계를 건너뜀)
        options.udid = DEVICE_UDID
    else:
        # 사용할 에뮬레이터. 꺼져 있으면 Appium이 이 이름으로 켠다
        options.set_capability("appium:avd", AVD_NAME)
        # 에뮬레이터가 켜질 때까지 최대 기다리는 시간 (밀리초, 180000 = 3분)
        options.set_capability("appium:avdLaunchTimeout", 180000)
    # 설치할 APK 파일 경로 (Path → 문자열로 바꿔서 넣음)
    options.app = str(APK_PATH)
    # 앱의 고유 이름(패키지명). android/app/build.gradle.kts의 applicationId와 같다
    options.app_package = "com.maeumbook.maeum_book"
    # 카메라·저장소 같은 권한 창을 자동으로 "허용" 처리
    options.auto_grant_permissions = True
    # False = 매 테스트마다 앱 데이터를 지우고 새로 시작 (테스트끼리 영향 없음)
    options.no_reset = False
    # 명령이 120초 동안 안 오면 Appium이 접속을 끊음 (멈춘 테스트 정리용)
    options.new_command_timeout = 120

    # 위 설정으로 Appium 서버에 접속 → 앱 설치·실행. drv로 앱을 조작한다
    drv = webdriver.Remote(APPIUM_SERVER, options=options)
    # 녹화를 켰으면 테스트 시작 전에 화면 녹화를 시작한다 (기기 안에서 녹화됨)
    if RECORD_SCREEN:
        drv.start_recording_screen()
    # drv를 테스트 함수에 넘겨 주고, 테스트가 끝날 때까지 여기서 잠시 멈춤
    yield drv
    # 테스트가 끝나면(실패해도) 녹화를 멈추고 mp4 파일로 저장한다
    if RECORD_SCREEN:
        # 바로 멈추면 마지막 1초쯤이 영상에서 잘린다 → 결과 화면이 녹화되도록 2초 더 찍는다
        time.sleep(2)
        # stop_recording_screen은 영상을 base64 글자로 돌려준다 → 원래 바이트로 바꿔 저장
        VIDEO_DIR.mkdir(parents=True, exist_ok=True)
        # 파일 이름 = 테스트 함수 이름 (예: test_보낸기록_추가하면_목록에_보인다.mp4)
        video_path = VIDEO_DIR / f"{request.node.name}.mp4"
        video_path.write_bytes(base64.b64decode(drv.stop_recording_screen()))
    # 앱과 접속을 종료
    drv.quit()
