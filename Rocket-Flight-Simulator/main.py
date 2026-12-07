"""
main.py
───────
Entry point.  Run with:

    python main.py

Requires:  pip install PyQt5 matplotlib numpy
For MP4 export also install ffmpeg (https://ffmpeg.org/download.html).
"""

import sys
from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui import QPalette, QColor

from config import BG, BG2, CARD, BORDER, WHITE, MUTED
from gui    import MainWindow


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    # Apply the dark palette app-wide so system widgets also look right
    palette = QPalette()
    palette.setColor(QPalette.Window,          QColor(BG))
    palette.setColor(QPalette.WindowText,      QColor(WHITE))
    palette.setColor(QPalette.Base,            QColor(BG2))
    palette.setColor(QPalette.AlternateBase,   QColor(CARD))
    palette.setColor(QPalette.Text,            QColor(WHITE))
    palette.setColor(QPalette.Button,          QColor(CARD))
    palette.setColor(QPalette.ButtonText,      QColor(WHITE))
    palette.setColor(QPalette.Highlight,       QColor(BORDER))
    palette.setColor(QPalette.HighlightedText, QColor(WHITE))
    app.setPalette(palette)

    win = MainWindow()
    win.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
