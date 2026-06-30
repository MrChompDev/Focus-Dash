import ast
import operator

from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLineEdit, QGridLayout, QPushButton, QHBoxLayout, QLabel
)


class CalculatorPage(QWidget):
    _OPERATORS = {
        ast.Add: operator.add, ast.Sub: operator.sub,
        ast.Mult: operator.mul, ast.Div: operator.truediv,
        ast.Pow: operator.pow,
    }

    def __init__(self):
        super().__init__()
        self._expression = ""
        self._history = []
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(12)

        title = QLabel("Calculator")
        title.setStyleSheet("color: #ffffff; font-size: 22px; font-weight: bold;")
        layout.addWidget(title)

        self.display = QLineEdit()
        self.display.setReadOnly(True)
        self.display.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.display.setFixedHeight(70)
        self.display.setStyleSheet("""
            QLineEdit {
                background-color: #1e1e1e;
                color: #ffffff;
                border: none;
                border-radius: 12px;
                padding: 8px 16px;
                font-size: 28px;
                font-weight: bold;
            }
        """)
        self.display.setText("0")
        layout.addWidget(self.display)

        self.history_label = QLabel("")
        self.history_label.setStyleSheet("color: #666; font-size: 12px;")
        self.history_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        layout.addWidget(self.history_label)

        grid = QGridLayout()
        grid.setSpacing(8)

        buttons = [
            ("C", 0, 0, 1), ("±", 0, 1, 1), ("%", 0, 2, 1), ("÷", 0, 3, 1),
            ("7", 1, 0, 1), ("8", 1, 1, 1), ("9", 1, 2, 1), ("×", 1, 3, 1),
            ("4", 2, 0, 1), ("5", 2, 1, 1), ("6", 2, 2, 1), ("−", 2, 3, 1),
            ("1", 3, 0, 1), ("2", 3, 1, 1), ("3", 3, 2, 1), ("+", 3, 3, 1),
            ("0", 4, 0, 2), (".", 4, 2, 1), ("=", 4, 3, 1),
        ]

        for text, row, col, colspan in buttons:
            btn = QPushButton(text)
            btn.setFixedHeight(56)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(self._on_button_click)

            if text in ("=",):
                style = """
                    QPushButton {
                        background-color: #6C63FF; color: white; border: none;
                        border-radius: 12px; font-size: 20px; font-weight: bold;
                    }
                    QPushButton:hover { background-color: #7B73FF; }
                """
            elif text in ("C", "±", "%"):
                style = """
                    QPushButton {
                        background-color: #3d3d3d; color: #ffffff; border: none;
                        border-radius: 12px; font-size: 18px; font-weight: bold;
                    }
                    QPushButton:hover { background-color: #4d4d4d; }
                """
            elif text in ("÷", "×", "−", "+"):
                style = """
                    QPushButton {
                        background-color: #2d2d2d; color: #6C63FF; border: none;
                        border-radius: 12px; font-size: 22px; font-weight: bold;
                    }
                    QPushButton:hover { background-color: #3d3d3d; }
                """
            else:
                style = """
                    QPushButton {
                        background-color: #2d2d2d; color: #ffffff; border: none;
                        border-radius: 12px; font-size: 18px; font-weight: bold;
                    }
                    QPushButton:hover { background-color: #3d3d3d; }
                """

            btn.setStyleSheet(style)
            layout_widget = QHBoxLayout()
            layout_widget.addWidget(btn)
            grid.addLayout(layout_widget, row, col, 1, colspan)

        layout.addLayout(grid)
        layout.addStretch()

    def _on_button_click(self):
        btn = self.sender()
        text = btn.text()

        if text == "C":
            self._expression = ""
            self.display.setText("0")
            self.history_label.setText("")
        elif text == "=":
            self._evaluate()
        elif text == "±":
            if self._expression and self._expression[0] == "-":
                self._expression = self._expression[1:]
            else:
                self._expression = "-" + self._expression
            self.display.setText(self._expression if self._expression else "0")
        elif text == "÷":
            self._expression += "/"
            self.display.setText(self._expression)
        elif text == "×":
            self._expression += "*"
            self.display.setText(self._expression)
        elif text == "−":
            self._expression += "-"
            self.display.setText(self._expression)
        else:
            if self.display.text() == "0" and text not in ".%":
                self._expression = text
            else:
                self._expression += text
            self.display.setText(self._expression)

    def _evaluate(self):
        if not self._expression:
            return
        try:
            expr = self._expression.replace("%", "/100")
            result = self._safe_eval(expr)
            self.history_label.setText(f"{self._expression} =")
            self._expression = str(result)
            self.display.setText(self._expression)
        except Exception:
            self.display.setText("Error")
            self._expression = ""

    def _safe_eval(self, expr):
        tree = ast.parse(expr, mode='eval')
        return self._eval_node(tree.body)

    def _eval_node(self, node):
        if isinstance(node, ast.Constant):
            return node.n
        elif isinstance(node, ast.UnaryOp):
            return self._eval_unary(node.op, self._eval_node(node.operand))
        elif isinstance(node, ast.BinOp):
            op_func = self._OPERATORS.get(type(node.op))
            if not op_func:
                raise ValueError("Unsupported operator")
            return op_func(self._eval_node(node.left), self._eval_node(node.right))
        raise ValueError("Invalid expression")

    def _eval_unary(self, op, operand):
        if isinstance(op, ast.UAdd):
            return +operand
        elif isinstance(op, ast.USub):
            return -operand
        raise ValueError("Invalid unary operator")
