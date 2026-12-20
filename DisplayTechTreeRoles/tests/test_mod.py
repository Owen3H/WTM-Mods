from __future__ import absolute_import

import imp
import json
import os
import sys
import types
import unittest


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class IconResource(object):
    def __init__(self, size):
        self.size = size

    def dyn(self, label):
        return lambda: (self.size, label)


class VehicleNode(object):
    def __init__(self, label):
        self.item = type('Vehicle', (object,), {'roleLabel': label})()

    def getItem(self):
        return self.item


class Event(object):
    def __init__(self):
        self.handlers = []

    def __iadd__(self, handler):
        self.handlers.append(handler)
        return self

    def __isub__(self, handler):
        self.handlers.remove(handler)
        return self

    def fire(self, *args):
        for handler in list(self.handlers):
            handler(*args)


class Templates(object):
    @staticmethod
    def createLabel(text, tooltip=None):
        return {'type': 'Label', 'text': text, 'tooltip': tooltip}

    @staticmethod
    def createColorChoice(text, varName, value, enableAlpha=False):
        return {'type': 'ColorChoice', 'text': text, 'varName': varName,
                'value': value, 'alpha': enableAlpha}

    @staticmethod
    def createSlider(text, varName, value, minimum, maximum, step, **kwargs):
        return {'type': 'Slider', 'text': text, 'varName': varName, 'value': value,
                'minimum': minimum, 'maximum': maximum}

    @staticmethod
    def createDropdown(text, varName, options, value):
        return {'type': 'Dropdown', 'text': text, 'varName': varName, 'value': value,
                'options': [{'label': option} for option in options]}


class SettingsAPI(object):
    def __init__(self, saved=None):
        self.saved = saved
        self.onSettingsChanged = Event()
        self.onResetMod = Event()
        self.onMenuLanguageChanged = Event()
        self.defaults = None
        self.language = 'en'
        self.registered_languages = None

    def getModSettings(self, linkage, template):
        return self.saved

    def setModTemplate(self, linkage, template, callback):
        self.template = template
        self.onSettingsChanged += callback
        result = {'enabled': template['enabled']}
        result.update((control['varName'], control['value']) for control in template['column1']
                      if 'varName' in control)
        return result

    def updateModSettings(self, linkage, settings):
        self.saved = dict(settings)

    def setModDefaults(self, linkage, defaults):
        self.defaults = defaults

    def getMenuLanguage(self):
        return self.language

    def registerLanguages(self, linkage, languages):
        self.registered_languages = languages

    def reloadModTemplate(self, linkage, template):
        self.template = template


