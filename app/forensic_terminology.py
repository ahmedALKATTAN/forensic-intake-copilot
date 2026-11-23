
# app/forensic_terminology.py

SUPPORTED_LANGUAGES = ("en", "tr", "ar")

DIVISION_TERMS = {
    "drug_chemistry": {
        "en": [
            "drug chemistry", "powder", "tablets",
            "capsules", "plant material", "sealed bag",
            "evidence package", "sample", "analysis"
        ],
        "tr": [
            "uyuşturucu kimyası", "toz", "tablet",
            "kapsül", "bitkisel materyal",
            "delil paketi", "numune", "analiz"
        ],
        "ar": [
            "كيمياء المخدرات", "مسحوق", "أقراص",
            "كبسولات", "مواد نباتية", "حرز",
            "عينة", "تحليل"
        ]
    },
    "toxicology": {
        "en": [
            "toxicology", "blood sample", "urine sample",
            "specimen", "vial", "toxicological analysis"
        ],
        "tr": [
            "toksikoloji", "kan örneği", "idrar örneği",
            "numune", "flakon", "toksikolojik analiz"
        ],
        "ar": [
            "السموم", "عينة دم", "عينة بول",
            "عينة", "قارورة", "التحليل السمّي"
        ]
    },
    "dna": {
        "en": [
            "DNA", "biological evidence", "swab",
            "anal swab", "buccal swab", "blood sample",
            "DNA extraction", "PCR"
        ],
        "tr": [
            "DNA", "biyolojik delil", "sürüntü",
            "anal sürüntü", "yanak içi sürüntü",
            "kan örneği", "DNA izolasyonu", "PCR"
        ],
        "ar": [
            "الحمض النووي", "دليل بيولوجي",
            "مسحة شرجية", "مسحة فموية",
            "عينة دم", "استخلاص الحمض النووي"
        ]
    },
    "forensic_medicine": {
        "en": [
            "forensic medicine", "specimen",
            "tissue sample", "blood sample", "swab"
        ],
        "tr": [
            "adli tıp", "doku örneği",
            "kan örneği", "sürüntü"
        ],
        "ar": [
            "الطب العدلي", "عينة نسيج",
            "عينة دم", "مسحة"
        ]
    },
    "ballistics": {
        "en": [
            "ballistics", "cartridge case",
            "projectile", "bullet", "firearm",
            "ammunition", "caliber"
        ],
        "tr": [
            "balistik", "kovan", "çekirdek",
            "mermi", "ateşli silah", "kalibre"
        ],
        "ar": [
            "المقذوفات", "ظرف فارغ", "مقذوف",
            "رصاصة", "سلاح ناري", "عيار"
        ]
    },
    "documents": {
        "en": [
            "questioned document", "signature",
            "handwriting", "passport",
            "identity card", "ink examination"
        ],
        "tr": [
            "belge inceleme", "imza",
            "el yazısı", "pasaport", "kimlik kartı"
        ],
        "ar": [
            "فحص المستندات", "توقيع",
            "خط اليد", "جواز سفر", "بطاقة هوية"
        ]
    },
    "digital_forensics": {
        "en": [
            "digital forensics", "mobile phone",
            "computer", "hard drive", "USB drive",
            "memory card", "digital evidence"
        ],
        "tr": [
            "dijital adli bilişim", "cep telefonu",
            "bilgisayar", "sabit disk",
            "USB bellek", "hafıza kartı"
        ],
        "ar": [
            "الأدلة الرقمية", "هاتف محمول",
            "حاسوب", "قرص صلب", "ذاكرة USB"
        ]
    },
    "fire_debris": {
        "en": [
            "fire investigation", "arson",
            "fire debris", "accelerant",
            "burnt material", "sample container"
        ],
        "tr": [
            "yangın inceleme", "kundaklama",
            "yangın kalıntısı", "yanıcı madde",
            "numune kabı"
        ],
        "ar": [
            "الحرائق", "الحريق العمد",
            "مخلفات الحريق", "مادة مسرعة للاشتعال",
            "وعاء عينة"
        ]
    }
}

COMMON_TERMS = {
    "en": [
        "case", "case number", "case kind", "case date",
        "evidence", "evidence class", "evidence type",
        "package", "package number", "barcode",
        "seal number", "received quantity",
        "analysis", "returned quantity"
    ],
    "tr": [
        "dosya", "dosya numarası", "dosya türü",
        "dosya tarihi", "delil", "delil sınıfı",
        "delil türü", "paket", "paket numarası",
        "barkod", "mühür numarası", "analiz"
    ],
    "ar": [
        "قضية", "رقم القضية", "نوع القضية",
        "تاريخ القضية", "دليل", "صنف الدليل",
        "نوع الدليل", "حرز", "رقم الحرز",
        "الباركود", "رقم الختم", "تحليل"
    ]
}

FIELD_TERMS = {
    "case_kind": {
        "en": ["case type", "criminal case"],
        "tr": ["dosya türü", "adli dosya"],
        "ar": ["نوع القضية", "قضية جنائية"]
    },
    "package_type": {
        "en": [
            "paper envelope", "plastic bag",
            "cardboard box", "sealed container"
        ],
        "tr": [
            "kağıt zarf", "plastik poşet",
            "karton kutu", "mühürlü kap"
        ],
        "ar": [
            "ظرف ورقي", "كيس بلاستيكي",
            "صندوق كرتوني", "عبوة مختومة"
        ]
    },
    "evidence_class": {
        "en": ["biological", "chemical", "physical", "digital"],
        "tr": ["biyolojik", "kimyasal", "fiziksel", "dijital"],
        "ar": ["بيولوجي", "كيميائي", "مادي", "رقمي"]
    },
    "evidence_type": {
        "en": ["swab", "tablet", "capsule", "sample"],
        "tr": ["sürüntü", "tablet", "kapsül", "numune"],
        "ar": ["مسحة", "قرص", "كبسولة", "عينة"]
    }
}

# Examples only — replace with official CLIMS class/type mappings.
EVIDENCE_TYPE_TERMS = {
    "biological": {
        "en": ["anal swab", "buccal swab", "blood sample"],
        "tr": ["anal sürüntü", "yanak içi sürüntü", "kan örneği"],
        "ar": ["مسحة شرجية", "مسحة فموية", "عينة دم"]
    }
}
