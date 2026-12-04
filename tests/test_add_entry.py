# 사용할 화면 클래스들을 가져온다
from pages.entry_form_page import EntryFormPage
from pages.ledger_page import LedgerPage
from pages.login_page import LoginPage

# 숫자 1에 이름을 붙여서 코드를 읽기 쉽게 (경조사 종류 1 = 결혼)
WEDDING = 1


# test_로 시작해야 pytest가 테스트로 인식. 매개변수 driver → conftest.py가 앱을 켜서 넘겨 줌
def test_보낸기록_추가하면_목록에_보인다(driver):
    """TC: 보내요 기록 추가 → '기록했어요' 알림 + 목록에 이름 표시"""
    # ── 준비(Arrange) ──
    # 로그인 화면 객체를 만들고 게스트로 시작
    LoginPage(driver).start_as_guest()
    # 목록 화면 객체를 만들어 변수에 담아 둠 (아래에서 여러 번 씀)
    ledger = LedgerPage(driver)
    # 보내요 탭으로 이동
    ledger.open_sent_tab()

    # ── 실행(Act) ──
    # 기록 추가 버튼 → 입력 화면 열림
    ledger.tap_add_sent()
    # 입력 화면 객체를 만든다
    form = EntryFormPage(driver)
    # 경조사 종류: 결혼 선택
    form.choose_event_type(WEDDING)
    # 이름 입력
    form.enter_name("홍길동")
    # 금액 입력
    form.enter_amount(50000)
    # 저장
    form.save()

    # ── 확인(Assert) ──
    # 알림 글자에 "기록했어요"가 들어 있어야 통과. 아니면 여기서 실패
    assert "기록했어요" in ledger.toast_text()
    # 입력 화면이 닫혀 목록으로 돌아와야 통과
    # (이걸 먼저 확인해야 아래 "홍길동"이 입력 칸이 아니라 목록 항목에서 찾은 것임이 확실해진다)
    assert form.is_closed()
    # 목록 화면에 "홍길동"과 금액이 보여야 통과 (목록 항목 글자: "결혼 / 홍길동 / 날짜 / 50,000원")
    assert ledger.is_text_visible("홍길동")
    assert ledger.is_text_visible("50,000원")


# 두 번째 테스트: 필수 값이 빠지면 저장되면 안 된다 (예외 케이스)
def test_이름없이_저장하면_저장되지_않는다(driver):
    """TC: 필수 값(이름) 비우고 저장 → 입력 화면에 그대로 남아야 함"""
    # 준비: 게스트로 시작 → 보내요 탭 → 추가 버튼
    LoginPage(driver).start_as_guest()
    ledger = LedgerPage(driver)
    ledger.open_sent_tab()
    ledger.tap_add_sent()

    # 실행: 종류·금액만 넣고 이름은 비운 채 저장
    form = EntryFormPage(driver)
    form.choose_event_type(WEDDING)
    form.enter_amount(50000)
    form.save()

    # 확인 1: 이름 칸 아래에 안내 문구가 떠야 통과
    assert form.is_text_visible("이름을 입력해 주세요")
    # 확인 2: 이름 칸이 아직 있으면 = 입력 화면이 안 닫힘 = 저장 안 됨 → 통과
    # (저장 버튼으로 확인하지 않는 이유: 오류 때 이름 칸에 커서가 가면서 키보드가 올라와 저장 버튼을 가린다)
    assert form.find(EntryFormPage.PERSON_NAME).is_displayed()
