from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from camera_scanner import CameraScanner
from kivy.core.audio import SoundLoader

class QRApp(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.scanner = CameraScanner(callback=self.on_code_detected)
        self.add_widget(self.scanner)

    def on_code_detected(self, code_text):
        print(f"Code detected: {code_text}")
        sound = SoundLoader.load('assets/beep.mp3')
        if sound:
            sound.play()

class QRCodeApp(App):
    def build(self):
        return QRApp()

if __name__ == '__main__':
    QRCodeApp().run()
