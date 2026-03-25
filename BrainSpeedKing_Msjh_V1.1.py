
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.clock import Clock
from kivy.uix.label import Label
from kivy.uix.button import Button
import random


class QuizApp(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation='vertical', **kwargs)
        self.score = 0
        self.round = 0
        self.current_answer = None
        self.timer_event = None
        self.seconds_left = 5

        self.question_label = Label(font_name='msjh.ttc', font_size=32)
        self.timer_label = Label(font_name='msjh.ttc', font_size=24, color=(1, 0, 0, 1))
        self.feedback_label = Label(font_name='msjh.ttc', font_size=20)

        self.option_buttons = []
        for _ in range(4):
            btn = Button(font_name='msjh.ttc', font_size=24, size_hint=(1, 0.25))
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

        num = random.randint(10, 99)
        self.current_question = f"{num} × 11"
        self.current_answer = num * 11
        self.question_label.text = self.current_question
        self.seconds_left = 5
        self.timer_label.text = "countDown：5 sec"
        self.feedback_label.text = ""
        self.round += 1

        # 選項產生邏輯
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
            self.timer_label.text = "time out！"
            self.timer_event.cancel()
            self.time_out()
        else:
            self.timer_label.text = f"countDown：{self.seconds_left} sec"

    def check_answer(self, instance):
        if self.timer_event:
            self.timer_event.cancel()

        selected = int(instance.text)
        for btn in self.option_buttons:
            btn.disabled = True

        if selected == self.current_answer:
            self.score += 1
            self.feedback_label.text = "correct！"
        else:
            self.feedback_label.text = f"Wrong！ answer：{self.current_answer}"

        Clock.schedule_once(self.next_question, 1)

    def time_out(self):
        for btn in self.option_buttons:
            btn.disabled = True
        self.feedback_label.text = f"Time out！ answer：{self.current_answer}"
        Clock.schedule_once(self.next_question, 1)

    def end_quiz(self):
        self.clear_widgets()
        result = Label(font_name='msjh.ttc', text=f"你答對了 {self.score} / 10 題", font_size=32)
        self.add_widget(result)

        if self.score < 6:
            tip = Label(font_name='msjh.ttc', text="【速算技巧】\n將十位與個位數相加後，插入中間即可。\n若超過10，記得進位！", font_size=20)
            self.add_widget(tip)


class BrainSpeedApp(App):
    def build(self):
        return QuizApp()


if __name__ == '__main__':
    BrainSpeedApp().run()
