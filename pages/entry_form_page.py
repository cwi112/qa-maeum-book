# 부모 클래스 가져오기
from pages.base_page import BasePage


# 기록 입력 화면 (ID 출처: lib/core/define/test_ids.dart, 화면: lib/ui/entry/entry_form_view.dart)
class EntryFormPage(BasePage):
    # 이름 입력 칸 "누구에게" (TestIds.formPersonName)
    PERSON_NAME = "form_person_name"
    # 금액 입력 칸 (TestIds.formAmount)
    AMOUNT = "form_amount"
    # 메모 입력 칸 (TestIds.formMemo)
    MEMO = "form_memo"
    # 저장 버튼 (TestIds.formSave)
    SAVE = "form_save"

    # 경조사 종류 칩 누르기. 칩 ID 끝에 종류 번호가 붙는다
    # 번호 출처: lib/data/database/tables/event_types_table.dart
    # 1 결혼, 2 조의, 3 돌잔치, 4 생일, 5 집들이, 6 개업, 7 기타
    def choose_event_type(self, type_id):
        # 예: type_id가 1이면 "form_event_type_1"을 누름
        self.tap(f"form_event_type_{type_id}")

    # 이름 입력
    def enter_name(self, name):
        self.type_text(self.PERSON_NAME, name)

    # 금액 입력. 숫자를 글자로 바꿔서(str) 입력
    def enter_amount(self, amount):
        self.type_text(self.AMOUNT, str(amount))

    # 금액 빠른 입력 버튼 누르기
    def tap_quick_amount(self, amount):
        """예: 50000 → form_amount_add_50000 버튼"""
        self.tap(f"form_amount_add_{amount}")

    # 입력 화면이 닫혔는지 (저장에 성공하면 화면이 닫히고 목록으로 돌아간다)
    def is_closed(self):
        # 이름 입력 칸이 사라졌으면 = 입력 화면이 닫힘
        return self.is_gone(self.PERSON_NAME)

    # 저장하기
    def save(self):
        # 키보드가 저장 버튼을 가릴 수 있으니 먼저 내리고
        self.hide_keyboard()
        # 저장 버튼을 누른다
        self.tap(self.SAVE)
