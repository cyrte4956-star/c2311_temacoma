import os
import sys

os.environ["OPENCV_VIDEOIO_MSMF_ENABLE_HW_TRANSFORMS"] = "0"

from PySide6.QtWidgets import QApplication
from ui import STYLE, MainWindow

app = QApplication(sys.argv)
app.setStyleSheet(STYLE)
window = MainWindow()
window.showMaximized()
sys.exit(app.exec())
