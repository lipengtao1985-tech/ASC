"""Resolve an installed model on demand, with a bounded Ollama startup."""
import os
from pathlib import Path
import shutil
import subprocess
import time

from local_models import LM_PREFIX, NETWORK_ERRORS, discover, inventory


def _executable():
    found = shutil.which('ollama')
    if found:
        return found
    candidates = [Path('/Applications/Ollama.app/Contents/Resources/ollama'),
                  Path.home()/'Applications/Ollama.app/Contents/Resources/ollama']
    if os.environ.get('LOCALAPPDATA'):
        candidates.append(Path(os.environ['LOCALAPPDATA'])/'Programs'/'Ollama'/'ollama.exe')
    return next((str(path) for path in candidates if path.is_file()), None)


def tags(session, model=''):
    if model and model.startswith(LM_PREFIX):
        try:
            return inventory(session, 'lmstudio')
        except NETWORK_ERRORS as exc:
            raise ValueError('请启动 LM Studio 本地服务后刷新模型。') from exc
    if model:
        try:
            return inventory(session, 'ollama')
        except NETWORK_ERRORS:
            pass
    else:
        available, online = discover(session)
        if available or 'ollama' in online:
            return available
    # Only a user request may start the daemon. Timer checks are read-only.
    executable = _executable()
    if executable:
        try:
            subprocess.Popen([executable, 'serve'], stdin=subprocess.DEVNULL,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                             creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0),
                             close_fds=True)
            deadline = time.monotonic() + 10
            while time.monotonic() < deadline:
                time.sleep(.5)
                try:
                    return inventory(session, 'ollama')
                except NETWORK_ERRORS:
                    pass
        except OSError:
            pass
    raise ValueError('本地服务未就绪，请启动 Ollama 或 LM Studio 本地服务后刷新模型。')
