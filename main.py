import sys
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QApplication

# Must set before QApplication is created
QApplication.setAttribute(Qt.AA_ShareOpenGLContexts)

from app.gui.login import LoginWindow

if __name__ == "__main__":
    app = QApplication(sys.argv)
    login_window = LoginWindow()
    login_window.show()
    sys.exit(app.exec_())