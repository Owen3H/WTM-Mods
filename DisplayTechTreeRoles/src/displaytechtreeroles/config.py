from gui.mods.displaytechtreeroles import i18n  # pyright: ignore[reportMissingImports]

MOD_ID = 'wtm.display_tech_tree_roles'
MOD_NAME = 'DisplayTechTreeRoles'
TAG = '[' + MOD_NAME + '] '

MOD_AUTHOR = None  # Replaced at build time with author from meta.xml
MOD_VERSION = None # Replaced at build time with version from meta.xml

FEATURE_NAME = 'WTM' + MOD_NAME
SCRIPT_URL = 'coui://gui/gameface/mods/wtm/' + MOD_NAME + '/roles.js'
SUPPORTED_LANGUAGES = i18n.SUPPORTED_LANGUAGES

DEFAULT_SETTINGS = {
    'enabled': True,
    'icon_color': 'FFB34D',
    'icon_opacity': 100,
    'icon_size': 28,
    'margin': -16,
    'position': 1,
}
SETTINGS = dict(DEFAULT_SETTINGS)
MARGIN_MIN = -24
MARGIN_MAX = -12

try:
    _NUMBER_TYPES = (int, long, float)  # type: ignore
except NameError:
    _NUMBER_TYPES = (int, float)

try:
    _STRING_TYPES = (basestring,)  # type: ignore
except NameError:
    _STRING_TYPES = (str,)


def settings_template(templates):
    return {
        'modDisplayName': i18n.text('mod_name'),
        'modAuthor': MOD_AUTHOR,
        'modVersion': MOD_VERSION,
        'enabled': DEFAULT_SETTINGS['enabled'],
        'column1': [
            templates.createLabel(i18n.text('style'), i18n.text('style_tooltip')),
            templates.createColorChoice(i18n.text('color'), 'icon_color', DEFAULT_SETTINGS['icon_color'], enableAlpha=False),
            templates.createSlider(i18n.text('opacity'), 'icon_opacity', DEFAULT_SETTINGS['icon_opacity'], 0, 100, 1, format='{{value}}%'),
            templates.createLabel(i18n.text('sizing_positioning'), i18n.text('sizing_positioning_tooltip')),
            templates.createSlider(i18n.text('icon_size'), 'icon_size', DEFAULT_SETTINGS['icon_size'], 18, 32, 1, format='{{value}} px'),
            templates.createSlider(i18n.text('margin'), 'margin', DEFAULT_SETTINGS['margin'],
                                   MARGIN_MIN, MARGIN_MAX, 1, format='{{value}} px'),
            templates.createDropdown(i18n.text('position'), 'position',
                                     [i18n.text('top'), i18n.text('bottom')],
                                     DEFAULT_SETTINGS['position']),
        ],
        'column2': [],
    }


def set_menu_language(language):
    i18n.set_language(language)


def normalize_settings(values, base):
    normalized = dict(base)
    if 'enabled' in values:
        if isinstance(values['enabled'], bool):
            normalized['enabled'] = values['enabled']
        else:
            print(TAG + 'Ignoring invalid enabled setting')

    color = values.get('icon_color')
    if isinstance(color, _STRING_TYPES):
        color = color.strip().lstrip('#')
        if len(color) in (6, 8):
            try:
                int(color[:6], 16)
                normalized['icon_color'] = color[:6].upper()
            except ValueError:
                print(TAG + 'Ignoring invalid icon_color setting')
        else:
            print(TAG + 'Ignoring invalid icon_color setting')
    elif 'icon_color' in values:
        print(TAG + 'Ignoring invalid icon_color setting')

    sz = ('icon_size', 8, 64)
    margin = ('margin', MARGIN_MIN, MARGIN_MAX)
    position = ('position', 0, 1)
    opacity = ('icon_opacity', 0, 100)

    for key, minimum, maximum in (opacity, sz, margin, position):
        if key not in values:
            continue
        value = values[key]
        if (key == 'margin' and isinstance(value, _NUMBER_TYPES) and
                not isinstance(value, bool) and -32 <= value <= 32 and value == int(value)):
            clamped = max(minimum, min(maximum, int(value)))
            if clamped != value:
                print(TAG + 'Clamping margin setting to the supported range')
            value = clamped
        if (isinstance(value, _NUMBER_TYPES) and not isinstance(value, bool) and
                minimum <= value <= maximum and value == int(value)):
            normalized[key] = int(value)
        else:
            print(TAG + 'Ignoring invalid ' + key + ' setting')
    return normalized
