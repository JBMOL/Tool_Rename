"""Dark theme for the Maya controls."""
import os

from maya import OpenMayaUI

try:
    from PySide6 import QtWidgets
    from shiboken6 import wrapInstance
except ImportError:
    from PySide2 import QtWidgets
    from shiboken2 import wrapInstance


STYLE = """
QWidget { background-color: #0F1012; color: #F7F8F8; font-size: 11px; font-weight: 400; }
QLabel[role="appName"] { font-size: 14px; font-weight: 700; }
QLabel[role="sectionLabel"] { color: #8A8F98; font-size: 9px; font-weight: 600; }
QLabel[role="hint"] { color: #8A8F98; font-size: 10px; }

/* Leave room for the 2px focus border within Maya's control height. */
QPushButton { background-color: #1F2126; border: 1px solid #2C2E34; border-radius: 0px; padding: 0px 8px; min-height: 24px; }
QPushButton:hover { background-color: #26282D; }
QPushButton:focus, QPushButton:pressed { border: 2px solid #828FFF; }
QPushButton[role="secondaryAction"] { background-color: #26282D; }
QPushButton[role="secondaryAction"]:hover { background-color: #2C2E34; }
QPushButton[role="accent"] { background-color: #5E6AD2; color: #FFFFFF; font-weight: 600; }
QPushButton[role="accent"]:hover { background-color: #4F5BC0; }
QPushButton[role="confirm"] { background-color: #59D498; color: #0B0C0E; font-weight: 600; min-height: 26px; }
QPushButton[role="confirm"]:hover { background-color: #6BDDA8; }
QPushButton[role="danger"] { background-color: #FF6161; color: #0B0C0E; font-weight: 600; min-height: 26px; }
QPushButton[role="danger"]:hover { background-color: #FF7A7A; }

QLineEdit, QTextEdit, QPlainTextEdit, QComboBox {
    background-color: #17181B; border: 1px solid #2C2E34; border-radius: 6px;
    padding: 0px 8px; selection-background-color: #252840; selection-color: #F7F8F8;
}
QLineEdit, QComboBox { min-height: 28px; }
QLineEdit[role="joinedField"] { border-radius: 0px; }
QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus, QComboBox:focus { border: 2px solid #828FFF; }
QComboBox QAbstractItemView { background-color: #1F2126; selection-background-color: #252840; selection-color: #F7F8F8; }
QCheckBox::indicator { width: 14px; height: 14px; background-color: #17181B; border: 1px solid #6B6F78; border-radius: 3px; }
QCheckBox::indicator:checked { background-color: #5E6AD2; border: 1px solid #5E6AD2; image: url("__CHECK_ICON__"); }
QWidget:disabled { color: #5A5E66; }
QPushButton:disabled, QPushButton[role="secondaryAction"]:disabled, QPushButton[role="accent"]:disabled, QLineEdit:disabled { background-color: #17181B; color: #5A5E66; border: none; }
QTextEdit[role="previewSuccess"], QPlainTextEdit[role="previewSuccess"] { border-left: 3px solid #59D498; }
QTextEdit[role="previewError"], QPlainTextEdit[role="previewError"] { border-left: 3px solid #FF6161; }
QTextEdit[role="previewSelected"], QPlainTextEdit[role="previewSelected"] { border-left: 3px solid #5E6AD2; }
""".replace("__CHECK_ICON__", os.path.join(os.path.dirname(__file__), "icons", "check.svg").replace("\\", "/"))


def _widget(control, window=False):
    pointer = (OpenMayaUI.MQtUtil.findWindow(control) if window
               else OpenMayaUI.MQtUtil.findControl(control))
    if not pointer:
        raise RuntimeError("Could not find Maya UI control: {}".format(control))
    return wrapInstance(int(pointer), QtWidgets.QWidget)


def tag(control, role):
    widget = _widget(control)
    widget.setProperty("role", role)
    widget.style().unpolish(widget)
    widget.style().polish(widget)


def apply(window):
    _widget(window, window=True).setStyleSheet(STYLE)
