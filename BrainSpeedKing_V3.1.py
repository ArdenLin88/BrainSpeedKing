import random
import time

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.scrollview import ScrollView
from kivy.clock import Clock

FONT = 'msjh.ttc'


# ════════════════════════════════════
#  關卡說明資料
# ════════════════════════════════════
TUTORIAL_DATA = [
    (
        "Lv.1  11速算：入門（含0）",
        "個位為 0 時最簡單，結果就是把十位數夾在兩邊\n"
        "規律：A0 × 11 = A 0 A\n"
        "例：40 × 11 = 440\n"
        "例：70 × 11 = 770"
    ),
    (
        "Lv.2  11速算：不用進位",
        "兩個數字相加 < 10，直接插入中間\n"
        "規律：AB × 11 = A (A+B) B\n"
        "例：32 × 11 = 3 5 2 = 352\n"
        "例：45 × 11 = 4 9 5 = 495"
    ),
    (
        "Lv.3  11速算：需進位",
        "兩個數字相加 ≥ 10，中間取個位，十位進給最左邊\n"
        "規律：AB × 11 = (A+1) (A+B的個位) B\n"
        "例：75 × 11 → 7+5=12，(7+1)=8，個位2 → 825\n"
        "例：68 × 11 → 6+8=14，(6+1)=7，個位4 → 748"
    ),
    (
        "Lv.4  11速算：混合題型",
        "涵蓋 Lv.1～Lv.3 所有 ×11 的混合練習\n"
        "需要自己判斷是否進位"
    ),
    (
        "Lv.5  ×9速算：不需退位",
        "條件：個位數 > 十位數（如 59：9 > 5）\n"
        "方法：n×9 = n×10 - n，直接做減法不需向百位借位\n"
        "例：59 × 9 = 590 - 59 = 531\n"
        "例：37 × 9 = 370 - 37 = 333\n"
        "例：28 × 9 = 280 - 28 = 252"
    ),
    (
        "Lv.6  ×9速算：需退位",
        "條件：個位數 ≤ 十位數（如 52：2 ≤ 5）\n"
        "方法：n×9 = (n×10 - 100) + (100 - n)\n"
        "例：52 × 9 → 520-100=420，100-52=48 → 420+48=468\n"
        "例：43 × 9 → 430-100=330，100-43=57 → 330+57=387\n"
        "例：31 × 9 → 310-100=210，100-31=69 → 210+69=279"
    ),
    (
        "Lv.7  ×9速算：混合",
        "涵蓋 Lv.5～Lv.6 所有兩位數 ×9 的混合練習\n"
        "需判斷個位與十位大小，決定計算方式"
    ),
    (
        "Lv.8  平方速算（11²～30²）",
        "公式：(10+n)² = 100 + 20n + n²\n"
        "例：15² = 100 + 100 + 25 = 225\n"
        "例：18² = 100 + 160 + 64 = 324\n"
        "例：23² = 100 + 260 + 9  = 369  ← 等等是529！\n"
        "     23² = (20+3)² = 400 + 120 + 9 = 529"
    ),
]


# ════════════════════════════════════
#  目錄說明畫面
# ════════════════════════════════════
class TutorialScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        outer = BoxLayout(orientation='vertical', spacing=5, padding=15)

        outer.add_widget(Label(
            text="關卡說明目錄",
            font_size=30, font_name=FONT,
            size_hint=(1, None), height=55,
            bold=True
        ))

        scroll = ScrollView(size_hint=(1, 1))
        inner = BoxLayout(
            orientation='vertical', spacing=6, padding=[10, 5],
            size_hint_y=None
        )
        inner.bind(minimum_height=inner.setter('height'))

        for level_name, description in TUTORIAL_DATA:
            # 關卡標題
            name_lbl = Label(
                text=f"【{level_name}】",
                font_size=19, font_name=FONT,
                size_hint=(1, None), height=38,
                color=(1, 0.85, 0.2, 1),
                halign='left', valign='middle',
            )
            name_lbl.bind(width=lambda inst, w: setattr(inst, 'text_size', (w, None)))
            inner.add_widget(name_lbl)

            # 說明內容
            desc_lbl = Label(
                text=description,
                font_size=15, font_name=FONT,
                size_hint=(1, None),
                halign='left', valign='top',
            )
            desc_lbl.bind(width=lambda inst, w: setattr(inst, 'text_size', (w, None)))
            desc_lbl.bind(texture_size=lambda inst, sz: setattr(inst, 'height', sz[1] + 10))
            inner.add_widget(desc_lbl)

            # 分隔線（空行）
            inner.add_widget(Label(size_hint=(1, None), height=10))

        scroll.add_widget(inner)
        outer.add_widget(scroll)

        back_btn = Button(
            text="返回主選單", font_size=22,
            size_hint=(1, None), height=58, font_name=FONT
        )
        back_btn.bind(on_press=lambda x: setattr(self.manager, 'current', 'menu'))
        outer.add_widget(back_btn)

        self.add_widget(outer)


