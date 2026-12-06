"""Localized UI text; language changes take effect on restart."""
from importlib import import_module
import FreeCAD as App
from translations_en import EN
from product_brand import display

PREFERENCES='User parameter:BaseApp/Preferences/FluxCAD'
# Add a reviewed catalog here to expose a language in the settings menu.
# Each catalog maps original Japanese messages to localized display text.
LANGUAGES = {
    'ja': {'label': '日本語', 'freecad': 'Japanese'},
    'en': {'label': 'English', 'freecad': 'English'},
    'de': {'label': 'Deutsch', 'freecad': 'German'},
    'zh-TW': {'label': '繁體中文（台灣）', 'freecad': 'Chinese (Traditional)'},
    'es': {'label': 'Español', 'freecad': 'Spanish'},
    'fr': {'label': 'Français', 'freecad': 'French'},
    'zh-CN': {'label': '简体中文', 'freecad': 'Chinese (Simplified)'},
    'ko': {'label': '한국어', 'freecad': 'Korean'},
    'it': {'label': 'Italiano', 'freecad': 'Italian'},
    'pt-BR': {'label': 'Português (Brasil)', 'freecad': 'Portuguese (Brazilian)'},
}
_language=App.ParamGet(PREFERENCES).GetString('Language','en')
if _language not in LANGUAGES:_language='en'
# The catalog filenames follow locale codes, e.g. pt-BR -> translations_pt_br.
_catalog = {}
if _language not in ('ja', 'en'):
    suffix = _language.lower().replace('-', '_')
    _catalog = getattr(import_module('translations_' + suffix), suffix.upper())


def available_languages():
    return tuple((code, info['label']) for code, info in LANGUAGES.items())


def language():
    return _language


def tr(source, english=None):
    """Translate a display string, with an optional contextual English form."""
    if _language == 'ja':return display(source)
    fallback = english if english is not None else EN.get(source, source)
    if _language == 'en':return display(fallback)
    return display(_catalog.get(source, fallback))


def pending_language():
    result=App.ParamGet(PREFERENCES).GetString('Language',_language)
    return result if result in LANGUAGES else _language


def save_language(code):
    if code not in LANGUAGES:raise ValueError('Unsupported language: '+str(code))
    App.ParamGet(PREFERENCES).SetString('Language',code)
    # FreeCAD reads this preference on its next launch, including its native
    # Sketcher tasks. Never rebuild the workspace while a document is edited.
    App.ParamGet('User parameter:BaseApp/Preferences/General').SetString('Language',LANGUAGES[code]['freecad'])
    App.saveParameter()
