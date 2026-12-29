# SPDX-License-Identifier: GPL-3.0-or-later
"""Glasma Alerts is found by names spread over several files. A wrong one fails
silently: the windows would just stay as they are."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
read = lambda path: (ROOT / path).read_text()


class AlertsNames(unittest.TestCase):
    def test_the_environment_names_the_loader(self):
        key, = json.loads(read('components/glasma-alerts/src/loader.json'))['Keys']
        self.assertIn(f'QT_QPA_GENERIC_PLUGINS="{key}$', read('install.sh'))

    def test_both_installers_put_the_plugins_where_they_are_looked_for(self):
        parts = re.findall(r'QStringLiteral\("(glasma/\w+)"\)', read('components/glasma-alerts/src/loader.cpp'))
        self.assertEqual(sorted(parts), ['glasma/glasmaalerts_auth', 'glasma/glasmaalerts_menus', 'glasma/glasmaalerts_widgets'])
        for part in parts:
            folder, name = part.split('/')
            self.assertIn(f'glasma-alerts" {name}.so {folder}', read('install.sh'))
        for path in [f'{part}.so' for part in parts] + ['generic/glasmaalerts.so']:
            self.assertIn(f'/qt6/plugins/{path}"', read('scripts/install-system.sh'))

    def test_uninstalling_removes_what_was_installed(self):
        uninstall = read('uninstall.sh')
        for path in ('generic/glasmaalerts.so', 'glasma/glasmaalerts_widgets.so', 'glasma/glasmaalerts_menus.so',
                     'glasma/glasmaalerts_auth.so', 'env/glasma-alerts.sh'):
            self.assertIn(f'/{path}"', uninstall)

    def test_turning_it_off_removes_every_part(self):
        parts = re.findall(r'"glasma/glasmaalerts_(\w+)"', read('components/glasma-alerts/src/loader.cpp'))
        off, = re.findall(r'glasmaalerts_\{([\w,]+)\}\.so', read('install.sh'))
        self.assertEqual(sorted(off.split(',')), sorted(parts))

    def test_the_style_sheet_knows_a_marked_menu(self):
        # The plugin draws the panel in the shape the style gives a menu, and
        # only if the style leaves that panel out.
        menus = read('components/glasma-alerts/src/menus.cpp')
        css = read('components/glasma-style/contents/css/glasma.css')
        name, = re.findall(r'glassName = QStringLiteral\("(\w+)"\)', menus)
        rule, = re.findall(rf'(?m)^{name} menu \{{([^}}]*)\}}', css)
        self.assertEqual(rule.split(), 'background-color: transparent; border-color: transparent;'.split())
        radius, = re.findall(r'Radius = (\d+);', menus)
        menu, = re.findall(r'(?m)^menu \{([^}]*)\}', css)
        self.assertIn(f'border-radius: {radius}px;', menu)

    def test_the_style_sheet_knows_the_default_button(self):
        name, = re.findall(r'name = QStringLiteral\("(\w+)"\)', read('components/glasma-alerts/src/defaultbutton.cpp'))
        self.assertRegex(read('components/glasma-style/contents/css/glasma.css'), rf'(?m)^{name} button,$')

    def test_the_password_window_keeps_the_interface_of_the_agent(self):
        # What the agent (Plasma 6.3 to 6.8) sets, reads, connects to and calls.
        window = read('components/glasma-alerts/qml/QuickAuthDialog.qml')
        for name in ('password', 'inlineMessageType', 'inlineMessageText', 'identitiesModel', 'identitiesCurrentIndex',
                     'selectedIdentity', 'mainText', 'descriptionString', 'descriptionActionId', 'descriptionVendorName',
                     'descriptionVendorUrl'):
            self.assertRegex(window, rf'(?m)^    property (alias|\w+) {name}\b')
        for name in ('signal accept', 'signal reject', 'signal userSelected', 'function authenticationFailure', 'function request'):
            self.assertRegex(window, rf'(?m)^    {name}\(\)')


if __name__ == '__main__':
    unittest.main()
