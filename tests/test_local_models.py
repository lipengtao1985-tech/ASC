import json
import os
import subprocess
import sys
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from unittest.mock import patch

import requests
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
from PySide6.QtWidgets import QApplication, QWidget
from local_models import LM_PREFIX, base_url, discover, require_model
from model_picker import ModelPicker
from ollama_service import tags


class Service(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send_json(self, body, status=200):
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(body).encode())

    def do_GET(self):
        value = self.server.inventory.get(self.path)
        if value == 'redirect':
            self.send_response(302)
            self.send_header('Location', '/should-not-follow')
            self.end_headers()
        elif value is None:
            self.send_json({}, 503)
        else:
            self.send_json({'models': value})

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        self.server.calls.append((self.path, body))
        if self.path == '/v1/chat/completions':
            self.send_json({'choices': [{'message': {'content': '{"ok":true}'}, 'finish_reason':'stop'}]})
        elif self.path == '/api/chat':
            self.send_json({'message': {'content':'{"ok":true}'}, 'done':True})
        else:
            self.send_json({}, 404)


class Panel(QWidget):
    executing = False

    def busy(self):
        return False


class ServiceFixture:
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(('127.0.0.1', 0), Service)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(2)

    def setUp(self):
        port = str(self.server.server_port)
        env = patch.dict(os.environ, {'OLLAMA_HOST': '127.0.0.1:' + port, 'ASC_LM_STUDIO_PORT': port,
                                      'HTTP_PROXY': 'http://127.0.0.1:1'})
        env.start()
        self.addCleanup(env.stop)
        self.server.inventory = {}
        self.server.calls = []
        self.session = requests.Session()
        self.addCleanup(self.session.close)


class LocalModelTests(ServiceFixture, unittest.TestCase):
    def test_custom_models_execute_with_correct_provider(self):
        from ai_planner import chat
        self.server.inventory.update({'/api/tags':[{'name':'local/test:one'}],
                                      '/api/v1/models':[{'type':'llm','key':'local/test:one'}]})
        for name, endpoint in [('local/test:one', '/api/chat'),
                               (LM_PREFIX + 'local/test:one','/v1/chat/completions')]:
            current = require_model(tags(self.session, name), name)
            result = chat(current, [{'role':'user','content':'ok'}], {'type':'object'}, self.session)
            self.assertTrue(result['ok'])
            path, body = self.server.calls[-1]
            self.assertEqual(path, endpoint)
            self.assertEqual(body['model'], 'local/test:one')
        self.assertEqual(body['response_format']['type'], 'json_schema')
        with self.assertRaises(ValueError):
            require_model(tags(self.session, 'removed'), 'removed')

    def test_loopback_only_and_no_redirects(self):
        with patch.dict(os.environ, {'OLLAMA_HOST':'https://example.org:9999',
                                     'ASC_LM_STUDIO_PORT':'1234@example.org'}):
            self.assertEqual(base_url('ollama'), 'http://127.0.0.1:11434')
            self.assertEqual(base_url('lmstudio'), 'http://127.0.0.1:1234')
        self.server.inventory.update({'/api/tags':'redirect',
                                      '/should-not-follow':[{'name':'wrong'}]})
        self.assertEqual(discover(self.session), ([], []))
        self.assertFalse(self.session.trust_env)


    def test_picker_in_clean_qt_process(self):
        # OVITO can create a non-widget QCoreApplication in another test.
        result = subprocess.run([sys.executable, __file__], capture_output=True,
                                text=True, timeout=120)
        self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == '__main__':
    class PickerTests(ServiceFixture, unittest.TestCase):
        app = QApplication([])

        def wait_for(self, predicate):
            deadline = time.monotonic() + 12
            while time.monotonic() < deadline:
                self.app.processEvents()
                if predicate():
                    return
                time.sleep(.01)
            self.fail('Model selector did not update in time')

        def test_before_install_and_live_updates(self):
            self.server.inventory['/api/tags'] = [
                {'name':'custom:7b', 'size':20}, {'name':'other:2b', 'size':5},
                {'name':'custom:7b'}, {'name':'qwen3-embedding:0.6b'},
                {'name':'remote:cloud'}, {'name':'remote', 'remote_host':'https://example.org'},
                {'name':'vector', 'capabilities':['embedding']}, {}, None]
            panel = Panel()
            picker = ModelPicker(panel)
            picker.restore('custom:7b')
            self.wait_for(lambda: picker.count() == 2)
            self.assertEqual(picker.currentText(), 'custom:7b')
            self.assertEqual(self.server.calls, [])
            picker.setCurrentText('other:2b')
            self.server.inventory['/api/tags'].append({'model':'new-owner/llm:v2'})
            picker.refresh()
            self.wait_for(lambda: picker.count() == 3)
            self.assertEqual(picker.currentText(), 'other:2b')
            panel.executing = True
            self.server.inventory['/api/tags'] = [{'name':'new-owner/llm:v2'}]
            picker.refresh()
            self.assertFalse(picker.pending)
            self.assertEqual(picker.count(), 3)
            panel.executing = False
            picker.refresh()
            self.wait_for(lambda: picker.count() == 1)
            self.assertEqual(picker.currentText(), 'new-owner/llm:v2')
            picker.timer.stop()

        def test_install_after_launch_and_reconnect(self):
            panel = Panel()
            picker = ModelPicker(panel)
            statuses = []
            picker.status.connect(statuses.append)
            picker.timer.setInterval(100)
            self.wait_for(lambda: len(statuses) > 0)
            self.assertEqual(picker.count(), 0)
            self.server.inventory['/api/tags'] = []
            self.wait_for(lambda: '未发现' in statuses[-1])
            self.server.inventory['/api/tags'] = [{'name':'fresh:1b'}]
            self.wait_for(lambda: picker.currentText() == 'fresh:1b')
            self.server.inventory.clear()
            self.wait_for(lambda: picker.count() == 0)
            self.server.inventory['/api/v1/models'] = [
                {'key':'new/model','type':'llm'}, {'key':'encoder','type':'embedding'}]
            self.wait_for(lambda: picker.currentText() == LM_PREFIX + 'new/model')
            picker.timer.stop()

    unittest.main(defaultTest='PickerTests')
