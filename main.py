#!/usr/bin/env python3
"""Matplotlib スタイルエディタ - メインアプリケーション"""
import sys
from pathlib import Path

# プロジェクトルートをパスに追加
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QHBoxLayout,
    QMenuBar, QMessageBox
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QAction

from models.style import PlotStyle
from widgets.plot_canvas import PlotCanvas
from widgets.control_panel import ControlPanel


class MainWindow(QMainWindow):
    """メインウィンドウ"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Matplotlib スタイルエディタ")
        self.resize(1100, 700)

        # UI構築
        self._setup_ui()
        self._setup_menu()
        self._connect_signals()

        # 現在のスタイル状態（キャンバスから取得）
        self._current_style = self.canvas._current_style

    def _setup_ui(self):
        """UIをセットアップ"""
        central = QWidget()
        layout = QHBoxLayout(central)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(12)

        # プロットキャンバス（右側、伸縮可能）- 先に作成してスタイルを取得
        self.canvas = PlotCanvas()

        # コントロールパネル（左側）- キャンバスの初期スタイルを使用
        self.control_panel = ControlPanel()
        # キャンバスの初期スタイルをコントロールパネルに反映
        self.control_panel._style = self.canvas._current_style
        self.control_panel._update_ui_from_style()

        layout.addWidget(self.control_panel)
        layout.addWidget(self.canvas, 1)

        self.setCentralWidget(central)

    def _setup_menu(self):
        """メニューバーをセットアップ"""
        menubar = self.menuBar()

        # ファイルメニュー
        file_menu = menubar.addMenu("ファイル")

        export_action = QAction("スタイルをエクスポート...", self)
        export_action.setShortcut("Ctrl+S")
        export_action.triggered.connect(self.control_panel._export_json)
        file_menu.addAction(export_action)

        file_menu.addSeparator()

        quit_action = QAction("終了", self)
        quit_action.setShortcut("Ctrl+Q")
        quit_action.triggered.connect(self.close)
        file_menu.addAction(quit_action)

        # ヘルプメニュー
        help_menu = menubar.addMenu("ヘルプ")

        about_action = QAction("このアプリについて", self)
        about_action.triggered.connect(self._show_about)
        help_menu.addAction(about_action)

    def _connect_signals(self):
        """シグナルを接続"""
        self.control_panel.style_changed.connect(self._on_style_changed)

    def _on_style_changed(self, style: PlotStyle):
        """スタイル変更時の処理"""
        self._current_style = style
        self.canvas.update_style(style)

    def _show_about(self):
        """アプリ情報を表示"""
        QMessageBox.about(
            self,
            "Matplotlib スタイルエディタ",
            "Matplotlibグラフのスタイルをリアルタイムで調整できるツールです。\n\n"
            "機能:\n"
            "- 線の色・太さ・スタイルをGUIで調整\n"
            "- グリッド表示の切り替え\n"
            "- スタイル設定のJSON/Pythonコード出力\n\n"
            "Made with PySide6 + Matplotlib"
        )


def main():
    """アプリケーションのエントリーポイント"""
    # High DPI対応
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )

    app = QApplication(sys.argv)
    app.setStyle("Fusion")  # クロスプラットフォームで一貫した見た目

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
