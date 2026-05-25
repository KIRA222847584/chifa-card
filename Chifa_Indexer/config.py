"""
Chifa Indexer — ملف الإعدادات المركزي المحسّن
نظام ألوان فاخر وراقي ثلاثي الأبعاد مع خطوط عصرية
"""

# === قاعدة البيانات ===
DB_NAME = "chifa_cards.db"
BACKUP_DIR = "backup"
MAX_BACKUPS = 10  # أقصى عدد نسخ احتياطية محفوظة

# === اسم التطبيق المخصص ===
APP_NAME_AR = "Khlifi Chifa — خليفي شفا"
APP_NAME_EN = "Khlifi Chifa"
DEVELOPER_SIGNATURE = "من تطوير: محمد الحبيب وهاب | 2026-05-23"

# === الألوان الجاهزة للكلاسات (Preset Colors) ===
PRESET_COLORS = [
    "#10b981",  # أخضر زمردي
    "#3b82f6",  # أزرق ملكي
    "#8b5cf6",  # بنفسجي ساحر
    "#ec4899",  # وردي حيوي
    "#ef4444",  # أحمر كرزي
    "#f59e0b",  # ذهبي دافئ
    "#06b6d4",  # سماوي/فيروزي
    "#64748b",  # رمادي كلاسيكي
]

# === حالات البطاقات وألوانها الفاخرة ===
STATUSES = ["موجودة", "مسحوبة", "ناقصة", "عند الزبون"]

STATUS_COLORS = {
    "موجودة":    {"bg": "#064e3b", "fg": "#34d399", "hover": "#047857"},  # أخضر زمردي عميق وتألق أخضر فاتح
    "مسحوبة":    {"bg": "#1f2937", "fg": "#9ca3af", "hover": "#374151"},  # رمادي داكن هادئ
    "ناقصة":     {"bg": "#7f1d1d", "fg": "#fca5a5", "hover": "#b91c1c"},  # أحمر كرزي ناعم
    "عند الزبون": {"bg": "#78350f", "fg": "#fcd34d", "hover": "#b45309"},  # ذهبي دافئ فاخر
}

STATUS_ICONS = {
    "موجودة":    "🟢",
    "مسحوبة":    "⚫",
    "ناقصة":     "🔴",
    "عند الزبون": "🟡",
}

# === ألوان الواجهة الفاخرة (Premium Palette) ===
COLORS = {
    "bg_main":       "#070a13",  # خلفية داكنة عميقة جداً تمنح مظهرًا حديثًا
    "bg_panel":      "#0f1524",  # خلفية اللوحات الجانبية (Glassmorphism look)
    "bg_card":       "#131b2e",  # خلفية البطاقات الداخلية
    
    "primary":       "#10b981",  # أخضر زمردي حيوي وأنيق (Chifa Primary)
    "primary_hover": "#059669",  # لون تفاعل الأخضر
    
    "secondary":     "#3b82f6",  # أزرق ملكي متألق للبحث والتحديد والتصميم
    "secondary_hover": "#2563eb",
    
    "danger":        "#ef4444",  # أحمر ناعم جذاب
    "danger_hover":  "#dc2626",
    
    "gold":          "#fbbf24",  # ذهبي ناصع للتمييز والإضاءة
    "gold_hover":    "#f59e0b",
    
    "border":        "#1e293b",  # حدود ناعمة ومضيئة
    "border_highlight": "#334155",
    
    "text_title":    "#f8fafc",  # نصوص رئيسية ناصعة
    "text_main":     "#e2e8f0",  # نصوص عادية
    "text_muted":    "#64748b",  # نصوص ثانوية هادئة
}


# === الخطوط العصرية الراقية ===
# نستخدم خط Dubai الرائع و Segoe UI الفاخر المتوفرين في نظام Windows افتراضياً
FONT_FAMILY = "Dubai"  # أو Segoe UI

FONTS = {
    "title":      (FONT_FAMILY, 22, "bold"),
    "subtitle":   (FONT_FAMILY, 16, "bold"),
    "heading":    (FONT_FAMILY, 14, "bold"),
    "body":       (FONT_FAMILY, 12, "bold"),
    "body_bold":  (FONT_FAMILY, 12, "bold"),
    "small":      (FONT_FAMILY, 11),
    "small_bold": (FONT_FAMILY, 11, "bold"),
    "tree":       (FONT_FAMILY, 11),
    "tree_head":  (FONT_FAMILY, 12, "bold"),
    "status":     (FONT_FAMILY, 10),
}

# === أبعاد النافذة ===
WINDOW = {
    "width":      1250,
    "height":     730,
    "min_width":  1050,
    "min_height": 620,
}

# === تصدير البيانات ===
CSV_HEADERS = ["ID", "الاسم", "اللقب", "تاريخ الميلاد", "الكلاس", "الملاحظات", "الحالة", "تاريخ الإضافة", "آخر تعديل"]