# ════════════════════════════════════
#  選單畫面
# ════════════════════════════════════
class LevelSelectScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        outer = BoxLayout(orientation='vertical', spacing=5, padding=15)

        outer.add_widget(Label(
            text="腦速王",
            font_size=42, font_name=FONT,
            size_hint=(1, None), height=65
        ))

        scroll = ScrollView(size_hint=(1, 1))
        inner = BoxLayout(
            orientation='vertical', spacing=7, padding=[5, 5],
            size_hint_y=None
        )
        inner.bind(minimum_height=inner.setter('height'))

        levels = [
            # (顯示文字, screen_name)  screen_name=None 表示區段標題
            ("📚  關卡說明目錄",               "tutorial"),
            ("─────  × 11 速算  ─────",        None),
            ("Lv.1  入門：含0（如 40×11）",    "quiz_x11_easy"),
            ("Lv.2  不用進位（如 32×11）",     "quiz_x11_no_carry"),
            ("Lv.3  需進位（如 75×11）",       "quiz_x11_carry"),
            ("Lv.4  混合題型",                  "quiz_x11_mix"),
            ("─────  × 9 速算  ──────",        None),
            ("Lv.5  不需退位（如 59×9）",      "quiz_x9_no_borrow"),
            ("Lv.6  需退位（如 52×9）",        "quiz_x9_borrow"),
            ("Lv.7  混合",                      "quiz_x9_mix"),
            ("─────  平方速算  ──────",        None),
            ("Lv.8  平方速算（11²～30²）",     "quiz_square"),
        ]

        for text, screen_name in levels:
            if screen_name is None:
                lbl = Label(
                    text=text, font_size=17, font_name=FONT,
                    size_hint=(1, None), height=32,
                    color=(0.5, 1, 0.5, 1)
                )
                inner.add_widget(lbl)
            else:
                btn = Button(
                    text=text, font_size=20,
                    size_hint=(1, None), height=56, font_name=FONT
                )
                btn.bind(on_press=lambda x, s=screen_name: self.go_to(s))
                inner.add_widget(btn)

        scroll.add_widget(inner)
        outer.add_widget(scroll)
        self.add_widget(outer)

    def go_to(self, screen_name):
        self.manager.current = screen_name


# ════════════════════════════════════
#  關卡畫面（每次進入重建 QuizApp）
# ════════════════════════════════════
class QuizScreen(Screen):
    def __init__(self, level_type='x11', mode='mix', **kwargs):
        super().__init__(**kwargs)
        self.level_type = level_type
        self.mode = mode

    def on_pre_enter(self, *args):
        self.clear_widgets()
        self.add_widget(QuizApp(level_type=self.level_type, mode=self.mode))


