# 공통 기능을 가진 부모 클래스를 가져온다
from pages.base_page import BasePage


# 로그인 화면. BasePage를 물려받아 find/tap 등을 그대로 쓴다
class LoginPage(BasePage):
    # "둘러보기(게스트)" 버튼의 테스트 ID (lib/core/define/test_ids.dart의 loginGuest와 같은 값)
    GUEST = "login_guest"

    # 게스트로 시작하기
    def start_as_guest(self):
        # 게스트 버튼을 누른다
        self.tap(self.GUEST)
