#!/usr/bin/env python3
"""Integration assertions for an isolated Shell with fixture.js already running.

Pass its session bus address as the sole argument. The isolated Shell must have
unsafe_mode enabled by a test driver; never enable that on a user's desktop.
"""
import ast
import json
import subprocess
import sys
import time

BUS = sys.argv[1]
UUID = 'quick-settings-tray@soltros'
TRAY = f'Main.extensionManager.lookup("{UUID}").stateObj._tray'


def call(dest, path, method, *args):
    return subprocess.check_output(['gdbus', 'call', '--address', BUS,
        '--dest', dest, '--object-path', path, '--method', method, *args], text=True).strip()


def evaluate(expression):
    result = call('org.gnome.Shell', '/org/gnome/Shell', 'org.gnome.Shell.Eval',
        f'JSON.stringify(({expression}))')
    assert result.startswith('(true,'), result
    return json.loads(json.loads(ast.literal_eval(result.split(',', 1)[1].strip()[:-1])))


def wait_for(expression, expected):
    deadline = time.monotonic() + 15
    while time.monotonic() < deadline:
        value = evaluate(expression)
        if value == expected:
            return
        time.sleep(.2)
    raise AssertionError((expression, value, expected))


def fixture(method, *args):
    return call('org.soltros.TrayFixture', '/TestControl',
        'org.soltros.TrayFixture.' + method, *args)


evaluate(f'(()=>{{{TRAY}._clearMenu();return true;}})()')
wait_for(f'{TRAY}._items.size', 14)
wait_for(f'[...{TRAY}._items.values()].filter(b=>b.visible).length', 14)
assert evaluate(f'{TRAY}._rows.get_n_children()') == 3
assert evaluate(f'[...{TRAY}._items.keys()].some(i=>i.uniqueId === "org.soltros.TrayFixture")')
print('PASS: 14 icons, both registration styles, overflow rows, activation-only item')

fixture('SetStatus', '1', 'Active')
fixture('SetStatus', '1', 'Passive')
wait_for(f'[...{TRAY}._items.values()].filter(b=>b.visible).length', 13)
fixture('SetStatus', '1', 'NeedsAttention')
wait_for(f'[...{TRAY}._items.values()].filter(b=>b.has_style_class_name("needs-attention")).length', 1)
print('PASS: passive and attention state changes')

evaluate(f'(()=>{{const t={TRAY};Main.panel.statusArea.quickSettings.menu.open();'
         't._showMenu([...t._items.keys()].find(i=>i.id === "tray-test-0"));return true;})()')
wait_for(f'{TRAY}.menu.numMenuItems', 5)
before = evaluate(f'{TRAY}.menu._getMenuItems().map(i=>i.label.text)')
deadline = time.monotonic() + 10
while time.monotonic() < deadline:
    time.sleep(.3)
    after = evaluate(f'{TRAY}.menu._getMenuItems().map(i=>i.label.text)')
    if before != after and sorted(before) == sorted(after):
        break
else:
    raise AssertionError((before, after))
evaluate(f'(()=>{{{TRAY}._client._client.getItem(1).handleEvent("clicked", null, 0);return true;}})()')
time.sleep(.3)
assert 'clicked:' in fixture('Events')
print('PASS: menu content, live reordering, action delivery')

evaluate(f'(()=>{{const t={TRAY};t._showMenu([...t._items.keys()].find(i=>i.id === "tray-test-13"));return true;}})()')
time.sleep(.3)
assert 'activate' in fixture('Events')
print('PASS: activation without a DBusMenu')

for _ in range(3):
    assert evaluate(f'Main.extensionManager.disableExtension("{UUID}")')
    wait_for(f'Main.extensionManager.lookup("{UUID}").stateObj._tray', None)
    assert evaluate(f'Main.extensionManager.enableExtension("{UUID}")')
    wait_for(f'{TRAY}._items.size', 14)
    wait_for(f'[...{TRAY}._items.values()].filter(b=>b.visible).length', 14)
print('PASS: three disable/re-enable cycles with running applications')
fixture('Quit')
wait_for(f'{TRAY}._items.size', 0)
assert evaluate(f'{TRAY}._empty.visible')
print('PASS: application exit removes icons and restores empty state')
