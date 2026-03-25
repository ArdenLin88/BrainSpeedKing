from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.clock import Clock
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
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

        self.question_label = Label(font_size=32)
        self.timer_label = Label(font_size=24, color=(1, 0, 0, 1))
        self.input = TextInput(multiline=False, font_size=32, size_hint=(1, 0.2), input_filter='int')
        self.submit_button = Button(text='Enter', font_size=24, size_hint=(1, 0.3))
        self.feedback_label = Label(font_size=20)

        self.submit_button.bind(on_press=self.check_answer)

        self.add_widget(self.question_label)
        self.add_widget(self.timer_label)
        self.add_widget(self.input)
        self.add_widget(self.submit_button)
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
        self.input.text = ''
        self.seconds_left = 5
        self.timer_label.text = "countDown：5 sec"
        self.feedback_label.text = ""
        self.round += 1

        if self.timer_event:
            self.timer_event.cancel()
        self.timer_event = Clock.schedule_interval(self.update_timer, 1)

    def update_timer(self, dt):
        self.seconds_left -= 1
        if self.seconds_left <= 0:
            self.timer_label.text = "time out！"
            self.timer_event.cancel()
            self.check_answer(auto_timeout=True)
        else:
            self.timer_label.text = f"countDown：{self.seconds_left} sec"

    def check_answer(self, instance=None, auto_timeout=False):
        if self.timer_event:
            self.timer_event.cancel()
        user_input = self.input.text.strip()
        if not auto_timeout and user_input and int(user_input) == self.current_answer:
            self.score += 1
            self.feedback_label.text = "correct！"
        elif auto_timeout:
            self.feedback_label.text = f"Time out！ answer：{self.current_answer}"
        else:
            self.feedback_label.text = f"Wrong！ answer：{self.current_answer}"

        Clock.schedule_once(self.next_question, 1)

    def end_quiz(self):
        self.clear_widgets()
        result = Label(text=f"你答對了 {self.score} / 10 題", font_size=32)
        self.add_widget(result)

        if self.score < 6:
            tip = Label(text="【速算技巧】\n將十位與個位數相加後，插入中間即可。\n若超過10，記得進位！", font_size=20)
            self.add_widget(tip)


class BrainSpeedApp(App):
    def build(self):
        return QuizApp()


if __name__ == '__main__':
    BrainSpeedApp().run()
