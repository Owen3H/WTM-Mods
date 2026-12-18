# coding: utf-8

_TRANSLATIONS = {
    'en': {
        'mod_name': 'Display Tech Tree Roles',
        'style': 'Style',
        'style_tooltip': 'Controls the role icon colour and transparency.',
        'color': 'Colour (RGB)',
        'opacity': 'Opacity',
        'sizing_positioning': 'Sizing & Positioning',
        'sizing_positioning_tooltip': 'Controls the role icon size and placement around the vehicle image.',
        'icon_size': 'Icon size (px)',
        'margin': 'Margin (px)',
        'position': 'Position',
        'top': 'Top',
        'bottom': 'Bottom',
    },
    'uk': {
        'mod_name': u'Ролі у дереві дослідження',
        'style': u'Стиль',
        'style_tooltip': u'Керує кольором і прозорістю значка ролі.',
        'color': u'Колір (RGB)',
        'opacity': u'Непрозорість',
        'sizing_positioning': u'Розмір і розташування',
        'sizing_positioning_tooltip': u'Керує розміром і розташуванням значка ролі навколо зображення машини.',
        'icon_size': u'Розмір значка (px)',
        'margin': u'Відступ (px)',
        'position': u'Розташування',
        'top': u'Зверху',
        'bottom': u'Знизу',
    },
    'ja': {
        'mod_name': u'技術ツリーの役割を表示',
        'style': u'スタイル',
        'style_tooltip': u'役割アイコンの色と透明度を設定します。',
        'color': u'色（RGB）',
        'opacity': u'不透明度',
        'sizing_positioning': u'サイズと位置',
        'sizing_positioning_tooltip': u'車両画像周辺での役割アイコンのサイズと配置を設定します。',
        'icon_size': u'アイコンサイズ（px）',
        'margin': u'余白（px）',
        'position': u'位置',
        'top': u'上',
        'bottom': u'下',
    },
    'es': {
        'mod_name': u'Mostrar roles del árbol tecnológico',
        'style': u'Estilo',
        'style_tooltip': u'Controla el color y la transparencia del icono de rol.',
        'color': u'Color (RGB)',
        'opacity': u'Opacidad',
        'sizing_positioning': u'Tamaño y posición',
        'sizing_positioning_tooltip': u'Controla el tamaño y la posición del icono de rol alrededor de la imagen del vehículo.',
        'icon_size': u'Tamaño del icono (px)',
        'margin': u'Margen (px)',
        'position': u'Posición',
        'top': u'Arriba',
        'bottom': u'Abajo',
    },
    'pl': {
        'mod_name': u'Wyświetlaj role w drzewku technologicznym',
        'style': u'Styl',
        'style_tooltip': u'Kontroluje kolor i przezroczystość ikony roli.',
        'color': u'Kolor (RGB)',
        'opacity': u'Nieprzezroczystość',
        'sizing_positioning': u'Rozmiar i położenie',
        'sizing_positioning_tooltip': u'Kontroluje rozmiar i położenie ikony roli wokół obrazu pojazdu.',
        'icon_size': u'Rozmiar ikony (px)',
        'margin': u'Margines (px)',
        'position': u'Położenie',
        'top': u'Góra',
        'bottom': u'Dół',
    },
    'it': {
        'mod_name': u'Mostra ruoli nell’albero tecnologico',
        'style': u'Stile',
        'style_tooltip': u'Controlla il colore e la trasparenza dell’icona del ruolo.',
        'color': u'Colore (RGB)',
        'opacity': u'Opacità',
        'sizing_positioning': u'Dimensioni e posizione',
        'sizing_positioning_tooltip': u'Controlla le dimensioni e la posizione dell’icona del ruolo intorno all’immagine del veicolo.',
        'icon_size': u'Dimensione icona (px)',
        'margin': u'Margine (px)',
        'position': u'Posizione',
        'top': u'In alto',
        'bottom': u'In basso',
    },
    'fr': {
        'mod_name': u'Afficher les rôles de l’arbre technologique',
        'style': u'Style',
        'style_tooltip': u'Contrôle la couleur et la transparence de l’icône de rôle.',
        'color': u'Couleur (RVB)',
        'opacity': u'Opacité',
        'sizing_positioning': u'Taille et position',
        'sizing_positioning_tooltip': u'Contrôle la taille et la position de l’icône de rôle autour de l’image du véhicule.',
        'icon_size': u'Taille de l’icône (px)',
        'margin': u'Marge (px)',
        'position': u'Position',
        'top': u'En haut',
        'bottom': u'En bas',
    },
    'de': {
        'mod_name': u'Rollen im Forschungsbaum anzeigen',
        'style': u'Stil',
        'style_tooltip': u'Steuert die Farbe und Transparenz des Rollensymbols.',
        'color': u'Farbe (RGB)',
        'opacity': u'Deckkraft',
        'sizing_positioning': u'Größe und Position',
        'sizing_positioning_tooltip': u'Steuert die Größe und Position des Rollensymbols am Fahrzeugbild.',
        'icon_size': u'Symbolgröße (px)',
        'margin': u'Abstand (px)',
        'position': u'Position',
        'top': u'Oben',
        'bottom': u'Unten',
    },
}

SUPPORTED_LANGUAGES = tuple(sorted(_TRANSLATIONS))
_language = 'en'


def set_language(language):
    global _language
    normalized = str(language or '').lower().replace('-', '_')
    base_language = normalized.split('_', 1)[0]
    _language = base_language if base_language in _TRANSLATIONS else 'en'


def text(key):
    return _TRANSLATIONS[_language].get(key, _TRANSLATIONS['en'][key])
