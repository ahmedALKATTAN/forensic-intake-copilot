
VOCABULARY = {
    "en": [
        "evidence", "package", "pills",
        "tablets", "capsules", "substance",
        "sample", "toxicology", "analysis",
        "amphetamine", "morphine"
    ],
    "tr": [
        "delil", "paket", "hap", "tablet",
        "kapsül", "madde", "numune",
        "toksikoloji", "analiz"
    ],
    "ar": [
        "دليل", "حرز", "عبوة", "أقراص",
        "كبسولات", "مادة", "عينة",
        "السموم", "تحليل"
    ]
}

def get_vocabulary(language):
    if language not in VOCABULARY:
        return None

    return ", ".join(VOCABULARY[language])
