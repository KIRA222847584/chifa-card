"""
Chifa Indexer — وحدة قاعدة البيانات
إدارة بطاقات الشفاء مع SQLite
"""

import sqlite3
import os
import shutil
import re
import csv
import glob
import json
import socket
import threading
import xmlrpc.client
from xmlrpc.server import SimpleXMLRPCServer
from datetime import datetime
from config import DB_NAME, BACKUP_DIR, MAX_BACKUPS, CSV_HEADERS


# ═══════════════════════════════════════════════════════════════
# إعدادات الشبكة ومشاركة البيانات (Local Network Sharing)
# ═══════════════════════════════════════════════════════════════

NETWORK_CONFIG_FILE = "network_config.json"
_client_proxy = None
_network_connected = True

class NetworkConnectionError(Exception):
    """خطأ مخصص عند فشل الاتصال بالخادم الرئيسي."""
    pass

def load_network_config():
    """تحميل إعدادات الشبكة من ملف network_config.json."""
    if os.path.exists(NETWORK_CONFIG_FILE):
        try:
            with open(NETWORK_CONFIG_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {"mode": "local", "server_ip": "127.0.0.1", "server_port": 8000}

def save_network_config(mode, server_ip, server_port):
    """حفظ إعدادات الشبكة إلى ملف network_config.json."""
    config = {
        "mode": mode,
        "server_ip": server_ip,
        "server_port": int(server_port)
    }
    with open(NETWORK_CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=4)
    # تصفير الوكيل لإعادة تهيئته عند الحاجة بالقيم الجديدة
    global _client_proxy
    _client_proxy = None

def get_local_ip():
    """اكتشاف عنوان IP الخاص بالجهاز على الشبكة المحلية تلقائياً."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        try:
            return socket.gethostbyname(socket.gethostname())
        except Exception:
            return "127.0.0.1"

def is_client_mode():
    """التحقق مما إذا كان البرنامج يعمل كجهاز فرعي (عميل)."""
    cfg = load_network_config()
    return cfg.get("mode") == "client"

def get_client_proxy():
    """الحصول على وكيل الاتصال بالخادم الرئيسي."""
    global _client_proxy
    if _client_proxy is None:
        cfg = load_network_config()
        # مهلة استجابة قصيرة (5 ثوانٍ) لمنع تجميد واجهة التطبيق
        server_url = f"http://{cfg.get('server_ip', '127.0.0.1')}:{cfg.get('server_port', 8000)}/"
        _client_proxy = xmlrpc.client.ServerProxy(server_url, allow_none=True, timeout=5)
    return _client_proxy

def is_network_connected():
    """التحقق من حالة اتصال الشبكة الحالية (للعميل)."""
    if not is_client_mode():
        return True
    return _network_connected

def _call_remote(func_name, *args, **kwargs):
    """توجيه نداء الدالة للخادم الرئيسي في وضع العميل مع معالجة الأخطاء."""
    global _network_connected
    try:
        proxy = get_client_proxy()
        func = getattr(proxy, func_name)
        result = func(*args, **kwargs)
        _network_connected = True
        return result
    except Exception as e:
        print(f"Network call failed: {func_name} - {e}")
        _network_connected = False
        raise NetworkConnectionError("تعذر الاتصال بالكمبيوتر الرئيسي.") from e

# ═══════════════════════════════════════════════════════════
# خادم الشبكة الخلفي المدمج (XML-RPC Daemon Thread Server)
# ═══════════════════════════════════════════════════════════

class XMLRPCServerThread(threading.Thread):
    def __init__(self, ip, port):
        super().__init__()
        self.ip = ip
        self.port = port
        self.daemon = True
        self.server = None

    def run(self):
        try:
            self.server = SimpleXMLRPCServer((self.ip, self.port), allow_none=True, logRequests=False)
            
            # تسجيل الدالة التجريبية للتحقق من الاتصال
            self.server.register_function(lambda: True, "ping")
            
            # تسجيل دوال قاعدة البيانات
            self.server.register_function(init_db, "init_db")
            self.server.register_function(add_class, "add_class")
            self.server.register_function(update_class, "update_class")
            self.server.register_function(delete_class, "delete_class")
            self.server.register_function(get_classes, "get_classes")
            self.server.register_function(get_class_card_count, "get_class_card_count")
            self.server.register_function(add_card, "add_card")
            self.server.register_function(update_card, "update_card")
            self.server.register_function(update_card_status, "update_card_status")
            self.server.register_function(delete_card, "delete_card")
            self.server.register_function(get_card_by_id, "get_card_by_id")
            self.server.register_function(search_cards, "search_cards")
            self.server.register_function(get_detailed_statistics, "get_detailed_statistics")
            self.server.register_function(backup_database, "backup_database")
            self.server.register_function(get_unique_last_names, "get_unique_last_names")
            
            print(f"XML-RPC Server started successfully on {self.ip}:{self.port}")
            self.server.serve_forever()
        except Exception as e:
            print(f"Failed to start XML-RPC Server: {e}")

_running_server_thread = None

def start_server_in_background(ip="0.0.0.0", port=8000):
    """بدء خادم البيانات في خيط خلفي مستقل."""
    global _running_server_thread
    if _running_server_thread is None or not _running_server_thread.is_alive():
        _running_server_thread = XMLRPCServerThread(ip, int(port))
        _running_server_thread.start()
    return _running_server_thread


# ═══════════════════════════════════════════════════════════════
# الاتصال بقاعدة البيانات
# ═══════════════════════════════════════════════════════════════

def connect():
    """إنشاء اتصال بقاعدة البيانات مع تفعيل المفاتيح الأجنبية."""
    conn = sqlite3.connect(DB_NAME)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def normalize_arabic(text):
    """توحيد الحروف العربية للبحث الذكي."""
    if not text:
        return ""
    text = re.sub(r'[أإآ]', 'ا', text)
    text = re.sub(r'ة', 'ه', text)
    text = re.sub(r'ى', 'ي', text)
    text = re.sub(r'ؤ', 'و', text)
    text = re.sub(r'ئ', 'ي', text)
    text = re.sub(r'[ًٌٍَُِّْ]', '', text)  # إزالة التشكيل
    text = re.sub(r'\s+', ' ', text).strip()
    return text


# ═══════════════════════════════════════════════════════════════
# إنشاء وتهيئة قاعدة البيانات
# ═══════════════════════════════════════════════════════════════

def init_db():
    """إنشاء الجداول والفهارس عند أول تشغيل."""
    if is_client_mode():
        return  # العميل لا يقوم بتهيئة قاعدة بيانات محلية
    try:
        with connect() as conn:
            cursor = conn.cursor()
            cursor.execute('''CREATE TABLE IF NOT EXISTS classes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                class_name TEXT NOT NULL,
                class_color TEXT DEFAULT '#1f538d',
                class_gender TEXT DEFAULT 'عام',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )''')
            cursor.execute('''CREATE TABLE IF NOT EXISTS cards (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                first_name TEXT NOT NULL,
                last_name TEXT NOT NULL,
                birth_date TEXT,
                notes TEXT,
                status TEXT DEFAULT 'موجودة',
                class_id INTEGER,
                gender TEXT DEFAULT 'رجال',
                normalized_search TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(class_id) REFERENCES classes(id) ON DELETE SET NULL
            )''')
            
            # هجرة قاعدة البيانات: إضافة عمود الجنس إذا لم يكن موجوداً
            cursor.execute("PRAGMA table_info(cards)")
            columns = [info[1] for info in cursor.fetchall()]
            if 'gender' not in columns:
                cursor.execute("ALTER TABLE cards ADD COLUMN gender TEXT DEFAULT 'رجال'")
                
            # هجرة قاعدة البيانات: إضافة عمود الجنس للكلاس إذا لم يكن موجوداً
            cursor.execute("PRAGMA table_info(classes)")
            columns_cls = [info[1] for info in cursor.fetchall()]
            if 'class_gender' not in columns_cls:
                cursor.execute("ALTER TABLE classes ADD COLUMN class_gender TEXT DEFAULT 'عام'")
                
            # فهارس لتسريع البحث
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_cards_search ON cards(normalized_search)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_cards_status ON cards(status)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_cards_class ON cards(class_id)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_cards_updated ON cards(updated_at)')
            conn.commit()

        if not os.path.exists(BACKUP_DIR):
            os.makedirs(BACKUP_DIR)

    except sqlite3.Error as e:
        print(f"خطأ في تهيئة قاعدة البيانات: {e}")
        raise


# ═══════════════════════════════════════════════════════════════
# إدارة الكلاسات (التصنيفات)
# ═══════════════════════════════════════════════════════════════

def add_class(name, color, gender="عام"):
    """إضافة كلاس جديد مع تصنيف الجنس."""
    if is_client_mode():
        return _call_remote("add_class", name, color, gender)
    try:
        with connect() as conn:
            conn.execute("INSERT INTO classes (class_name, class_color, class_gender) VALUES (?, ?, ?)", (name, color, gender))
            conn.commit()
        return True
    except sqlite3.Error as e:
        print(f"خطأ في إضافة الكلاس: {e}")
        return False


def update_class(class_id, new_name, new_color, new_gender="عام"):
    """تعديل اسم ولون وجنس كلاس موجود."""
    if is_client_mode():
        return _call_remote("update_class", class_id, new_name, new_color, new_gender)
    try:
        with connect() as conn:
            conn.execute("UPDATE classes SET class_name = ?, class_color = ?, class_gender = ? WHERE id = ?",
                         (new_name, new_color, new_gender, class_id))
            conn.commit()
        return True
    except sqlite3.Error as e:
        print(f"خطأ في تعديل الكلاس: {e}")
        return False


def delete_class(class_id):
    """حذف كلاس. البطاقات المرتبطة ستبقى بدون كلاس (ON DELETE SET NULL)."""
    if is_client_mode():
        return _call_remote("delete_class", class_id)
    try:
        with connect() as conn:
            conn.execute("DELETE FROM classes WHERE id = ?", (class_id,))
            conn.commit()
        return True
    except sqlite3.Error as e:
        print(f"خطأ في حذف الكلاس: {e}")
        return False


def get_classes():
    """جلب جميع الكلاسات مع عدد البطاقات لكل كلاس وجنس الكلاس."""
    if is_client_mode():
        return _call_remote("get_classes")
    try:
        with connect() as conn:
            cursor = conn.cursor()
            cursor.execute('''SELECT c.id, c.class_name, c.class_color, COUNT(ca.id), c.class_gender
                              FROM classes c LEFT JOIN cards ca ON c.id = ca.class_id
                              GROUP BY c.id
                              ORDER BY c.class_name''')
            return cursor.fetchall()
    except sqlite3.Error as e:
        print(f"خطأ في جلب الكلاسات: {e}")
        return []


def get_class_card_count(class_id):
    """عدد البطاقات المرتبطة بكلاس معين."""
    if is_client_mode():
        return _call_remote("get_class_card_count", class_id)
    try:
        with connect() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM cards WHERE class_id = ?", (class_id,))
            return cursor.fetchone()[0]
    except sqlite3.Error:
        return 0


# ═══════════════════════════════════════════════════════════════
# إدارة البطاقات
# ═══════════════════════════════════════════════════════════════

def add_card(full_name, birth_date, class_id, notes, status, gender="رجال"):
    """إضافة بطاقة جديدة."""
    if is_client_mode():
        return _call_remote("add_card", full_name, birth_date, class_id, notes, status, gender)
    try:
        with connect() as conn:
            search_text = normalize_arabic(f"{full_name} {birth_date} {notes} {gender}")
            current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            conn.execute('''INSERT INTO cards
                (first_name, last_name, birth_date, class_id, notes, status, gender, normalized_search, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                (full_name, "", birth_date, class_id, notes, status, gender, search_text, current_time, current_time))
            conn.commit()
        return True
    except sqlite3.Error as e:
        print(f"خطأ في إضافة البطاقة: {e}")
        return False


def update_card(card_id, full_name, birth_date, class_id, notes, status, gender="رجال"):
    """تعديل بطاقة موجودة."""
    if is_client_mode():
        return _call_remote("update_card", card_id, full_name, birth_date, class_id, notes, status, gender)
    try:
        with connect() as conn:
            search_text = normalize_arabic(f"{full_name} {birth_date} {notes} {gender}")
            current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            conn.execute('''UPDATE cards SET
                first_name = ?, last_name = ?, birth_date = ?, class_id = ?,
                notes = ?, status = ?, gender = ?, normalized_search = ?, updated_at = ?
                WHERE id = ?''',
                (full_name, "", birth_date, class_id, notes, status, gender, search_text, current_time, card_id))
            conn.commit()
        return True
    except sqlite3.Error as e:
        print(f"خطأ في تعديل البطاقة: {e}")
        return False


def update_card_status(card_id, new_status):
    """تغيير حالة بطاقة."""
    if is_client_mode():
        return _call_remote("update_card_status", card_id, new_status)
    try:
        with connect() as conn:
            current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            conn.execute("UPDATE cards SET status = ?, updated_at = ? WHERE id = ?",
                         (new_status, current_time, card_id))
            conn.commit()
        return True
    except sqlite3.Error as e:
        print(f"خطأ في تغيير الحالة: {e}")
        return False


def delete_card(card_id):
    """حذف بطاقة."""
    if is_client_mode():
        return _call_remote("delete_card", card_id)
    try:
        with connect() as conn:
            conn.execute("DELETE FROM cards WHERE id = ?", (card_id,))
            conn.commit()
        return True
    except sqlite3.Error as e:
        print(f"خطأ في حذف البطاقة: {e}")
        return False


def get_card_by_id(card_id):
    """جلب بطاقة واحدة بالـ ID."""
    if is_client_mode():
        return _call_remote("get_card_by_id", card_id)
    try:
        with connect() as conn:
            cursor = conn.cursor()
            cursor.execute('''SELECT ca.id, ca.first_name, ca.last_name, ca.birth_date,
                              c.class_name, ca.notes, ca.status, ca.created_at, ca.updated_at, ca.class_id, ca.gender
                              FROM cards ca LEFT JOIN classes c ON ca.class_id = c.id
                              WHERE ca.id = ?''', (card_id,))
            return cursor.fetchone()
    except sqlite3.Error:
        return None


# ═══════════════════════════════════════════════════════════════
# البحث والفلترة
# ═══════════════════════════════════════════════════════════════

def search_cards(query="", class_id=None, status_filter=None, gender_filter=None):
    """بحث ذكي في البطاقات مع فلترة اختيارية بالكلاس والحالة والجنس."""
    if is_client_mode():
        return _call_remote("search_cards", query, class_id, status_filter, gender_filter)
    try:
        with connect() as conn:
            cursor = conn.cursor()
            conditions = []
            params = []

            if query:
                normalized_query = f"%{normalize_arabic(query)}%"
                raw_query = f"%{query}%"
                conditions.append("(ca.normalized_search LIKE ? OR ca.first_name LIKE ? OR ca.last_name LIKE ?)")
                params.extend([normalized_query, raw_query, raw_query])

            if class_id is not None:
                conditions.append("ca.class_id = ?")
                params.append(class_id)

            if status_filter:
                conditions.append("ca.status = ?")
                params.append(status_filter)

            if gender_filter:
                conditions.append("ca.gender = ?")
                params.append(gender_filter)

            where_clause = "WHERE " + " AND ".join(conditions) if conditions else ""

            cursor.execute(f'''SELECT ca.id, ca.first_name, ca.last_name, ca.birth_date,
                               c.class_name, ca.notes, ca.status, ca.created_at, ca.updated_at, ca.class_id, ca.gender
                               FROM cards ca LEFT JOIN classes c ON ca.class_id = c.id
                               {where_clause}
                               ORDER BY ca.updated_at DESC''', params)
            return cursor.fetchall()
    except sqlite3.Error as e:
        print(f"خطأ في البحث: {e}")
        return []


def get_unique_last_names():
    """جلب الألقاب الفريدة للاقتراحات التلقائية."""
    if is_client_mode():
        return _call_remote("get_unique_last_names")
    try:
        with connect() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT DISTINCT last_name FROM cards ORDER BY last_name ASC")
            return [row[0] for row in cursor.fetchall()]
    except sqlite3.Error:
        return []


# ═══════════════════════════════════════════════════════════════
# الإحصائيات
# ═══════════════════════════════════════════════════════════════

def get_statistics():
    """إحصائيات أساسية (للتوافق مع الكود القديم)."""
    if is_client_mode():
        return _call_remote("get_statistics")
    try:
        with connect() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM cards")
            total_cards = cursor.fetchone()[0]
            cursor.execute("SELECT COUNT(*) FROM classes")
            total_classes = cursor.fetchone()[0]
            cursor.execute("SELECT COUNT(*) FROM cards WHERE status='مسحوبة'")
            withdrawn = cursor.fetchone()[0]
            return total_cards, total_classes, withdrawn
    except sqlite3.Error:
        return 0, 0, 0


def get_detailed_statistics():
    """إحصائيات مفصلة: عداد لكل حالة + إجمالي."""
    if is_client_mode():
        return _call_remote("get_detailed_statistics")
    try:
        with connect() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM cards")
            total = cursor.fetchone()[0]
            cursor.execute("SELECT COUNT(*) FROM classes")
            total_classes = cursor.fetchone()[0]
            cursor.execute("SELECT status, COUNT(*) FROM cards GROUP BY status")
            status_counts = dict(cursor.fetchall())
            
            # جلب إحصائيات الجنس
            cursor.execute("SELECT gender, COUNT(*) FROM cards GROUP BY gender")
            gender_counts = dict(cursor.fetchall())
            
            return {
                "total": total,
                "classes": total_classes,
                "موجودة": status_counts.get("موجودة", 0),
                "مسحوبة": status_counts.get("مسحوبة", 0),
                "ناقصة": status_counts.get("ناقصة", 0),
                "عند الزبون": status_counts.get("عند الزبون", 0),
                "رجال": gender_counts.get("رجال", 0),
                "نساء": gender_counts.get("نساء", 0),
            }
    except sqlite3.Error:
        return {"total": 0, "classes": 0, "موجودة": 0, "مسحوبة": 0, "ناقصة": 0, "عند الزبون": 0, "رجال": 0, "نساء": 0}


# ═══════════════════════════════════════════════════════════════
# النسخ الاحتياطي والتصدير
# ═══════════════════════════════════════════════════════════════

def backup_database():
    """إنشاء نسخة احتياطية بالتاريخ والوقت. يحذف الأقدم إذا تجاوز الحد."""
    if is_client_mode():
        try:
            return _call_remote("backup_database")
        except Exception as e:
            return False, str(e)
    try:
        if not os.path.exists(DB_NAME):
            return False, "قاعدة البيانات غير موجودة"

        if not os.path.exists(BACKUP_DIR):
            os.makedirs(BACKUP_DIR)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = os.path.join(BACKUP_DIR, f"chifa_backup_{timestamp}.db")
        shutil.copy2(DB_NAME, backup_path)

        # حذف النسخ القديمة إذا تجاوز العدد MAX_BACKUPS
        backups = sorted(glob.glob(os.path.join(BACKUP_DIR, "chifa_backup_*.db")))
        while len(backups) > MAX_BACKUPS:
            os.remove(backups.pop(0))

        return True, backup_path
    except Exception as e:
        return False, str(e)


def export_to_csv(filepath):
    """تصدير جميع البطاقات إلى ملف CSV."""
    try:
        cards = search_cards()
        with open(filepath, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.writer(f)
            writer.writerow(CSV_HEADERS)
            for card in cards:
                writer.writerow(card[:9])  # id through updated_at
        return True, f"تم تصدير {len(cards)} بطاقة"
    except Exception as e:
        return False, str(e)
