# 모든 화면 클래스가 물려받는 공통 기능(찾기·누르기·입력·글자 읽기)

# 요소를 "어떤 방식으로" 찾을지 정하는 이름 모음 (ID, 글자, 클래스 등)
from appium.webdriver.common.appiumby import AppiumBy
# "요소가 나타났는가", "누를 수 있는가" 같은 기다림 조건 모음
from selenium.webdriver.support import expected_conditions as EC
# 조건이 맞을 때까지 반복 확인하며 기다리는 도구
from selenium.webdriver.support.ui import WebDriverWait


# 모든 화면 클래스의 부모. 공통 기능을 여기 한 번만 만든다
class BasePage:
    # 요소가 나타날 때까지 최대 기다리는 시간(초). 넘으면 실패 처리
    TIMEOUT = 15

    # 화면 객체를 만들 때 driver(앱 조작 도구)를 받아서 보관
    def __init__(self, driver):
        # self.driver에 저장해 두고 아래 함수들에서 꺼내 씀
        self.driver = driver

    # 테스트 ID → "찾는 방법" 한 쌍으로 바꾼다
    @staticmethod
    def _by(test_id):
        """Flutter는 resource-id를 'login_guest'처럼 앞부분 없이 그대로 노출한다.
        AppiumBy.ID는 앞에 '패키지명:id/'를 자동으로 붙여 찾기 때문에 맞지 않는다.
        그래서 XPath로 "resource-id 값이 정확히 같은 요소"를 찾는다.
        //*  = 화면의 모든 요소 중에서,  [@resource-id="..."] = 이 속성 값이 같은 것"""
        return (AppiumBy.XPATH, f'//*[@resource-id="{test_id}"]')

    # 테스트 ID로 요소 하나를 찾는다
    def find(self, test_id):
        """앱의 TestIds 이름(=Android resource-id)으로 요소를 찾는다. 나타날 때까지 기다림."""
        # 최대 TIMEOUT초 동안 반복 확인하다가
        return WebDriverWait(self.driver, self.TIMEOUT).until(
            # 화면에 그 ID를 가진 요소가 생기면 그 요소를 돌려줌
            EC.presence_of_element_located(self._by(test_id))
        )

    # 테스트 ID로 찾아서 누른다
    def tap(self, test_id):
        # 최대 TIMEOUT초 동안 기다리다가
        WebDriverWait(self.driver, self.TIMEOUT).until(
            # 그 요소가 화면에 보이고 켜져 있으면 돌려받아서
            # (ID가 붙은 바깥 상자는 clickable=false지만, 누르면 같은 자리의 안쪽 버튼이 눌린다)
            EC.visibility_of_element_located(self._by(test_id))
        ).click()  # 누른다

    # 입력 칸에 글자를 넣는다
    def type_text(self, test_id, text):
        """입력 칸은 ID가 실제 입력 칸(EditText)에 바로 붙어 있다.
        다만 칸을 누르면 키보드가 올라오며 화면이 스크롤·재구성되어,
        먼저 찾아 둔 요소가 '사라진 요소(Stale)'가 될 수 있다 → 누른 뒤 다시 찾는다."""
        # 이전 칸에서 올라온 키보드가 이 칸을 가리지 않도록 먼저 내린다
        self.hide_keyboard()
        # 칸을 눌러 커서를 둔다 (이때 화면이 다시 그려질 수 있음)
        self.tap(test_id)
        # 다시 그려진 화면에서 새로 찾아, 기존 글자를 지우고
        self.find(test_id).clear()
        # 한 번 더 새로 찾아서 글자를 입력한다
        self.find(test_id).send_keys(text)

    # 요소에 보이는 글자를 읽는다
    def text_of(self, test_id):
        """Flutter 글자는 text 대신 content-desc에 들어 있는 경우가 많아 둘 다 확인."""
        # 요소를 찾고
        el = self.find(test_id)
        # content-desc 값을 먼저 보고, 비어 있으면 text 값을 돌려줌
        return el.get_attribute("content-desc") or el.text

    # 화면 어딘가에 특정 글자가 보이는지 확인
    def is_text_visible(self, text):
        """목록에 이름이 나왔는지 등을 확인할 때 쓴다."""
        # XPath: content-desc 속성에 text가 "포함된" 요소를 찾아라 (Flutter 글자는 content-desc에 들어 있음)
        selector = f'//*[contains(@content-desc, "{text}")]'
        # 찾다가 실패해도 테스트가 멈추지 않도록 try로 감싼다
        try:
            # 최대 TIMEOUT초 동안 그 글자를 가진 요소가 나타나기를 기다림
            WebDriverWait(self.driver, self.TIMEOUT).until(
                EC.presence_of_element_located((AppiumBy.XPATH, selector))
            )
            # 찾았으면 "보인다"
            return True
        # 시간 안에 못 찾으면 오류가 나는데, 그걸 받아서
        except Exception:
            # "안 보인다"로 돌려줌
            return False

    # 요소가 화면에서 사라졌는지 확인 (예: 저장 후 입력 화면이 닫혔는지)
    def is_gone(self, test_id):
        """TIMEOUT초 안에 그 ID의 요소가 없어지면 True, 계속 남아 있으면 False."""
        try:
            # invisibility_of_element_located = 요소가 안 보이거나 아예 없으면 조건 충족
            WebDriverWait(self.driver, self.TIMEOUT).until(
                EC.invisibility_of_element_located(self._by(test_id))
            )
            return True
        except Exception:
            return False

    # 키보드가 떠 있으면 내린다 (저장 버튼을 가리는 것 방지)
    def hide_keyboard(self):
        # 키보드가 화면에 보이는지 확인하고
        if self.driver.is_keyboard_shown():
            # 보이면 내린다
            self.driver.hide_keyboard()
