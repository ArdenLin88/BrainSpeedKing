
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.clock import Clock
import random


class LevelSelectScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation='vertical', spacing=10, padding=20)
        title = Label(text="選擇關卡", font_size=36, font_name='msjh.ttc')
        layout.add_widget(title)

        btn1 = Button(text="11速算：不用進位", font_size=24, size_hint=(1, 0.2), font_name='msjh.ttc')
        btn1.bind(on_press=lambda x: self.select_level("quiz_no_carry"))
        layout.add_widget(btn1)

        btn2 = Button(text="11速算：需進位", font_size=24, size_hint=(1, 0.2), font_name='msjh.ttc')
        btn2.bind(on_press=lambda x: self.select_level("quiz_carry"))
        layout.add_widget(btn2)

        btn3 = Button(text="11速算：混合題型", font_size=24, size_hint=(1, 0.2), font_name='msjh.ttc')
        btn3.bind(on_press=lambda x: self.select_level("quiz_mix"))
        layout.add_widget(btn3)

        self.add_widget(layout)

    def select_level(self, level_name):
        self.manager.current = level_name


class QuizScreen(Screen):
    def __init__(self, mode, **kwargs):
        super().__init__(**kwargs)
        self.quiz = QuizApp(mode)
        self.add_widget(self.quiz)


class QuizApp(BoxLayout):
    def __init__(self, mode='mix', **kwargs):
        super().__init__(orientation='vertical', **kwargs)
        self.mode = mode  # 'no_carry', 'carry', or 'mix'
        self.score = 0
        self.round = 0
        self.current_answer = None
        self.timer_event = None
        self.seconds_left = 5

        self.question_label = Label(font_size=32, font_name='msjh.ttc')
        self.timer_label = Label(font_size=24, color=(1, 0, 0, 1), font_name='msjh.ttc')
        self.feedback_label = Label(font_size=20, font_name='msjh.ttc')

        self.option_buttons = []
        for _ in range(4):
            btn = Button(font_size=24, size_hint=(1, 0.25), font_name='msjh.ttc')
            btn.bind(on_press=self.check_answer)
            self.option_buttons.append(btn)

        self.add_widget(self.question_label)
        self.add_widget(self.timer_label)
        for btn in self.option_buttons:
            self.add_widget(btn)
        self.add_widget(self.feedback_label)

        self.next_question()

    def next_question(self, *args):
        if self.round >= 10:
            self.end_quiz()
            return

        if self.mode == 'no_carry':
            while True:
                num = random.randint(10, 99)
                a, b = divmod(num, 10)
                if a + b < 10:
                    break
        elif self.mode == 'carry':
            while True:
                num = random.randint(10, 99)
                a, b = divmod(num, 10)
                if a + b >= 10:
                    break
        else:
            num = random.randint(10, 99)

        self.current_question = f"{num} × 11"
        self.current_answer = num * 11
        self.question_label.text = self.current_question
        self.seconds_left = 5
        self.timer_label.text = "倒數：5 秒"
        self.feedback_label.text = ""
        self.round += 1

        choices = {self.current_answer}
        choices.add(self.current_answer + 10)
        choices.add(self.current_answer - 10)
        choices.add(self.current_answer + random.choice([-1, 1]))
        options = list(choices)
        random.shuffle(options)

        for btn, val in zip(self.option_buttons, options):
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

        selected = int(instance.text)
        for btn in self.option_buttons:
            btn.disabled = True

        if selected == self.current_answer:
            self.score += 1
            self.feedback_label.text = "答對了！"
        else:
            self.feedback_label.text = f"答錯了！ 正確答案是：{self.current_answer}"

        Clock.schedule_once(self.next_question, 1)

    def time_out(self):
        for btn in self.option_buttons:
            btn.disabled = True
        self.feedback_label.text = f"時間到！ 正確答案是：{self.current_answer}"
        Clock.schedule_once(self.next_question, 1)

    
    def end_quiz(self):
        self.clear_widgets()
        result = Label(text=f"你答對了 {self.score} / 10 題", font_size=32, font_name='msjh.ttc')
        self.add_widget(result)

        # 統計結果訊息
        if self.score >= 9:
            comment = "太厲害了！你是心算達人！"
        elif self.score >= 6:
            comment = "不錯唷！可以再加油！"
        else:
            comment = "可以試試看速算技巧提示，再挑戰一次！"

        comment_label = Label(text=comment, font_size=20, font_name='msjh.ttc')
        self.add_widget(comment_label)

        if self.score < 6:
            tip = Label(text="【速算技巧】\n將十位與個位數相加後，插入中間即可。\n若超過10，記得進位！", font_size=18, font_name='msjh.ttc')
            self.add_widget(tip)

        # 返回主選單按鈕
        back_button = Button(text="返回主選單", font_size=24, size_hint=(1, 0.3), font_name='msjh.ttc')
        back_button.bind(on_press=self.go_to_menu)
        self.add_widget(back_button)

    def go_to_menu(self, *args):
        from kivy.app import App
        App.get_running_app().root.current = 'menu'

        self.clear_widgets()
        result = Label(text=f"你答對了 {self.score} / 10 題", font_size=32, font_name='msjh.ttc')
        self.add_widget(result)

        if self.score < 6:
            tip = Label(text="【速算技巧】\n將十位與個位數相加後，插入中間即可。\n若超過10，記得進位！", font_size=20, font_name='msjh.ttc')
            self.add_widget(tip)


class MultiLevelApp(App):
    def build(self):
        sm = ScreenManager()
        sm.add_widget(LevelSelectScreen(name='menu'))
        sm.add_widget(QuizScreen(name='quiz_no_carry', mode='no_carry'))
        sm.add_widget(QuizScreen(name='quiz_carry', mode='carry'))
        sm.add_widget(QuizScreen(name='quiz_mix', mode='mix'))
        return sm


if __name__ == '__main__':
    MultiLevelApp().run()
