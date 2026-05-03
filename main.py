import sys
from PyQt5.QtCore import Qt, QCoreApplication

# ✅ MUST BE FIRST (BEFORE QApplication OR ANY WIDGET IMPORT)
QCoreApplication.setAttribute(Qt.AA_ShareOpenGLContexts)

from PyQt5.QtWidgets import QApplication
from app.gui.login import LoginWindow

if __name__ == "__main__":
    app = QApplication(sys.argv)

    window = LoginWindow()
    window.show()

    sys.exit(app.exec_())