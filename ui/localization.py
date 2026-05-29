"""
Localization system for MeshToTrash Grid Animator
"""

import os
import json
from typing import Dict, List

class Localizer:
    def __init__(self):
        self.current_lang = "en"
        self.translations = {}
        self.available_languages = []
        self.load_languages()
        
    def load_languages(self):
        """Load all language files from localization folder"""
        localization_dir = os.path.join(os.path.dirname(__file__), '..', 'localization')
        
        # Create localization directory if not exists
        if not os.path.exists(localization_dir):
            os.makedirs(localization_dir)
            self.create_default_languages(localization_dir)
        
        # Load language files
        self.translations = {}
        self.available_languages = []
        
        for filename in os.listdir(localization_dir):
            if filename.endswith('.json'):
                lang_code = filename[:-5]  # Remove .json extension
                try:
                    with open(os.path.join(localization_dir, filename), 'r', encoding='utf-8') as f:
                        self.translations[lang_code] = json.load(f)
                        self.available_languages.append(lang_code)
                except Exception as e:
                    print(f"Error loading language file {filename}: {e}")
        
        # Fallback to default if no languages loaded
        if not self.available_languages:
            self.create_default_translations()
            
    def create_default_languages(self, localization_dir: str):
        """Create default language files"""
        # English (en_US.json)
        en_data = {
            "name": "English",
            "code": "en_US",
            "translations": {
                "app_name": "MeshToTrash Grid Animator",
                "new_project": "New Project",
                "file": "File",
                "new": "New",
                "open": "Open...",
                "save": "Save",
                "save_as": "Save As...",
                "reset": "Reset",
                "exit": "Exit",
                "export": "Export",
                "png_sequence": "PNG Sequence...",
                "jpg_sequence": "JPG Sequence...",
                "mp4_video": "MP4 Video...",
                "svg": "SVG...",
                "settings": "Settings",
                "project_settings": "Project Settings...",
                "help": "Help",
                "documentation": "Documentation (F1)",
                "tool": "Tool:",
                "circle": "Circle",
                "square": "Square",
                "empty": "Empty",
                "cycle": "Cycle",
                "color": "Color:",
                "animation": "Animation:",
                "background": "Background:",
                "grid": "Grid",
                "white": "White",
                "transparent": "Transparent",
                "fill": "Fill",
                "clear": "Clear",
                "random": "Random",
                "grid_count_x": "Grid Count X:",
                "grid_count_y": "Grid Count Y:",
                "grid_size": "Grid Size:",
                "pixel_size": "Pixel Size:",
                "language": "Language:",
                "save_changes": "Save Changes?",
                "save_changes_text": "Do you want to save changes to your project?",
                "error": "Error",
                "load_error": "Failed to load project file.",
                "save_error": "Failed to save project.",
                "export_complete": "Export Complete",
                "export_error": "Export Error",
                "missing_dependency": "Missing Dependency",
                "moviepy_required": "MoviePy is required for MP4 export.\\nInstall it with: pip install moviepy"
            }
        }
        
        # Turkish (tr_TR.json)
        tr_data = {
            "name": "Türkçe",
            "code": "tr_TR",
            "translations": {
                "app_name": "MeshToTrash Grid Animatör",
                "new_project": "Yeni Proje",
                "file": "Dosya",
                "new": "Yeni",
                "open": "Aç...",
                "save": "Kaydet",
                "save_as": "Farklı Kaydet...",
                "reset": "Sıfırla",
                "exit": "Çıkış",
                "export": "Dışa Aktar",
                "png_sequence": "PNG Dizisi...",
                "jpg_sequence": "JPG Dizisi...",
                "mp4_video": "MP4 Video...",
                "svg": "SVG...",
                "settings": "Ayarlar",
                "project_settings": "Proje Ayarları...",
                "help": "Yardım",
                "documentation": "Belgeler (F1)",
                "tool": "Araç:",
                "circle": "Daire",
                "square": "Kare",
                "empty": "Boş",
                "cycle": "Döngü",
                "color": "Renk:",
                "animation": "Animasyon:",
                "background": "Arka Plan:",
                "grid": "Izgara",
                "white": "Beyaz",
                "transparent": "Şeffaf",
                "fill": "Doldur",
                "clear": "Temizle",
                "random": "Rastgele",
                "grid_count_x": "Izgara Sayısı X:",
                "grid_count_y": "Izgara Sayısı Y:",
                "grid_size": "Izgara Boyutu:",
                "pixel_size": "Piksel Boyutu:",
                "language": "Dil:",
                "save_changes": "Değişiklikleri Kaydet?",
                "save_changes_text": "Projenizdeki değişiklikleri kaydetmek istiyor musunuz?",
                "error": "Hata",
                "load_error": "Proje dosyası yüklenemedi.",
                "save_error": "Proje kaydedilemedi.",
                "export_complete": "Dışa Aktarım Tamamlandı",
                "export_error": "Dışa Aktarım Hatası",
                "missing_dependency": "Eksik Bağımlılık",
                "moviepy_required": "MP4 dışa aktarım için MoviePy gereklidir.\\nŞu komutla kurun: pip install moviepy"
            }
        }
        
        # Write language files
        with open(os.path.join(localization_dir, 'en_US.json'), 'w', encoding='utf-8') as f:
            json.dump(en_data, f, indent=2, ensure_ascii=False)
            
        with open(os.path.join(localization_dir, 'tr_TR.json'), 'w', encoding='utf-8') as f:
            json.dump(tr_data, f, indent=2, ensure_ascii=False)
            
        # Reload languages
        self.load_languages()
    
    def create_default_translations(self):
        """Create default translations in memory if no files found"""
        self.translations = {
            "en": {
                "name": "English",
                "translations": {
                    "app_name": "MeshToTrash Grid Animator",
                    "new_project": "New Project",
                    "error": "Error"
                }
            }
        }
        self.available_languages = ["en"]
        
    def get_available_languages(self) -> List[Dict[str, str]]:
        """Get list of available languages with their display names"""
        languages = []
        for lang_code in self.available_languages:
            if lang_code in self.translations:
                lang_data = self.translations[lang_code]
                languages.append({
                    "code": lang_code,
                    "name": lang_data.get("name", lang_code),
                    "display": lang_data.get("name", lang_code)
                })
        return languages
        
    def set_language(self, lang_code: str):
        """Set current language"""
        if lang_code in self.available_languages:
            self.current_lang = lang_code
        else:
            # Try to find similar language (e.g., en_US -> en)
            short_code = lang_code.split('_')[0]
            for available_lang in self.available_languages:
                if available_lang.startswith(short_code):
                    self.current_lang = available_lang
                    return
            # Fallback to first available language
            if self.available_languages:
                self.current_lang = self.available_languages[0]
    
    def tr(self, key: str) -> str:
        """Translate key to current language"""
        if self.current_lang in self.translations:
            translations = self.translations[self.current_lang].get("translations", {})
            return translations.get(key, key)
        return key