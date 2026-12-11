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
    'ru': {'label': 'Русский', 'freecad': 'Russian'},
    'de': {'label': 'Deutsch', 'freecad': 'German'},
    'zh-TW': {'label': '繁體中文（台灣）', 'freecad': 'Chinese (Traditional)'},
    'es': {'label': 'Español', 'freecad': 'Spanish'},
    'fr': {'label': 'Français', 'freecad': 'French'},
    'zh-CN': {'label': '简体中文', 'freecad': 'Chinese (Simplified)'},
    'ko': {'label': '한국어', 'freecad': 'Korean'},
    'it': {'label': 'Italiano', 'freecad': 'Italian'},
    'pt-BR': {'label': 'Português (Brasil)', 'freecad': 'Portuguese (Brazilian)'},
}
def pending_language():
    code = App.ParamGet(PREFERENCES).GetString('Language', 'auto')
    return code if code in LANGUAGES else 'auto'


def effective_language():
    code = pending_language()
    if code != 'auto':
        return code
    import FreeCADGui as Gui
    locale = Gui.getLocale().replace('_', '-').lower()
    for key, info in LANGUAGES.items():
        if locale in (key.lower(), info['freecad'].lower()):
            return key
    base = locale.split('-')[0]
    return {'zh': 'zh-CN', 'pt': 'pt-BR'}.get(base, base if base in LANGUAGES else 'en')


_language = effective_language()
# The catalog filenames follow locale codes, e.g. pt-BR -> translations_pt_br.
_catalog = {}
if _language not in ('ja', 'en'):
    suffix = _language.lower().replace('-', '_')
    _catalog = getattr(import_module('translations_' + suffix), suffix.upper())


def available_languages():
    return (('auto', tr('Follow FreeCAD')),)+tuple((code, info['label']) for code, info in LANGUAGES.items())


def language():
    return _language


def tr(source, english=None):
    """Translate a display string, with an optional contextual English form."""
    if _language == 'ja':return display(source)
    fallback = english if english is not None else EN.get(source, source)
    if _language == 'en':return display(fallback)
    return display(_catalog.get(source, _catalog.get(fallback, fallback)))


def command_aliases(key, label):
    from translations_ru import RU
    english = key.replace('_', ' ')
    equivalents = [en for en, ru in RU.items() if ru == label]
    return ' '.join((english, RU.get(label, ''), *equivalents))


def save_language(code):
    if code != 'auto' and code not in LANGUAGES:raise ValueError('Unsupported language: '+str(code))
    App.ParamGet(PREFERENCES).SetString('Language',code)
    App.saveParameter()
