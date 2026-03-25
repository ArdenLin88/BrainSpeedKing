import random
import time

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.clock import Clock

FONT = 'msjh.ttc'


# ════════════════════════════════════
#  選單畫面
# ════════════════════════════════════

class LevelSelectScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation='vertical', spacing=10, padding=20)

        title = Label(text="選擇關卡", font_size=36, font_name=FONT)
        layout.add_widget(title)

        levels = [
            ("11速算：不用進位", "quiz_no_carry"),
            ("11速算：需進位",   "quiz_carry"),
            ("11速算：混合題型", "quiz_mix"),
            ("×9 速算",         "quiz_x9"),
            ("平方速算（11²~30²）", "quiz_square"),
        ]

        for text, screen_name in levels:
            btn = Button(text=text, font_size=22, size_hint=(1, 0.18), font_name=FONT)
            btn.bind(on_press=lambda x, s=screen_name: self.go_to(s))
            layout.add_widget(btn)

        self.add_widget(layout)

    def go_to(self, screen_name):
        self.manager.current = screen_name


# ════════════════════════════════════
#  關卡畫面（每次進入時重建 QuizApp）
# ════════════════════════════════════

class QuizScreen(Screen):
    def __init__(self, level_type='x11', mode='mix', **kwargs):
        super().__init__(**kwargs)
        self.level_type = level_type
        self.mode = mode

    def on_pre_enter(self, *args):
        """每次切換進此畫面時，重建 QuizApp 以重置狀態"""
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
        self.time_records = []          # 記錄每題花費秒數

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

    # ─── 出題 ───────────────────────────────────────────

    def generate_question(self):
        """根據 level_type 產生題目數字、答案、選項"""

        if self.level_type == 'x11':
            num = self._pick_x11_num()
            answer = num * 11
            question = f"{num} × 11"
            options = self._options_nearby(answer, [10, -10, 1, -1])

        elif self.level_type == 'x9':
            num = random.randint(11, 99)
            answer = num * 9
            question = f"{num} × 9"
            options = self._options_nearby(answer, [9, -9, 10, -10])

        elif self.level_type == 'square':
            num = random.randint(11, 30)
            answer = num ** 2
            question = f"{num}²"
            # 鄰近的平方數作為干擾（對稱取 num±1、num±2，確保永遠有 4 個選項）
            candidates = {(num - 2) ** 2, (num - 1) ** 2, (num + 1) ** 2, (num + 2) ** 2}
            candidates.discard(answer)
            options = [answer] + list(candidates)[:3]

        else:
            raise ValueError(f"未知的 level_type：{self.level_type!r}")

        return question, answer, options

    def _pick_x11_num(self):
        """根據 mode 選取適合的兩位數"""
        while True:
            num = random.randint(10, 99)
            a, b = divmod(num, 10)
            if self.mode == 'no_carry' and a + b < 10:
                return num
            elif self.mode == 'carry' and a + b >= 10:
                return num
            elif self.mode == 'mix':
                return num

    def _options_nearby(self, answer, offsets):
        """從 answer 加上各 offset 產生 4 個不重複選項"""
        options = {answer}
        for off in offsets:
            options.add(answer + off)
            if len(options) >= 4:
                break
        # 若選項不足 4 個，補上額外偏移值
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
        self.question_start_time = time.time()  # 記錄本題開始時間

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

        result = Label(text=f"你答對了 {self.score} / 10 題", font_size=32, font_name=FONT)
        self.add_widget(result)

        # 平均答題時間
        if self.time_records:
            avg_time = sum(self.time_records) / len(self.time_records)
            time_label = Label(text=f"平均答題時間：{avg_time:.1f} 秒", font_size=20, font_name=FONT)
            self.add_widget(time_label)

        # 評語
        if self.score >= 9:
            comment = "太厲害了！你是心算達人！"
        elif self.score >= 6:
            comment = "不錯唷！可以再加油！"
        else:
            comment = "繼續練習，你會越來越快的！"
        self.add_widget(Label(text=comment, font_size=20, font_name=FONT))

        # 速算技巧提示
        if self.score < 6:
            tips = {
                'x11':   "【×11 技巧】\n兩位數插中間，超過10記得進位！",
                'x9':    "【×9 技巧】\n先乘10再減原數：n×9 = n×10 - n",
                'square':"【平方技巧】\n(10+n)² = 100 + 20n + n²",
            }
            tip_text = tips.get(self.level_type, "")
            if tip_text:
                self.add_widget(Label(text=tip_text, font_size=18, font_name=FONT))

        back_btn = Button(text="返回主選單", font_size=24, size_hint=(1, 0.25), font_name=FONT)
        back_btn.bind(on_press=self.go_to_menu)
        self.add_widget(back_btn)

    def go_to_menu(self, *args):
        App.get_running_app().root.current = 'menu'


# ════════════════════════════════════
#  App 入口
# ════════════════════════════════════

class BrainSpeedV3App(App):
    def build(self):
        sm = ScreenManager()
        sm.add_widget(LevelSelectScreen(name='menu'))
        sm.add_widget(QuizScreen(name='quiz_no_carry', level_type='x11', mode='no_carry'))
        sm.add_widget(QuizScreen(name='quiz_carry',    level_type='x11', mode='carry'))
        sm.add_widget(QuizScreen(name='quiz_mix',      level_type='x11', mode='mix'))
        sm.add_widget(QuizScreen(name='quiz_x9',       level_type='x9',  mode='mix'))
        sm.add_widget(QuizScreen(name='quiz_square',   level_type='square', mode='mix'))
        return sm


if __name__ == '__main__':
    BrainSpeedV3App().run()