# ════════════════════════════════════
#  出題核心
# ════════════════════════════════════
class QuizApp(BoxLayout):
    def __init__(self, level_type='x11', mode='mix', **kwargs):
        super().__init__(orientation='vertical', **kwargs)
        self.level_type = level_type
        self.mode = mode
        self.score = 0
        self.round = 0
        self.current_answer = None
        self.timer_event = None
        self.seconds_left = 5
        self.question_start_time = None
        self.time_records = []

        self.question_label = Label(font_size=32, font_name=FONT)
        self.timer_label = Label(font_size=24, color=(1, 0, 0, 1), font_name=FONT)
        self.feedback_label = Label(font_size=20, font_name=FONT)

        self.option_buttons = []
        for _ in range(4):
            btn = Button(font_size=24, size_hint=(1, 0.25), font_name=FONT)
            btn.bind(on_press=self.check_answer)
            self.option_buttons.append(btn)

        self.add_widget(self.question_label)
        self.add_widget(self.timer_label)
        for btn in self.option_buttons:
            self.add_widget(btn)
        self.add_widget(self.feedback_label)

        self.next_question()

    # ─── 出題 ────────────────────────────────────────────

    def generate_question(self):
        if self.level_type == 'x11':
            num = self._pick_x11_num()
            answer = num * 11
            question = f"{num} × 11"
            options = self._options_nearby(answer, [10, -10, 1, -1])

        elif self.level_type == 'x9':
            num = self._pick_x9_num()
            answer = num * 9
            question = f"{num} × 9"
            options = self._options_nearby(answer, [9, -9, 10, -10])

        elif self.level_type == 'square':
            num = random.randint(11, 30)
            answer = num ** 2
            question = f"{num}²"
            candidates = {(num - 2) ** 2, (num - 1) ** 2, (num + 1) ** 2, (num + 2) ** 2}
            candidates.discard(answer)
            options = [answer] + list(candidates)[:3]

        else:
            raise ValueError(f"未知的 level_type：{self.level_type!r}")

        return question, answer, options

    def _pick_x11_num(self):
        """
        simple    : 個位為 0（如 40、70），中間插 0 最簡單
        no_carry  : 個位非 0，且兩位數字之和 < 10（如 32、45），不需進位
        carry     : 兩位數字之和 ≥ 10（如 75、68），需進位
        mix       : 以上全部混合
        """
        while True:
            num = random.randint(10, 99)
            a, b = divmod(num, 10)
            if self.mode == 'simple':
                if b == 0:
                    return num
            elif self.mode == 'no_carry':
                if b != 0 and a + b < 10:
                    return num
            elif self.mode == 'carry':
                if a + b >= 10:
                    return num
            else:  # mix
                return num

    def _pick_x9_num(self):
        """
        no_borrow : 個位 > 十位（如 59：9>5），減法不需向百位借位
        borrow    : 個位 ≤ 十位（如 52：2≤5），需向百位借位
        mix       : 以上全部混合
        """
        while True:
            num = random.randint(11, 99)
            a, b = divmod(num, 10)
            if self.mode == 'no_borrow':
                if b > a:
                    return num
            elif self.mode == 'borrow':
                if b <= a:
                    return num
            else:  # mix
                return num

    def _options_nearby(self, answer, offsets):
        """從 answer 加 offset 產生 4 個不重複選項"""
        options = {answer}
        for off in offsets:
            options.add(answer + off)
            if len(options) >= 4:
                break
        extra = 1
        while len(options) < 4:
            options.add(answer + extra * 100)
            extra += 1
        return list(options)

    # ─── 遊戲流程 ────────────────────────────────────────

    def next_question(self, *args):
        if self.round >= 10:
            self.end_quiz()
            return

        question, answer, options = self.generate_question()
        self.current_answer = answer
        self.question_label.text = question
        self.feedback_label.text = ""
        self.round += 1
        self.seconds_left = 5
        self.timer_label.text = "倒數：5 秒"
        self.question_start_time = time.time()

        random.shuffle(options)
        for btn, val in zip(self.option_buttons, options[:4]):
            btn.text = str(val)
            btn.disabled = False

        if self.timer_event:
            self.timer_event.cancel()
        self.timer_event = Clock.schedule_interval(self.update_timer, 1)

    def update_timer(self, dt):
        self.seconds_left -= 1
        if self.seconds_left <= 0:
            self.timer_label.text = "時間到！"
            self.timer_event.cancel()
            self.time_out()
        else:
            self.timer_label.text = f"倒數：{self.seconds_left} 秒"

    def check_answer(self, instance):
        if self.timer_event:
            self.timer_event.cancel()

        elapsed = time.time() - self.question_start_time
        self.time_records.append(elapsed)

        for btn in self.option_buttons:
            btn.disabled = True

        try:
            selected = int(instance.text)
        except ValueError:
            selected = None

        if selected == self.current_answer:
            self.score += 1
            self.feedback_label.text = "答對了！"
        else:
            self.feedback_label.text = f"答錯了！正確答案是：{self.current_answer}"

        Clock.schedule_once(self.next_question, 1)

    def time_out(self):
        elapsed = time.time() - self.question_start_time
        self.time_records.append(elapsed)

        for btn in self.option_buttons:
            btn.disabled = True
        self.feedback_label.text = f"時間到！正確答案是：{self.current_answer}"
        Clock.schedule_once(self.next_question, 1)

    # ─── 結束畫面 ────────────────────────────────────────

    def end_quiz(self):
        self.clear_widgets()

        self.add_widget(Label(
            text=f"你答對了 {self.score} / 10 題",
            font_size=32, font_name=FONT
        ))

        if self.time_records:
            avg_time = sum(self.time_records) / len(self.time_records)
            self.add_widget(Label(
                text=f"平均答題時間：{avg_time:.1f} 秒",
                font_size=20, font_name=FONT
            ))

        if self.score >= 9:
            comment = "太厲害了！你是心算達人！"
        elif self.score >= 6:
            comment = "不錯唷！可以再加油！"
        else:
            comment = "繼續練習，你會越來越快的！"
        self.add_widget(Label(text=comment, font_size=20, font_name=FONT))

        # 答對不到 6 題才顯示技巧提示
        if self.score < 6:
            tips = {
                ('x11', 'simple'):    "【×11 入門技巧】\nA0 × 11 = A0A\n例：40 × 11 = 440",
                ('x11', 'no_carry'):  "【×11 不進位技巧】\nAB × 11 = A(A+B)B\n例：32 × 11 = 352",
                ('x11', 'carry'):     "【×11 進位技巧】\nAB × 11 = (A+1)(A+B個位)B\n例：75 × 11 = 825",
                ('x11', 'mix'):       "【×11 技巧】\n兩位數插中間，超過10記得進位！",
                ('x9', 'no_borrow'):  "【×9 不退位技巧】\nn×9 = n×10 - n\n例：59×9 = 590 - 59 = 531",
                ('x9', 'borrow'):     "【×9 退位技巧】\nn×9 = (n×10 - 100) + (100 - n)\n例：52×9 = 420 + 48 = 468",
                ('x9', 'mix'):        "【×9 技巧】\n先乘10再減原數：n×9 = n×10 - n\n個位≤十位時需向百位借位",
                ('square', 'mix'):    "【平方技巧】\n(10+n)² = 100 + 20n + n²",
            }
            tip_text = tips.get((self.level_type, self.mode), "")
            if tip_text:
                self.add_widget(Label(text=tip_text, font_size=18, font_name=FONT))

        back_btn = Button(
            text="返回主選單", font_size=24,
            size_hint=(1, 0.25), font_name=FONT
        )
        back_btn.bind(on_press=self.go_to_menu)
        self.add_widget(back_btn)

    def go_to_menu(self, *args):
        App.get_running_app().root.current = 'menu'


