"""Explicit local executable selection. Never downloads or executes a selection."""
import json, os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT/'app'))

def configure():
    from ui_i18n import install
    install()
    from PySide6.QtWidgets import QApplication, QMessageBox, QFileDialog
    from paths import DATA, SETTINGS
    app = QApplication.instance() or QApplication([])
    engine_name = 'atomsk.exe' if os.name == 'nt' else 'atomsk'
    setup = 'Configure-Atomsk.cmd' if os.name == 'nt' else '.venv/bin/python configure.py'
    answer = QMessageBox.question(None, '配置 Atomsk',
        f'尚未找到 Atomsk 引擎。是否选择已安装的 {engine_name}？\n'
        f'选择“否”可先使用查看和 ASE 功能；以后运行 {setup} 配置。',
        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
    if answer != QMessageBox.StandardButton.Yes:
        return
    filename, _ = QFileDialog.getOpenFileName(None, '选择官方 Atomsk 引擎', '', 'Atomsk (*)')
    if not filename:
        return
    selected = Path(filename).resolve()
    if not selected.is_file() or selected.name.lower() != engine_name or (os.name != 'nt' and not os.access(selected, os.X_OK)):
        QMessageBox.warning(None, '路径无效', f'请选择实际存在且可执行的 {engine_name}。')
        return
    settings = dict(SETTINGS, atomsk_engine=str(selected))
    tmp = DATA/'settings.json.tmp'
    tmp.write_text(json.dumps(settings, ensure_ascii=False, indent=2), encoding='utf8')
    tmp.replace(DATA/'settings.json')

if __name__ == '__main__':
    configure()
