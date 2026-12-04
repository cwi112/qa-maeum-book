# 부모 클래스 가져오기
from pages.base_page import BasePage


# 보내요/받아요 목록 화면 (ID 출처: lib/core/define/test_ids.dart)
class LedgerPage(BasePage):
    # 하단 "보내요" 탭 (TestIds.tabSent)
    TAB_SENT = "tab_sent"
    # 하단 "받아요" 탭 (TestIds.tabReceived)
    TAB_RECEIVED = "tab_received"
    # 보내요 목록의 기록 추가 버튼 (TestIds.ledgerAdd(sent))
    ADD_SENT = "ledger_add_sent"
    # 받아요 목록의 기록 추가 버튼 (TestIds.ledgerAdd(received))
    ADD_RECEIVED = "ledger_add_received"
    # 화면 아래 잠깐 뜨는 알림 (TestIds.toast)
    TOAST = "toast"

    # 보내요 탭으로 이동
    def open_sent_tab(self):
        self.tap(self.TAB_SENT)

    # 보내요 기록 추가 버튼 누르기 → 입력 화면이 열림
    def tap_add_sent(self):
        self.tap(self.ADD_SENT)

    # 알림에 적힌 글자 읽기 (예: "기록했어요")
    def toast_text(self):
        return self.text_of(self.TOAST)
