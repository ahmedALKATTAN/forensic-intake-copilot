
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
        "en": ["biological", "chemical", "physical", "digital",
               "financial", "identity document", "document", "firearms"],
        "tr": ["biyolojik", "kimyasal", "fiziksel", "dijital",
               "finansal", "kimlik belgesi", "belge", "ateşli silah"],
        "ar": ["بيولوجي", "كيميائي", "مادي", "رقمي",
               "مالي", "وثيقة هوية", "مستند", "أسلحة نارية"]
    },
    "evidence_type": {
        "en": ["swab", "tablet", "capsule", "sample"],
        "tr": ["sürüntü", "tablet", "kapsül", "numune"],
        "ar": ["مسحة", "قرص", "كبسولة", "عينة"]
    }
}

# Examples only — replace with official CLIMS class/type mappings.
# Words Whisper should expect when dictating the Evidence Type field
# for each evidence class.
EVIDENCE_TYPE_TERMS = {
    "biological": {
        "en": ["anal swab", "buccal swab", "vaginal swab", "skin swab",
               "blood sample", "blood tube", "blood stain", "urine sample",
               "hair sample", "fingernail clipping", "cigarette butt",
               "sexual assault kit"],
        "tr": ["anal sürüntü", "yanak içi sürüntü", "vajinal sürüntü",
               "deri sürüntüsü", "kan örneği", "kan tüpü", "kan lekesi",
               "idrar örneği", "saç örneği", "tırnak kesiği",
               "sigara izmariti"],
        "ar": ["مسحة شرجية", "مسحة فموية", "مسحة مهبلية", "مسحة جلدية",
               "عينة دم", "أنبوب دم", "بقعة دم", "عينة بول", "عينة شعر",
               "قلامة أظافر", "عقب سيجارة"]
    },
    "chemical": {
        "en": ["tablet", "capsule", "powder", "plant material",
               "blister pack", "medicine box", "ampoule", "vial", "syringe",
               "liquid sample"],
        "tr": ["tablet", "kapsül", "toz", "bitkisel materyal",
               "blister ambalaj", "ilaç kutusu", "ampul", "flakon",
               "enjektör", "sıvı numune"],
        "ar": ["قرص", "كبسولة", "مسحوق", "مواد نباتية", "شريط أقراص",
               "علبة دواء", "أمبولة", "قارورة", "حقنة", "عينة سائلة"]
    },
    "digital": {
        "en": ["mobile phone", "laptop", "tablet computer",
               "desktop computer", "hard drive", "USB flash drive",
               "memory card", "SIM card", "smartwatch", "digital camera",
               "CCTV recorder"],
        "tr": ["cep telefonu", "dizüstü bilgisayar", "tablet bilgisayar",
               "masaüstü bilgisayar", "sabit disk", "USB bellek",
               "hafıza kartı", "SIM kart", "akıllı saat",
               "fotoğraf makinesi"],
        "ar": ["هاتف محمول", "حاسوب محمول", "جهاز لوحي", "حاسوب مكتبي",
               "قرص صلب", "فلاشة", "بطاقة ذاكرة", "شريحة", "ساعة ذكية",
               "كاميرا"]
    },
    "financial": {
        "en": ["banknote", "cash", "coin", "credit card", "debit card",
               "bank card", "wallet", "bank check"],
        "tr": ["banknot", "nakit", "madeni para", "kredi kartı",
               "banka kartı", "cüzdan", "çek"],
        "ar": ["نقود", "أوراق نقدية", "عملة معدنية", "بطاقة ائتمان",
               "بطاقة بنكية", "محفظة", "شيك"]
    },
    "identity": {
        "en": ["ID card", "identity card", "passport", "driver license"],
        "tr": ["kimlik kartı", "pasaport", "ehliyet", "sürücü belgesi"],
        "ar": ["بطاقة هوية", "جواز سفر", "رخصة قيادة"]
    },
    "document": {
        "en": ["business card", "document", "paper", "handwritten note",
               "letter", "notebook", "receipt", "invoice", "envelope",
               "pen", "pencil"],
        "tr": ["kartvizit", "belge", "evrak", "kağıt", "el yazısı not",
               "mektup", "defter", "fiş", "fatura", "zarf", "kalem",
               "kurşun kalem"],
        "ar": ["بطاقة عمل", "وثيقة", "مستند", "ورقة", "ملاحظة مكتوبة",
               "رسالة", "دفتر", "إيصال", "فاتورة", "ظرف", "قلم",
               "قلم رصاص"]
    },
    "firearms": {
        "en": ["handgun", "pistol", "revolver", "rifle", "shotgun",
               "cartridge case", "bullet", "magazine"],
        "tr": ["tabanca", "tüfek", "av tüfeği", "kovan", "mermi",
               "çekirdek", "şarjör"],
        "ar": ["مسدس", "بندقية", "ظرف فارغ", "رصاصة", "مقذوف", "مخزن"]
    },
    "physical": {
        "en": ["knife", "keys", "watch", "jewelry", "ring", "necklace",
               "eyeglasses", "clothing", "shoe", "bag", "lighter"],
        "tr": ["bıçak", "anahtar", "kol saati", "mücevher", "yüzük",
               "kolye", "gözlük", "giysi", "ayakkabı", "çanta", "çakmak"],
        "ar": ["سكين", "مفاتيح", "ساعة", "مجوهرات", "خاتم", "قلادة",
               "نظارة", "ملابس", "حذاء", "حقيبة", "ولاعة"]
    },
}
