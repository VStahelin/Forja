"""Catalog cache and sandbox refresh. The model workspace is tested in hub/estudio."""
import json
import unittest
from unittest import mock
import urllib.request
from playwright.sync_api import sync_playwright
from tests import test_viewer_global as fixtures
from Tools.asset_build import asset_build
from Tools._resolve import resolve_asset
from Tools.sandbox import create_sandbox


class ViewerSessionTests(unittest.TestCase):
    setUp = fixtures.ViewerGlobalTests.setUp
    _close_server = fixtures.ViewerGlobalTests._close_server

    def test_selected_catalog_does_not_scan_other_projects_and_caches_manifest(self):
        with mock.patch.object(self.global_server, 'list_projects', side_effect=AssertionError('Global scan during selection')):
            with urllib.request.urlopen(self.global_url + '/api/catalog?project=proj_a&asset=hero') as response:
                data = json.load(response)
            self.assertEqual(data['id'], 'proj_a')
        from Tools.project_manifest import load_project
        self.global_server._project_metadata.clear()
        with mock.patch('Tools.viewer_server.load_project', wraps=load_project) as loader:
            self.global_server.project_data(self.proj_a)
            self.global_server.project_data(self.proj_a)
            self.assertEqual(loader.call_count, 1)
            manifest = self.proj_a / 'project.json'
            data = json.loads(manifest.read_text()); data['name'] = 'Renamed'
            manifest.write_text(json.dumps(data))
            self.assertEqual(self.global_server.project_data(self.proj_a)['name'], 'Renamed')
            self.assertEqual(loader.call_count, 2)

    def test_sandbox_replaces_content_without_reload_or_transform_loss(self):
        asset_build(f"{self.proj_a}#hero", stages="model,uv,texture")
        sandbox = create_sandbox(self.proj_a, 'test_scene')
        model = resolve_asset(f"{self.proj_a}#hero").model
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=True, args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-webgl"])
            try:
                page = browser.new_page()
                page.goto(self.global_url + '/sandbox/proj_a/test_scene/')
                page.wait_for_function('window.__VIEWER_READY__ === true')
                page.evaluate("window.token=1; window.handle=__CURRENT_SANDBOX__.instances[0]; handle.object.position.x=9; window.oldContent=handle.object.children[0]")
                doc = json.loads(model.read_text()); doc['name'] = 'changed sandbox model'
                model.write_text(json.dumps(doc))
                page.wait_for_function('handle.object.children[0] !== window.oldContent', timeout=10000)
                self.assertEqual(page.evaluate('[window.token, handle === __CURRENT_SANDBOX__.instances[0], handle.object.position.x]'), [1, True, 9])
                page.evaluate('window.oldContent=handle.object.children[0]; __CURRENT_SANDBOX__.refreshInstances()')
                self.assertTrue(page.evaluate('handle.object.children[0] === window.oldContent'))
            finally:
                browser.close()
