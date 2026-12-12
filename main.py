"""
PyRun v0.1 — minimal local Python editor and runner.
Personal-code runner, NOT a security sandbox.
"""
#Credit - @EQHdev
#Telegram - @EQingHaw

from contextlib import redirect_stdout, redirect_stderr
from io import StringIO
from pathlib import Path
import traceback

from kivy.app import App
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput


STARTER_CODE = (
    '# Welcome to PyRun!\n'
    'print("Hello, world!")\n'
    '\n'
    'name = "Python"\n'
    'print("Running", name)\n'
)


class PyRunApp(App):
    title = "PyRun"

    def build(self):
        self.current_file = "main.py"
        self.storage = Path(self.user_data_dir) / "projects"
        self.storage.mkdir(parents=True, exist_ok=True)

        root = BoxLayout(orientation="vertical", padding=dp(10), spacing=dp(8))

        header = BoxLayout(size_hint_y=None, height=dp(42), spacing=dp(8))
        header.add_widget(Label(
            text="[b]PyRun[/b]  [color=88bbff]v0.1[/color]",
            markup=True, halign="left", valign="middle"
        ))
        self.filename = TextInput(
            text=self.current_file, multiline=False,
            size_hint_x=0.55, hint_text="filename.py"
        )
        header.add_widget(self.filename)
        root.add_widget(header)

        self.editor = TextInput(
            text=STARTER_CODE,
            multiline=True,
            font_name="Roboto",
            font_size=dp(15),
            size_hint_y=0.68,
            padding=(dp(10), dp(10)),
            tab_width=4,
            hint_text="Write Python code here..."
        )
        root.add_widget(self.editor)

        actions = BoxLayout(size_hint_y=None, height=dp(46), spacing=dp(6))
        for label, callback in [
            ("Run", self.run_code),
            ("Save", self.save_file),
            ("Open", self.show_files),
            ("New", self.new_file),
        ]:
            btn = Button(text=label)
            btn.bind(on_release=callback)
            actions.add_widget(btn)
        root.add_widget(actions)

        root.add_widget(Label(
            text="[b]Output / Console[/b]",
            markup=True, size_hint_y=None, height=dp(25),
            halign="left", valign="middle"
        ))

        output_scroll = ScrollView(size_hint_y=0.30)
        self.output = TextInput(
            text="PyRun ready. Press Run to execute your script.",
            readonly=True, multiline=True,
            font_name="Roboto", font_size=dp(13),
            size_hint_y=None, height=dp(170),
            background_color=(0.08, 0.09, 0.12, 1),
            foreground_color=(0.88, 0.92, 0.96, 1),
            cursor_blink=False
        )
        self.output.bind(minimum_height=self.output.setter("height"))
        output_scroll.add_widget(self.output)
        root.add_widget(output_scroll)
        return root

    def safe_filename(self):
        name = self.filename.text.strip() or "main.py"
        name = Path(name).name
        if not name.endswith(".py"):
            name += ".py"
        self.filename.text = name
        return name

    def save_file(self, *_):
        name = self.safe_filename()
        path = self.storage / name
        try:
            path.write_text(self.editor.text, encoding="utf-8")
            self.current_file = name
            self.output.text = f"Saved: {name}\nStored in PyRun's private app folder."
        except Exception:
            self.output.text = traceback.format_exc()

    def new_file(self, *_):
        self.filename.text = "untitled.py"
        self.editor.text = ""
        self.current_file = "untitled.py"
        self.output.text = "New file created."

    def show_files(self, *_):
        files = sorted(self.storage.glob("*.py"))
        content = BoxLayout(orientation="vertical", spacing=dp(6), padding=dp(8))
        scroll = ScrollView()
        listing = BoxLayout(
            orientation="vertical", spacing=dp(5), size_hint_y=None
        )
        listing.bind(minimum_height=listing.setter("height"))

        if not files:
            listing.add_widget(Label(
                text="No saved scripts yet. Save a file first.",
                size_hint_y=None, height=dp(45)
            ))

        for path in files:
            btn = Button(text=path.name, size_hint_y=None, height=dp(42))
            btn.bind(on_release=lambda instance, p=path: self.load_file(p))
            listing.add_widget(btn)

        scroll.add_widget(listing)
        content.add_widget(scroll)
        close_btn = Button(text="Close", size_hint_y=None, height=dp(42))
        content.add_widget(close_btn)
        popup = Popup(
            title="Open a Python file", content=content,
            size_hint=(0.88, 0.78)
        )
        close_btn.bind(on_release=popup.dismiss)
        for child in listing.children:
            if isinstance(child, Button):
                child.bind(on_release=lambda *_: popup.dismiss())
        self._file_popup = popup
        popup.open()

    def load_file(self, path):
        try:
            self.editor.text = path.read_text(encoding="utf-8")
            self.filename.text = path.name
            self.current_file = path.name
            self.output.text = f"Opened: {path.name}"
        except Exception:
            self.output.text = traceback.format_exc()
        if hasattr(self, "_file_popup"):
            self._file_popup.dismiss()

    def run_code(self, *_):
        code = self.editor.text
        filename = self.safe_filename()
        stdout_buffer = StringIO()
        stderr_buffer = StringIO()
        namespace = {"__name__": "__main__", "__file__": filename}
        self.output.text = "Running..."

        try:
            compiled = compile(code, filename, "exec")
            with redirect_stdout(stdout_buffer), redirect_stderr(stderr_buffer):
                exec(compiled, namespace, namespace)

            result = stdout_buffer.getvalue()
            errors = stderr_buffer.getvalue()
            self.output.text = result or "(Program finished with no output.)"
            if errors:
                self.output.text += "\n[stderr]\n" + errors
            self.output.text += "\n\n[Finished]"
        except Exception:
            self.output.text = (
                stdout_buffer.getvalue()
                + stderr_buffer.getvalue()
                + traceback.format_exc()
            )


if __name__ == "__main__":
    PyRunApp().run()
