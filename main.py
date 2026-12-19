"""Простой русскоязычный интерфейс Tatarin-AI на Kivy.

Если Kivy не установлен, файл можно импортировать для проверки модулей.
"""

try:
    from kivy.app import App
    from kivy.uix.boxlayout import BoxLayout
    from kivy.uix.label import Label
    from kivy.uix.textinput import TextInput
    from kivy.uix.button import Button
    from kivy.uix.spinner import Spinner
    KIVY_AVAILABLE = True
except ImportError:
    KIVY_AVAILABLE = False

from rules import classify_score


if KIVY_AVAILABLE:
    class TatarinRoot(BoxLayout):
        """Главный экран: ввод очков и показ результата раздачи."""

        def __init__(self, **kwargs):
            super().__init__(orientation="vertical", padding=16, spacing=10, **kwargs)
            self.add_widget(Label(text="Tatarin-AI — помощник по игре «Белка»",
                                  size_hint_y=None, height=55))
            self.a = TextInput(hint_text="Очки команды A", multiline=False,
                               input_filter="int")
            self.b = TextInput(hint_text="Очки команды B", multiline=False,
                               input_filter="int")
            self.eggs = Spinner(text="Яйца: 2 глаза", values=("Яйца: 2 глаза",
                              "Яйца: 4 глаза"), size_hint_y=None, height=48)
            self.result = Label(text="Введите очки двух команд. Сумма должна быть 120.")
            self.add_widget(self.a)
            self.add_widget(self.b)
            self.add_widget(self.eggs)
            self.add_widget(Button(text="Проверить результат", on_press=self.calculate,
                                   size_hint_y=None, height=52))
            self.add_widget(self.result)

        def calculate(self, *_):
            """Проверяет сумму и выводит название результата."""
            try:
                a, b = int(self.a.text), int(self.b.text)
                award = 4 if self.eggs.text.endswith("4 глаза") else 2
                data = classify_score(a, b, eggs_award=award)
                winner = "Ничья" if data["winner"] is None else f"Команда {data['winner']}"
                self.result.text = (
                    f"{data['result']}\nПобедитель: {winner}\n"
                    f"Очки партии: {data['party_points']}"
                )
            except (ValueError, TypeError) as error:
                self.result.text = f"Проверьте ввод: {error}"


    class TatarinAIApp(App):
        """Запускает приложение."""

        def build(self):
            return TatarinRoot()


if __name__ == "__main__":
    if not KIVY_AVAILABLE:
        raise SystemExit("Для интерфейса установите Kivy. Ядро правил доступно без Kivy.")
    TatarinAIApp().run()