class HookTests(unittest.TestCase):
    def setUp(self):
        self.previous_modules = {}
        self.add_module('gui', package=True)
        self.add_module('gui.mods', package=True)
        mod_package = self.add_module('gui.mods.displaytechtreeroles', package=True)
        setattr(mod_package, '__path__', [os.path.join(ROOT, 'src', 'displaytechtreeroles')])
        for name in ('gui.mods.displaytechtreeroles.config',
                     'gui.mods.displaytechtreeroles.i18n',
                     'gui.mods.displaytechtreeroles.injection'):
            self.previous_modules[name] = sys.modules.pop(name, None)
        impl = self.add_module('gui.impl', package=True)
        gen = self.add_module('gui.impl.gen')
        self.add_module('gui.impl.utils', package=True)
        path = self.add_module('gui.impl.utils.path')
        self.add_module('gui.impl.lobby', package=True)
        self.add_module('gui.impl.lobby.tech_tree', package=True)
        view = self.add_module('gui.impl.lobby.tech_tree.tech_tree_view')

        roles = type('Roles', (object,), {
            'c_24x24': IconResource('24x24'),
            'c_32x32': IconResource('32x32'),
        })()
        icons = type('Icons', (object,), {'roleExp': type('RoleExp', (object,), {'roles': roles})()})()
        maps = type('Maps', (object,), {'icons': icons})()
        gui = type('Gui', (object,), {'maps': maps})()
        resources = type('Resources', (object,), {'images': type('Images', (object,), {'gui': gui})()})()
        layout = type('Injection', (object,), {'Injection': staticmethod(lambda: 123)})()
        setattr(resources, 'mods', type('Mods', (object,), {
            'wtm': type('Vendor', (object,), {
                'DisplayTechTreeRoles': type('Feature', (object,), {'views': layout})()
            })()
        })())
        setattr(gen, 'R', resources)
        setattr(impl, 'backport', type('Backport', (object,), {'image': staticmethod(lambda resource: resource)})())
        setattr(path, 'normalizeGfImagePath', lambda resource: 'img://%s/%s' % resource)

        self.add_module('frameworks', package=True)
        wulf = self.add_module('frameworks.wulf')
        self.add_module('gui.impl.pub', package=True)
        pub = self.add_module('gui.impl.pub.view_component')
        injection = self.add_module('openwg_gameface')

        class ViewStatus(object):
            LOADED = 3
            DESTROYING = 4
            DESTROYED = 5

        class ViewModel(object):
            def __init__(self, properties=0, commands=0):
                self.fields = []
                self._initialize()
            def _initialize(self):
                pass
            def _addViewModelProperty(self, name, value):
                self.fields.append((name, value))
            def _addStringProperty(self, name, value):
                self.fields.append((name, value))
            def _setString(self, index, value):
                self.fields[index] = (self.fields[index][0], value)
            def transaction(self):
                return self
            def __enter__(self):
                return self
            def __exit__(self, *args):
                return False

        class ViewComponent(object):
            def __init__(self, layoutID, model):
                self.model = model()
                self.destroyed = False
                self.destroy_calls = 0
                self.viewStatus = ViewStatus.LOADED
            def getViewModel(self):
                return self.model
            def destroy(self):
                self.destroy_calls += 1
                self.destroyed = True
                self.viewStatus = ViewStatus.DESTROYED

        setattr(wulf, 'ViewModel', ViewModel)
        setattr(wulf, 'ViewStatus', ViewStatus)
        setattr(pub, 'ViewComponent', ViewComponent)
        setattr(injection, 'gf_mod_inject', lambda model, name, **kwargs: model._addViewModelProperty(
            'ModInjectModel', (name, kwargs)))

        class Dumper(object):
            def _getTechTreeNodes(self, node, nodeRows):
                return {'original': nodeRows}

        class TechTreeView(object):
            def __init__(self):
                self.redraws = 0
                self.children = {}
                self.nodes = {}
                self.viewModel = self
                self.proxy = object()
                self.auto_destroy_child = False

            def _onLoading(self):
                return 'loaded'

            def _onLoaded(self):
                return 'ready'

            def __fullUpdateOfViewModel(self):
                return 'updated'

            def getTechTreeNodes(self):
                return self.nodes

            def getChildView(self, layout_id):
                return self.children.get(layout_id)

            def setChildView(self, layout_id, child):
                if child is None:
                    removed = self.children.pop(layout_id, None)
                    if self.auto_destroy_child and removed is not None:
                        removed.destroy()
                else:
                    self.children[layout_id] = child

            def _finalize(self):
                return 'finalized'

            def redraw(self):
                self.redraws += 1

        setattr(view, '_NationTreeViewDumper', Dumper)
        setattr(view, 'TechTreeView', TechTreeView)
        self.dumper = Dumper
        self.view_class = TechTreeView
        menu = self.add_module('gui.aslainMenu')
        self.api = SettingsAPI()
        setattr(menu, 'g_modsSettingsApi', self.api)
        setattr(menu, 'templates', Templates)
        self.mod = imp.load_source('test_displaytechtreeroles',
                                   os.path.join(ROOT, 'src', 'mod_displaytechtreeroles.py'))

    def add_module(self, name, package=False):
        self.previous_modules[name] = sys.modules.get(name)
        module = types.ModuleType(name)
        if package:
            setattr(module, '__path__', [])
        sys.modules[name] = module
        return module

    def tearDown(self):
        self.mod.fini()
        for name, previous in self.previous_modules.items():
            if previous is None:
                sys.modules.pop(name, None)
            else:
                sys.modules[name] = previous
        sys.modules.pop('test_displaytechtreeroles', None)

    def test_role_icons_and_exact_restoration(self):
        original = self.dumper.__dict__['_getTechTreeNodes']
        self.mod.init()
        self.mod.init()
        dumper = self.dumper()
        defaults = self.mod.config.DEFAULT_SETTINGS
        self.assertEqual(dumper._getTechTreeNodes(VehicleNode('role_HT_break'), {}),
                         {'original': {}, 'roleIcon': 'img://24x24/role_HT_break',
                          'roleIconSize': defaults['icon_size'], 'roleIconMargin': defaults['margin'],
                          'roleIconPosition': 'bottom', 'roleIconColor': defaults['icon_color'],
                          'roleIconOpacity': defaults['icon_opacity']})
        self.assertEqual(dumper._getTechTreeNodes(VehicleNode('role_SPG'), {}),
                         {'original': {}, 'roleIcon': 'img://32x32/role_SPG',
                          'roleIconSize': defaults['icon_size'], 'roleIconMargin': defaults['margin'],
                          'roleIconPosition': 'bottom', 'roleIconColor': defaults['icon_color'],
                          'roleIconOpacity': defaults['icon_opacity']})
        self.assertEqual(dumper._getTechTreeNodes(VehicleNode('NotDefined'), {}),
                         {'original': {}})
        self.mod.fini()
        self.assertIs(self.dumper.__dict__['_getTechTreeNodes'], original)

    def test_preserves_hook_installed_before_this_mod(self):
        original = self.dumper._getTechTreeNodes
        def earlier_hook(self, node, nodeRows):
            result = original(self, node, nodeRows)
            result['earlier'] = True
            return result
        self.dumper._getTechTreeNodes = earlier_hook
        self.mod.init()
        result = self.dumper()._getTechTreeNodes(VehicleNode('role_HT_break'), {})
        self.assertTrue(result['earlier'])
        self.assertIn('roleIcon', result)
        self.mod.fini()
        self.assertIs(self.dumper.__dict__['_getTechTreeNodes'], earlier_hook)

    def test_repeated_init_does_not_wrap_interposed_hooks_again(self):
        self.mod.init()
        previous_nodes = self.dumper._getTechTreeNodes
        previous_loading = self.view_class._onLoading
        calls = []

        def later_nodes(instance, node, node_rows):
            calls.append('nodes')
            return previous_nodes(instance, node, node_rows)

        def later_loading(instance, *args, **kwargs):
            calls.append('loading')
            return previous_loading(instance, *args, **kwargs)

        self.dumper._getTechTreeNodes = later_nodes
        self.view_class._onLoading = later_loading
        self.mod.init()

        self.assertIs(self.dumper.__dict__['_getTechTreeNodes'], later_nodes)
        self.assertIs(self.view_class.__dict__['_onLoading'], later_loading)
        self.assertIn('roleIcon', self.dumper()._getTechTreeNodes(VehicleNode('role_HT_break'), {}))
        self.view_class()._onLoading()
        self.assertEqual(calls, ['nodes', 'loading'])

    def test_optional_role_hook_failure_preserves_original_result(self):
        self.mod.init()
        class Logger(object):
            def __init__(self):
                self.errors = []

            def exception(self, message):
                self.errors.append(message)

        logger = Logger()
        original_logger = self.mod._logger
        setattr(self.mod, '_logger', logger)

        class BrokenNode(object):
            def getItem(self):
                raise RuntimeError('role metadata unavailable')

        try:
            result = self.dumper()._getTechTreeNodes(BrokenNode(), {'row': 3})
        finally:
            setattr(self.mod, '_logger', original_logger)
        self.assertEqual(result, {'original': {'row': 3}})
        self.assertEqual(logger.errors, ['[DisplayTechTreeRoles] Could not add vehicle role data'])

    def test_fini_does_not_replace_a_later_hook(self):
        self.mod.init()
        later_hook = lambda self, node, nodeRows: {}
        self.dumper._getTechTreeNodes = later_hook
        self.mod.fini()
        self.assertIs(self.dumper.__dict__['_getTechTreeNodes'], later_hook)

    def test_inherited_hooks_restore_inheritance(self):
        module = sys.modules['gui.impl.lobby.tech_tree.tech_tree_view']
        class InheritedDumper(self.dumper):
            pass
        class InheritedView(self.view_class):
            pass
        setattr(module, '_NationTreeViewDumper', InheritedDumper)
        setattr(module, 'TechTreeView', InheritedView)
        self.mod.init()
        self.assertIn('roleIcon', InheritedDumper()._getTechTreeNodes(VehicleNode('role_HT_break'), {}))
        view = InheritedView()
        view._onLoading()
        self.api.onSettingsChanged.fire(self.mod.config.MOD_ID, {'icon_size': 30})
        self.assertEqual(view.redraws, 1)
        self.mod.fini()
        self.assertNotIn('_getTechTreeNodes', InheritedDumper.__dict__)
        self.assertNotIn('_onLoading', InheritedView.__dict__)
        self.assertNotIn('_finalize', InheritedView.__dict__)

    def test_failed_initialization_restores_hooks(self):
        original_nodes = self.dumper.__dict__['_getTechTreeNodes']
        original_loading = self.view_class.__dict__['_onLoading']
        del self.view_class._finalize
        with self.assertRaises((KeyError, AttributeError)):
            self.mod.init()
        self.assertIs(self.dumper.__dict__['_getTechTreeNodes'], original_nodes)
        self.assertIs(self.view_class.__dict__['_onLoading'], original_loading)

    def test_failed_settings_registration_unsubscribes_and_keeps_hooks(self):
        previous_settings = dict(self.mod.config.SETTINGS)
        self.api.saved = {'enabled': False}
        def fail_defaults(linkage, defaults):
            raise RuntimeError('defaults failed')
        self.api.setModDefaults = fail_defaults
        self.mod.init()
        self.assertEqual(self.api.onSettingsChanged.handlers, [])
        self.assertEqual(self.api.onResetMod.handlers, [])
        self.assertEqual(self.mod.config.SETTINGS, previous_settings)
        self.assertIn('roleIcon', self.dumper()._getTechTreeNodes(VehicleNode('role_HT_break'), {}))

    def test_partial_settings_registration_is_unsubscribed_on_failure(self):
        def fail_after_subscribing(linkage, template, callback):
            self.api.onSettingsChanged += callback
            raise RuntimeError('template registration failed')
        setattr(self.api, 'setModTemplate', fail_after_subscribing)
        self.mod.init()
        self.assertEqual(self.api.onSettingsChanged.handlers, [])
        self.assertEqual(self.api.onResetMod.handlers, [])
        self.assertIn('roleIcon', self.dumper()._getTechTreeNodes(VehicleNode('role_HT_break'), {}))

    def test_settings_registration_failure_before_subscribing_keeps_hooks(self):
        def fail_before_subscribing(linkage, template, callback):
            raise RuntimeError('template registration failed')
        setattr(self.api, 'setModTemplate', fail_before_subscribing)
        self.mod.init()
        self.assertEqual(self.api.onSettingsChanged.handlers, [])
        self.assertIsNone(self.mod._settings_api)
        self.assertIn('roleIcon', self.dumper()._getTechTreeNodes(VehicleNode('role_HT_break'), {}))

    def test_invalid_settings_registration_is_unsubscribed(self):
        def return_invalid_result(linkage, template, callback):
            self.api.onSettingsChanged += callback
            return None
        setattr(self.api, 'setModTemplate', return_invalid_result)
        self.mod.init()
        self.assertEqual(self.api.onSettingsChanged.handlers, [])
        self.assertEqual(self.api.onResetMod.handlers, [])
        self.assertIsNone(self.mod._settings_api)
        self.assertFalse(self.mod._settings_registered)

    def test_reset_callback_removed_if_settings_unsubscribe_fails(self):
        self.mod.init()
        class FailingEvent(Event):
            def __isub__(self, handler):
                raise RuntimeError('unsubscribe failed')
        self.api.onSettingsChanged = FailingEvent()
        with self.assertRaises(RuntimeError):
            self.mod.fini()
        self.assertEqual(self.api.onResetMod.handlers, [])

    def test_later_hooks_do_not_keep_mod_active_after_fini(self):
        self.mod.init()
        previous_nodes = self.dumper._getTechTreeNodes
        previous_loading = self.view_class._onLoading
        def later_nodes(self, node, nodeRows):
            return previous_nodes(self, node, nodeRows)
        def later_loading(self):
            return previous_loading(self)
        self.dumper._getTechTreeNodes = later_nodes
        self.view_class._onLoading = later_loading
        self.mod.fini()
        self.assertEqual(self.dumper()._getTechTreeNodes(VehicleNode('role_HT_break'), {}), {'original': {}})
        self.view_class()._onLoading()
        self.assertEqual(self.mod._active_views, [])
        self.mod.init()
        view = self.view_class()
        view._onLoading()
        self.assertEqual(self.mod._active_views, [view])

    def test_saved_settings_live_changes_reset_and_cleanup(self):
        config = self.mod.config
        self.api.saved = {
            'enabled': True, 'icon_color': '00AAFF', 'icon_opacity': 75,
            'icon_size': 36, 'margin': config.MARGIN_MAX, 'position': 1,
        }
        original_loading = self.view_class.__dict__['_onLoading']
        original_finalize = self.view_class.__dict__['_finalize']
        self.mod.init()
        self.assertEqual(self.api.saved, self.mod.config.SETTINGS)
        self.assertEqual(self.api.defaults, self.mod.config.DEFAULT_SETTINGS)
        self.assertEqual([control['text'] for control in self.api.template['column1']
                          if control['type'] == 'Label'], ['Style', 'Sizing & Positioning'])
        self.assertTrue(all(control['tooltip'] for control in self.api.template['column1']
                            if control['type'] == 'Label'))
        self.assertEqual(self.api.template['column1'][6]['options'],
                         [{'label': 'Top'}, {'label': 'Bottom'}])
        self.assertEqual(self.api.registered_languages,
                         ['de', 'en', 'es', 'fr', 'it', 'ja', 'pl', 'uk'])
        self.api.onMenuLanguageChanged.fire('fr')
        self.assertEqual([control['text'] for control in self.api.template['column1']
                          if control['type'] == 'Label'], ['Style', 'Taille et position'])
        self.assertTrue(all(control['tooltip'] for control in self.api.template['column1']
                            if control['type'] == 'Label'))
        self.api.onMenuLanguageChanged.fire('en')
        view = self.view_class()
        self.assertEqual(view._onLoading(), 'loaded')
        data = self.dumper()._getTechTreeNodes(VehicleNode('role_HT_break'), {})
        self.assertEqual((data['roleIconSize'], data['roleIconMargin'], data['roleIconPosition']),
                         (36, config.MARGIN_MAX, 'bottom'))
        self.assertEqual((data['roleIconColor'], data['roleIconOpacity']), ('00AAFF', 75))

        self.api.onSettingsChanged.fire(config.MOD_ID, {
            'icon_color': '#ff0000', 'icon_opacity': 50,
            'icon_size': 42, 'margin': config.MARGIN_MIN, 'position': 0,
        })
        self.assertEqual(view.redraws, 1)
        data = self.dumper()._getTechTreeNodes(VehicleNode('role_HT_break'), {})
        self.assertEqual((data['roleIconSize'], data['roleIconMargin'], data['roleIconPosition']),
                         (42, config.MARGIN_MIN, 'top'))
        self.assertEqual((data['roleIconColor'], data['roleIconOpacity']), ('FF0000', 50))
        self.api.onSettingsChanged.fire(self.mod.config.MOD_ID, {'enabled': False})
        self.assertEqual(self.dumper()._getTechTreeNodes(VehicleNode('role_HT_break'), {}),
                         {'original': {}})
        self.api.onResetMod.fire(self.mod.config.MOD_ID, dict(self.mod.config.DEFAULT_SETTINGS))
        self.assertEqual(self.mod.config.SETTINGS, self.mod.config.DEFAULT_SETTINGS)
        self.assertEqual(view.redraws, 3)
        self.assertEqual(view._finalize(), 'finalized')
        self.api.onSettingsChanged.fire(self.mod.config.MOD_ID, {'icon_size': 30})
        self.assertEqual(view.redraws, 3)
        self.mod.fini()
        self.assertIs(self.view_class.__dict__['_onLoading'], original_loading)
        self.assertIs(self.view_class.__dict__['_finalize'], original_finalize)
        self.assertEqual(self.api.onSettingsChanged.handlers, [])
        self.assertEqual(self.api.onResetMod.handlers, [])

    def test_invalid_settings_are_ignored_and_logged(self):
        config = self.mod.config
        self.api.saved = {'icon_color': '+12345'}
        self.mod.init()
        self.assertEqual(config.SETTINGS['icon_color'], config.DEFAULT_SETTINGS['icon_color'])
        self.assertEqual(self.dumper()._getTechTreeNodes(VehicleNode('role_HT_break'), {})['roleIconColor'],
                         config.DEFAULT_SETTINGS['icon_color'])
        base = dict(config.DEFAULT_SETTINGS, icon_color='00AAFF')
        for color in ('+12345', '-12345', '12 345', '12_345', '12345', '1234567', 'GGGGGG', None):
            self.assertEqual(config.normalize_settings({'icon_color': color}, base)['icon_color'],
                             config.DEFAULT_SETTINGS['icon_color'])
        for color in (' #aBc123 ', 'abc123FF'):
            self.assertEqual(config.normalize_settings({'icon_color': color}, base)['icon_color'], 'ABC123')
        self.api.onSettingsChanged.fire(config.MOD_ID, {
            'icon_color': 'invalid', 'icon_opacity': 101,
            'icon_size': 100, 'margin': float('nan'), 'position': 2, 'enabled': 'yes',
        })
        self.assertEqual(config.SETTINGS, config.DEFAULT_SETTINGS)

    def test_margin_range_and_saved_values(self):
        config = self.mod.config
        slider = config.settings_template(Templates)['column1'][5]
        minimum, maximum = config.MARGIN_MIN, config.MARGIN_MAX
        self.assertEqual((slider['minimum'], slider['maximum']), (minimum, maximum))
        cases = [(minimum, minimum), (maximum, maximum),
                 (config.DEFAULT_SETTINGS['margin'], config.DEFAULT_SETTINGS['margin'])]
        if -32 <= minimum - 1 <= 32:
            cases.append((minimum - 1, minimum))
        if -32 <= maximum + 1 <= 32:
            cases.append((maximum + 1, maximum))
        for value, expected in cases:
            self.assertEqual(config.normalize_settings({'margin': value}, config.DEFAULT_SETTINGS)['margin'],
                             expected)
        saved_margin = minimum - 1 if -32 <= minimum - 1 <= 32 else minimum
        self.api.saved = {'margin': saved_margin}
        self.mod.init()
        self.assertEqual(config.SETTINGS['margin'], minimum)
        self.assertEqual(self.api.saved['margin'], minimum)

    def test_missing_menu_keeps_defaults_and_hooks_work(self):
        del sys.modules['gui.aslainMenu']
        self.mod.init()
        data = self.dumper()._getTechTreeNodes(VehicleNode('role_HT_break'), {})
        self.assertEqual(data['roleIconSize'], self.mod.config.DEFAULT_SETTINGS['icon_size'])
        self.assertEqual(data['roleIconMargin'], self.mod.config.DEFAULT_SETTINGS['margin'])
        self.assertEqual(data['roleIconPosition'], 'bottom')
        self.assertEqual(data['roleIconColor'], self.mod.config.DEFAULT_SETTINGS['icon_color'])
        self.assertEqual(data['roleIconOpacity'], self.mod.config.DEFAULT_SETTINGS['icon_opacity'])
        self.assertFalse(self.mod._settings_registered)

    def test_injection_config_matches_packaged_resources(self):
        config = self.mod.config
        path = os.path.join(ROOT, 'src', 'res', 'gui', 'gen_resources', 'wtm_display_tech_tree_roles.json')
        with open(path) as resource_file:
            declaration = json.load(resource_file)[0]
        self.assertEqual(declaration['id'], 'R.mods.wtm.%s.views.Injection' % config.MOD_NAME)
        self.assertEqual(declaration['parameters']['entrance'], config.FEATURE_NAME)
        self.assertEqual(declaration['path'],
                         'coui://gui/gameface/mods/wtm/%s/injection.html' % config.MOD_NAME)
        script_path = os.path.join(ROOT, 'src', 'res', *config.SCRIPT_URL[len('coui://'):].split('/'))
        with open(script_path) as script_file:
            self.assertIn("const feature = '%s';" % config.FEATURE_NAME, script_file.read())

    def test_injection_attaches_updates_and_leaves_close_to_parent(self):
        self.mod.init()
        view = self.view_class()
        view.nodes[42] = json.dumps(self.dumper()._getTechTreeNodes(VehicleNode('role_HT_break'), {}))
        view._onLoading()
        self.assertEqual(view._onLoaded(), 'ready')
        child = view.children[123]
        model = child.getViewModel()
        self.assertEqual(json.loads(model.fields[1][1])['42']['roleIcon'], 'img://24x24/role_HT_break')
        view._onLoaded()
        self.assertIs(view.children[123], child)
        view.nodes.clear()
        self.assertEqual(getattr(view, '_TechTreeView__fullUpdateOfViewModel')(), 'updated')
        self.assertEqual(json.loads(model.fields[1][1]), {})
        self.assertEqual(view._finalize(), 'finalized')
        self.assertEqual(model.fields[1][1], '{}')
        self.assertIs(view.children[123], child)
        self.assertFalse(child.destroyed)
        self.assertNotIn(view, self.mod.injection._injected_views)
        self.assertNotIn(view, self.mod._active_views)

    def test_finalize_after_parent_removed_child_does_not_warn(self):
        self.mod.init()
        view = self.view_class()
        view._onLoading()
        view._onLoaded()
        del view.children[123]
        warnings = []
        original_logger = self.mod._logger
        logger = type('Logger', (object,), {
            'warning': lambda self, message: warnings.append(message),
        })()
        self.mod._logger = logger
        try:
            self.assertEqual(view._finalize(), 'finalized')
        finally:
            self.mod._logger = original_logger
        self.assertEqual(warnings, [])
        self.assertNotIn(view, self.mod.injection._injected_views)
        self.assertNotIn(view, self.mod._active_views)

    def test_fini_detaches_open_view_without_replacing_other_children(self):
        self.mod.init()
        view = self.view_class()
        other = object()
        view.children[456] = other
        view._onLoading()
        view._onLoaded()
        child = view.children[123]
        self.mod.fini()
        self.assertEqual(child.model.fields[1][1], 'null')
        self.assertEqual(view.children, {456: other})
        self.assertEqual(child.destroy_calls, 1)

    def test_fini_does_not_destroy_child_twice(self):
        self.mod.init()
        view = self.view_class()
        view.auto_destroy_child = True
        view._onLoaded()
        child = view.children[123]
        self.mod.fini()
        self.assertEqual(view.children, {})
        self.assertEqual(child.destroy_calls, 1)

    def test_fini_does_not_detach_replaced_child(self):
        self.mod.init()
        view = self.view_class()
        view._onLoaded()
        replacement = object()
        view.children[123] = replacement
        self.mod.fini()
        self.assertIs(view.children[123], replacement)

    def test_failed_injection_attachment_rolls_back_child(self):
        self.mod.init()
        view = self.view_class()
        original_get_child = view.getChildView
        original_set_child = view.setChildView
        child_calls = [0]
        attached = []

        def hide_attached_child(layout_id):
            child_calls[0] += 1
            if child_calls[0] == 2:
                return None
            return original_get_child(layout_id)

        def record_child(layout_id, child):
            if child is not None:
                attached.append(child)
            original_set_child(layout_id, child)

        view.getChildView = hide_attached_child
        view.setChildView = record_child
        with self.assertRaises(RuntimeError):
            self.mod.injection.attach(view)
        self.assertEqual(view.children, {})
        self.assertTrue(attached[0].destroyed)
        self.assertNotIn(view, self.mod.injection._injected_views)


if __name__ == '__main__':
    unittest.main()
