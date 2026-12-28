"""Create an empty VIA 2 project pre-configured for ancient Sinhala character annotation.

Usage:  python make_via_project.py [out.json]
Then open data/tools/via/via.html in a browser -> Project -> Load -> this JSON,
and add your plate images (Add Files).

Region (per box) attributes:  letter, modifier, degradation, uncertain, note
File (per image) attributes:  inscription_id, era, source, date_text
"""
import json
import sys

LETTERS = ["a", "ā", "æ", "ǣ", "i", "u", "ū", "e", "o",
           "ka", "kha", "ga", "gha", "ca", "cha", "ja", "jha",
           "ṭa", "ṭha", "ḍa", "ḍha", "ṇa", "ta", "tha", "da", "dha", "na",
           "pa", "pha", "ba", "bha", "ma", "ya", "ra", "la", "va",
           "śa", "ṣa", "sa", "ha", "ḷa",
           "OTHER", "UNKNOWN"]
MODIFIERS = ["none", "ā", "i", "ī", "u", "ū", "e", "o", "anusvara", "conjunct", "other"]
ERAS = {"E1": "3rd-1st c. BC", "E2": "1st-3rd c. AD", "E3": "4th-5th c. AD", "E4": "6th-7th c. AD",
        "E5": "8th-10th c. AD", "E6": "12th c. AD", "E7": "15th c. AD", "UNK": "unknown"}


def opts(values, desc=None):
    return {v: (desc or {}).get(v, "") for v in values}


project = {
    "_via_settings": {
        "ui": {"annotation_editor_height": 25, "annotation_editor_fontsize": 0.8, "leftsidebar_width": 18,
               "image_grid": {"img_height": 80, "rshape_fill": "none", "rshape_fill_opacity": 0.3,
                              "rshape_stroke": "yellow", "rshape_stroke_width": 2, "show_region_shape": True,
                              "show_image_policy": "all"},
               "image": {"region_label": "letter", "region_color": "letter", "region_label_font": "12px Sans",
                         "on_image_annotation_editor_placement": "NEAR_REGION"}},
        "core": {"buffer_size": 18, "filepath": {}, "default_filepath": ""},
        "project": {"name": "sinhala_inscriptions"},
    },
    "_via_img_metadata": {},
    "_via_attributes": {
        "region": {
            "letter": {"type": "dropdown", "description": "Base character (transliteration). UNKNOWN = unreadable; OTHER = not in list",
                       "options": opts(LETTERS), "default_options": {}},
            "modifier": {"type": "dropdown", "description": "Attached vowel sign / diacritic (class stays the base letter)",
                         "options": opts(MODIFIERS), "default_options": {"none": True}},
            "degradation": {"type": "radio", "description": "1 clear, 2 worn but legible, 3 heavily damaged",
                            "options": {"1": "clear", "2": "worn", "3": "heavy"}, "default_options": {"1": True}},
            "uncertain": {"type": "checkbox", "description": "Tick if unsure of the label",
                          "options": {"yes": ""}, "default_options": {}},
            "note": {"type": "text", "description": "Free text", "default_value": ""},
        },
        "file": {
            "inscription_id": {"type": "text", "description": "e.g. EZ4-12 (Epigraphia Zeylanica vol 4 no 12) or IC1-345",
                               "default_value": ""},
            "era": {"type": "dropdown", "description": "Era of the inscription (see data/ERA_AND_CLASSES.md)",
                    "options": opts(ERAS, ERAS), "default_options": {}},
            "source": {"type": "text", "description": "Volume / page / plate, e.g. EZ vol.4 plate 12",
                       "default_value": ""},
            "date_text": {"type": "text", "description": "Date as given in the source, e.g. 'reign of X, c. 300 AD'",
                          "default_value": ""},
        },
    },
    "_via_data_format_version": "2.0.10",
    "_via_image_id_list": [],
}

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "sinhala_via_project.json"
    with open(out, "w", encoding="utf-8") as f:
        json.dump(project, f, ensure_ascii=False, indent=1)
    print("wrote", out)