# ════════════════════════════════════
#  App 入口
# ════════════════════════════════════
class BrainSpeedV31App(App):
    def build(self):
        sm = ScreenManager()
        sm.add_widget(LevelSelectScreen(name='menu'))
        sm.add_widget(TutorialScreen(name='tutorial'))

        # ×11 四個關卡
        sm.add_widget(QuizScreen(name='quiz_x11_easy',     level_type='x11', mode='simple'))
        sm.add_widget(QuizScreen(name='quiz_x11_no_carry', level_type='x11', mode='no_carry'))
        sm.add_widget(QuizScreen(name='quiz_x11_carry',    level_type='x11', mode='carry'))
        sm.add_widget(QuizScreen(name='quiz_x11_mix',      level_type='x11', mode='mix'))

        # ×9 三個關卡
        sm.add_widget(QuizScreen(name='quiz_x9_no_borrow', level_type='x9', mode='no_borrow'))
        sm.add_widget(QuizScreen(name='quiz_x9_borrow',    level_type='x9', mode='borrow'))
        sm.add_widget(QuizScreen(name='quiz_x9_mix',       level_type='x9', mode='mix'))

        # 平方
        sm.add_widget(QuizScreen(name='quiz_square', level_type='square', mode='mix'))

        return sm


if __name__ == '__main__':
    BrainSpeedV31App().run()
