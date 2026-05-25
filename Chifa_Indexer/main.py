"""
Chifa Indexer — برنامج إدارة بطاقات الشفاء للصيدلية
الإصدار الاحترافي الأنيق (Premium Modern Design)
يتميز بواجهات زجاجية وتأثيرات حركية فائقة الجمال وألوان متناسقة مريحة للعين
"""

import customtkinter as ctk
from tkinter import ttk, messagebox, Menu, filedialog
import database
import os
from config import (
    STATUSES, STATUS_COLORS, STATUS_ICONS,
    COLORS, FONTS, WINDOW, APP_NAME_AR, APP_NAME_EN, DEVELOPER_SIGNATURE, PRESET_COLORS
)
from tkinter import colorchooser

# تعيين النمط العام
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class ChifaApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # إعدادات النافذة الرئيسية الفاخرة
        self.title(APP_NAME_AR)
        self.geometry(f"{WINDOW['width']}x{WINDOW['height']}")
        self.minsize(WINDOW['min_width'], WINDOW['min_height'])
        self.configure(fg_color=COLORS["bg_main"])

        # محاولة وضع أيقونة البرنامج إذا كانت موجودة
        if os.path.exists("chifa_icon.ico"):
            try:
                self.iconbitmap("chifa_icon.ico")
            except Exception:
                pass

        # تهيئة قاعدة البيانات والنسخ الاحتياطي التلقائي الصامت
        try:
            database.init_db()
            database.backup_database()
        except Exception as e:
            print(f"Silent database startup error: {e}")

        # بدء خادم الشبكة تلقائياً إذا كان التطبيق خادماً رئيسياً
        try:
            net_cfg = database.load_network_config()
            if net_cfg.get("mode") == "server":
                database.start_server_in_background("0.0.0.0", net_cfg.get("server_port", 8000))
        except Exception as e:
            print(f"Failed to auto-start server: {e}")

        # توزيع شبكة المحاذاة (Responsive Grid)
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(1, weight=1)

        # حالة التطبيق الداخلية
        self.current_cards = []
        self.selected_class_id = None  # فلتر الكلاس النشط
        self.sort_column = None
        self.sort_reverse = False

        # بناء الواجهات وعناصر الواجهة الرسومية الفاخرة
        self.create_top_bar()
        self.create_left_panel()
        self.create_center_panel()
        self.create_right_panel()
        self.create_status_bar()
        
        # تفعيل الاختصارات السريعة لزيادة الإنتاجية
        self.setup_hotkeys()
        
        # تحميل وتحديث البيانات لأول مرة
        self.refresh_data()
        self.set_status("تم تحميل البرنامج بنجاح ✨ — نظام ذكي وجاهز للعمل.")

    # ═══════════════════════════════════════════════════════════
    # اختصارات لوحة المفاتيح الفعّالة
    # ═══════════════════════════════════════════════════════════
    def setup_hotkeys(self):
        self.bind('<Control-f>', lambda e: self.search_entry.focus())
        self.bind('<Control-n>', lambda e: self.open_add_card_window())
        self.bind('<Control-e>', lambda e: self.export_csv())
        self.bind('<Control-b>', lambda e: self.manual_backup())
        self.bind('<Delete>', lambda e: self.delete_selected_card())
        self.bind('<Return>', lambda e: self.on_card_select(None) if self.focus_get() == self.tree else None)

    # ═══════════════════════════════════════════════════════════
    # شريط الحالة السفلي (Modern Status Bar)
    # ═══════════════════════════════════════════════════════════
    def create_status_bar(self):
        self.status_frame = ctk.CTkFrame(self, height=35, corner_radius=0, fg_color=COLORS["bg_panel"], border_width=1, border_color=COLORS["border"])
        self.status_frame.grid(row=2, column=0, columnspan=3, sticky="ew")
        self.status_frame.grid_propagate(False)

        self.lbl_status = ctk.CTkLabel(self.status_frame, text="جاهز", font=FONTS["status"],
                                       text_color=COLORS["text_muted"], anchor="w")
        self.lbl_status.pack(side="left", padx=20, fill="x", expand=True)

        # بصمة المطور الفنية في الوسط السفلي
        self.lbl_dev = ctk.CTkLabel(self.status_frame, text=DEVELOPER_SIGNATURE, font=FONTS["status"],
                                    text_color=COLORS["primary"], anchor="center")
        self.lbl_dev.pack(side="right", padx=30)

        self.lbl_count = ctk.CTkLabel(self.status_frame, text="", font=FONTS["status"],
                                      text_color=COLORS["primary"], anchor="e")
        self.lbl_count.pack(side="right", padx=20)

        # مؤشر حالة الشبكة الفاخر
        self.lbl_net_status = ctk.CTkLabel(self.status_frame, text="", font=FONTS["status"], anchor="center")
        self.lbl_net_status.pack(side="right", padx=15)

    def update_network_status_ui(self):
        try:
            net_cfg = database.load_network_config()
            mode = net_cfg.get("mode", "local")
            
            if mode == "local":
                self.lbl_net_status.configure(text="💻 وضع محلي", text_color=COLORS["text_muted"])
            elif mode == "server":
                local_ip = database.get_local_ip()
                self.lbl_net_status.configure(text=f"📡 خادم رئيسي (IP: {local_ip})", text_color=COLORS["primary"])
            elif mode == "client":
                if database.is_network_connected():
                    self.lbl_net_status.configure(text=f"🔗 متصل بالخادم ({net_cfg.get('server_ip')})", text_color="#34d399")
                else:
                    self.lbl_net_status.configure(text=f"⚠️ منقطع عن الخادم ({net_cfg.get('server_ip')})", text_color=COLORS["danger"])
        except Exception:
            pass

    def set_status(self, msg):
        self.lbl_status.configure(text=msg)

    # ═══════════════════════════════════════════════════════════
    # شريط الأدوات العلوي المتميز (Premium Header)
    # ═══════════════════════════════════════════════════════════
    def create_top_bar(self):
        self.top_frame = ctk.CTkFrame(self, corner_radius=15, fg_color=COLORS["bg_panel"], border_width=1, border_color=COLORS["border"])
        self.top_frame.grid(row=0, column=0, columnspan=3, sticky="ew", padx=15, pady=(15, 5))
        
        # عنوان البرنامج الأنيق المخصص
        self.title_lbl = ctk.CTkLabel(self.top_frame, text=f"💚 {APP_NAME_EN}", font=FONTS["title"], text_color=COLORS["primary"])
        self.title_lbl.pack(side="right", padx=25, pady=12)

        # حقل البحث الزجاجي الأنيق
        self.search_entry = ctk.CTkEntry(
            self.top_frame,
            placeholder_text="🔍 ابحث بالاسم، اللقب، أو الملاحظات (Ctrl+F)...",
            width=360, height=38, justify="right", font=FONTS["body"],
            fg_color=COLORS["bg_main"], border_color=COLORS["border"],
            text_color=COLORS["text_main"], placeholder_text_color=COLORS["text_muted"],
            corner_radius=10
        )
        self.search_entry.pack(side="right", padx=15)
        self.search_entry.bind("<KeyRelease>", self.on_search)

        # فلتر الحالات الاحترافي
        self.status_filter_var = ctk.StringVar(value="كل الحالات")
        self.status_filter = ctk.CTkComboBox(
            self.top_frame,
            values=["كل الحالات"] + STATUSES,
            variable=self.status_filter_var,
            justify="right", width=140, height=38, font=FONTS["small_bold"],
            fg_color=COLORS["bg_main"], border_color=COLORS["border"],
            button_color=COLORS["primary"], button_hover_color=COLORS["primary_hover"],
            dropdown_fg_color=COLORS["bg_card"], dropdown_hover_color=COLORS["primary"],
            dropdown_text_color=COLORS["text_main"],
            corner_radius=10,
            command=self.on_filter_change
        )
        self.status_filter.pack(side="right", padx=10)

        # فلتر الجنس الاحترافي
        self.gender_filter_var = ctk.StringVar(value="كل الأجناس")
        self.gender_filter = ctk.CTkComboBox(
            self.top_frame,
            values=["كل الأجناس", "رجال", "نساء"],
            variable=self.gender_filter_var,
            justify="right", width=120, height=38, font=FONTS["small_bold"],
            fg_color=COLORS["bg_main"], border_color=COLORS["border"],
            button_color=COLORS["primary"], button_hover_color=COLORS["primary_hover"],
            dropdown_fg_color=COLORS["bg_card"], dropdown_hover_color=COLORS["primary"],
            dropdown_text_color=COLORS["text_main"],
            corner_radius=10,
            command=self.on_filter_change
        )
        self.gender_filter.pack(side="right", padx=10)
        
        # أزرار الإجراءات مع إيماءات مميزة وتأثيرات Hover ناعمة جداً
        btn_config = {
            "font": FONTS["body_bold"],
            "height": 38,
            "corner_radius": 10,
            "border_width": 1,
        }

        # زر إضافة بطاقة جديدة
        self.btn_add = ctk.CTkButton(
            self.top_frame, text="✨ بطاقة جديدة",
            command=self.open_add_card_window,
            fg_color=COLORS["primary"], hover_color=COLORS["primary_hover"],
            text_color="#ffffff", border_color=COLORS["primary"],
            **btn_config
        )
        self.btn_add.pack(side="left", padx=6, pady=12)

        # زر إضافة كلاس
        self.btn_class = ctk.CTkButton(
            self.top_frame, text="📁 كلاس جديد",
            command=self.open_add_class_window,
            fg_color=COLORS["secondary"], hover_color=COLORS["secondary_hover"],
            text_color="#ffffff", border_color=COLORS["secondary"],
            **btn_config
        )
        self.btn_class.pack(side="left", padx=6)

        # زر النسخ الاحتياطي
        self.btn_backup = ctk.CTkButton(
            self.top_frame, text="💾 نسخة احتياطية",
            command=self.manual_backup,
            fg_color="transparent", hover_color=COLORS["border_highlight"],
            text_color=COLORS["text_main"], border_color=COLORS["border"],
            **btn_config
        )
        self.btn_backup.pack(side="left", padx=6)

        # زر التصدير
        self.btn_export = ctk.CTkButton(
            self.top_frame, text="📤 تصدير CSV",
            command=self.export_csv,
            fg_color="transparent", hover_color=COLORS["border_highlight"],
            text_color=COLORS["text_main"], border_color=COLORS["border"],
            **btn_config
        )
        self.btn_export.pack(side="left", padx=6)

        # زر مشاركة الشبكة
        self.btn_network = ctk.CTkButton(
            self.top_frame, text="🌐 مشاركة الشبكة",
            command=self.open_network_window,
            fg_color="transparent", hover_color=COLORS["border_highlight"],
            text_color=COLORS["primary"], border_color=COLORS["border"],
            **btn_config
        )
        self.btn_network.pack(side="left", padx=6)

    # ═══════════════════════════════════════════════════════════
    # اللوحة اليسرى (قائمة التصنيفات والكلاسات الأنيقة)
    # ═══════════════════════════════════════════════════════════
    def create_left_panel(self):
        self.left_frame = ctk.CTkScrollableFrame(
            self, width=260, corner_radius=15, 
            fg_color=COLORS["bg_panel"], border_width=1, border_color=COLORS["border"]
        )
        self.left_frame.grid(row=1, column=0, sticky="nsew", padx=15, pady=(5, 15))

        header = ctk.CTkFrame(self.left_frame, fg_color="transparent")
        header.pack(fill="x", pady=(8, 15))
        
        ctk.CTkLabel(header, text="📁 كلاسات الملفات", font=FONTS["subtitle"], text_color=COLORS["text_title"]).pack(side="right", padx=10)

        # زر عرض الكل المتميز
        self.btn_all_classes = ctk.CTkButton(
            self.left_frame, text="🔄 عرض جميع الملفات",
            font=FONTS["body_bold"], fg_color=COLORS["bg_card"], hover_color=COLORS["border_highlight"],
            text_color=COLORS["primary"], border_width=1, border_color=COLORS["border"],
            height=36, corner_radius=10,
            command=self.clear_class_filter
        )
        self.btn_all_classes.pack(fill="x", padx=10, pady=(0, 10))

        self.classes_container = ctk.CTkFrame(self.left_frame, fg_color="transparent")
        self.classes_container.pack(fill="both", expand=True)

    def load_classes_ui(self):
        for widget in self.classes_container.winfo_children():
            widget.destroy()

        for row in database.get_classes():
            cls_id, name, color, count = row[0], row[1], row[2], row[3]
            cls_gender = row[4] if len(row) > 4 else "عام"
            is_active = self.selected_class_id == cls_id
            
            # محاكاة إضاءة خفيفة للكلاس النشط
            border_color = COLORS["primary"] if is_active else COLORS["border"]
            border_w = 2 if is_active else 1

            # إطار الكلاس الأنيق بتأثيرات hover
            frame = ctk.CTkFrame(
                self.classes_container, fg_color=COLORS["bg_card"], corner_radius=10,
                border_width=border_w, border_color=border_color
            )
            frame.pack(fill="x", pady=6, padx=8)
            frame.bind("<Button-1>", lambda e, cid=cls_id: self.filter_by_class(cid))

            # مؤشر اللون على اليمين كخط عمودي
            color_indicator = ctk.CTkFrame(frame, width=6, height=35, corner_radius=3, fg_color=color)
            color_indicator.pack(side="right", padx=(5, 10), pady=8)

            gender_icon = "👨" if cls_gender == "رجال" else "👩" if cls_gender == "نساء" else "📁"
            lbl_name = ctk.CTkLabel(frame, text=f"{gender_icon} {name}", font=FONTS["body_bold"],
                                    text_color=COLORS["text_main"], cursor="hand2")
            lbl_name.pack(side="right", padx=5, pady=10)
            lbl_name.bind("<Button-1>", lambda e, cid=cls_id: self.filter_by_class(cid))

            lbl_count = ctk.CTkLabel(frame, text=str(count), font=FONTS["small_bold"],
                                     text_color=color, fg_color=COLORS["bg_main"],
                                     width=25, height=25, corner_radius=6)
            lbl_count.pack(side="left", padx=12, pady=10)
            lbl_count.bind("<Button-1>", lambda e, cid=cls_id: self.filter_by_class(cid))

            # كليك يمين لتعديل الكلاس أو حذفه
            for w in [frame, lbl_name, lbl_count, color_indicator]:
                w.bind("<Button-3>", lambda e, cid=cls_id, n=name, c=color, g=cls_gender: self.show_class_context_menu(e, cid, n, c, g))

    def filter_by_class(self, class_id):
        if self.selected_class_id == class_id:
            self.clear_class_filter()
        else:
            self.selected_class_id = class_id
            self.refresh_data()
            self.set_status(f"🔍 تم تصفية العرض تلقائيًا حسب الكلاس المختار.")

    def clear_class_filter(self):
        self.selected_class_id = None
        self.refresh_data()
        self.set_status("📋 تم إعادة تعيين الفلتر؛ عرض جميع الملفات في الصيدلية.")

    def show_class_context_menu(self, event, class_id, name, color, gender):
        menu = Menu(self, tearoff=0, font=FONTS["small_bold"])
        menu.add_command(label=f"✏️ تعديل كلاس: {name}",
                         command=lambda: self.open_edit_class_window(class_id, name, color, gender))
        menu.add_separator()
        menu.add_command(label=f"🗑️ حذف كلاس: {name}",
                         command=lambda: self.confirm_delete_class(class_id, name))
        menu.post(event.x_root, event.y_root)

    def confirm_delete_class(self, class_id, name):
        count = database.get_class_card_count(class_id)
        msg = f"هل أنت متأكد من رغبتك في حذف تصنيف «{name}» نهائياً؟"
        if count > 0:
            msg += f"\n\n⚠️ تنبيه: هناك {count} بطاقة مسجلة تحت هذا التصنيف، ستصبح بدون تصنيف ولكن لن تُحذف!"
        
        if messagebox.askyesno("تأكيد الحذف", msg):
            database.delete_class(class_id)
            if self.selected_class_id == class_id:
                self.selected_class_id = None
            self.refresh_data()
            self.set_status(f"🗑️ تم حذف الكلاس «{name}» بنجاح.")

    def open_edit_class_window(self, class_id, old_name, old_color, old_gender):
        dialog = ctk.CTkToplevel(self)
        dialog.title("تعديل كلاس")
        dialog.geometry("380x550")
        dialog.attributes("-topmost", True)
        dialog.resizable(False, False)
        dialog.configure(fg_color=COLORS["bg_panel"])

        ctk.CTkLabel(dialog, text="✏️ تعديل تصنيف ملفات", font=FONTS["heading"], text_color=COLORS["primary"]).pack(pady=15)

        ctk.CTkLabel(dialog, text="اسم التصنيف الجديد:", font=FONTS["body"], text_color=COLORS["text_main"]).pack(pady=(5, 0))
        entry_name = ctk.CTkEntry(dialog, justify="right", width=260, fg_color=COLORS["bg_main"], border_color=COLORS["border"])
        entry_name.insert(0, old_name)
        entry_name.pack(pady=5)
        entry_name.focus()

        # إضافة حقل تصنيف جنس الكلاس
        ctk.CTkLabel(dialog, text="تصنيف جنس الكلاس الجديد:", font=FONTS["body_bold"], text_color=COLORS["text_main"]).pack(pady=(10, 0))
        combo_gender = ctk.CTkComboBox(
            dialog, values=["عام", "رجال", "نساء"], justify="right", width=260,
            fg_color=COLORS["bg_main"], border_color=COLORS["border"],
            button_color=COLORS["primary"], button_hover_color=COLORS["primary_hover"],
            dropdown_fg_color=COLORS["bg_card"], dropdown_hover_color=COLORS["primary"]
        )
        combo_gender.set(old_gender)
        combo_gender.pack(pady=5)

        # إدخال اللون الخفي/التلقائي
        entry_color = ctk.CTkEntry(dialog, justify="right", width=260, fg_color=COLORS["bg_main"], border_color=COLORS["border"])
        entry_color.insert(0, old_color)
        
        # شبكة الألوان الجاهزة (Preset Colors Grid)
        ctk.CTkLabel(dialog, text="اختر لوناً للتصنيف:", font=FONTS["body_bold"], text_color=COLORS["text_main"]).pack(pady=(10, 2))
        colors_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        colors_frame.pack(pady=5)

        def select_preset_color(c):
            entry_color.delete(0, 'end')
            entry_color.insert(0, c)
            color_preview.configure(fg_color=c)

        for idx, c in enumerate(PRESET_COLORS):
            row = idx // 4
            col = idx % 4
            btn = ctk.CTkButton(
                colors_frame, text="", width=32, height=32, corner_radius=16,
                fg_color=c, hover_color=c, border_width=1, border_color="#ffffff",
                command=lambda val=c: select_preset_color(val)
            )
            btn.grid(row=row, column=col, padx=8, pady=4)

        # زر اختيار لون مخصص بالكامل
        def pick_custom_color():
            chosen = colorchooser.askcolor(title="اختر لوناً مخصصاً", initialcolor=entry_color.get())
            if chosen and chosen[1]:
                select_preset_color(chosen[1])

        ctk.CTkButton(
            dialog, text="🎨 اختر لوناً مخصصاً بالكامل...", font=FONTS["small_bold"],
            fg_color=COLORS["bg_card"], hover_color=COLORS["border_highlight"],
            text_color=COLORS["primary"], border_width=1, border_color=COLORS["border"],
            height=30, command=pick_custom_color
        ).pack(pady=5)

        # معاينة اللون مباشرة
        color_preview = ctk.CTkFrame(dialog, width=260, height=25, corner_radius=6, fg_color=old_color)
        color_preview.pack(pady=8)

        def save():
            name = entry_name.get().strip()
            color = entry_color.get().strip()
            gender = combo_gender.get()
            if name:
                database.update_class(class_id, name, color, gender)
                self.refresh_data()
                self.set_status(f"✏️ تم حفظ تعديلات الكلاس «{name}» بنجاح.")
                dialog.destroy()

        ctk.CTkButton(
            dialog, text="💾 حفظ وتطبيق", font=FONTS["body_bold"],
            fg_color=COLORS["primary"], hover_color=COLORS["primary_hover"],
            command=save, width=180, height=36, corner_radius=8
        ).pack(pady=15)

    # ═══════════════════════════════════════════════════════════
    # جدول عرض البيانات المركزي الفاخر (Modern Grid)
    # ═══════════════════════════════════════════════════════════
    def create_center_panel(self):
        self.center_frame = ctk.CTkFrame(
            self, corner_radius=15, 
            fg_color=COLORS["bg_panel"], border_width=1, border_color=COLORS["border"]
        )
        self.center_frame.grid(row=1, column=1, sticky="nsew", padx=5, pady=(5, 15))

        # تنسيق الجدول (Modern styling for Treeview)
        style = ttk.Style()
        style.theme_use("default")
        
        # تخصيص شامل للجسم والعناوين
        style.configure(
            "Treeview",
            background=COLORS["bg_panel"],
            foreground=COLORS["text_main"],
            rowheight=38,
            fieldbackground=COLORS["bg_panel"],
            borderwidth=0,
            font=FONTS["tree"]
        )
        
        style.configure(
            "Treeview.Heading",
            background=COLORS["bg_card"],
            foreground=COLORS["text_title"],
            relief="flat",
            font=FONTS["tree_head"]
        )
        
        # تغيير مظهر الأسطر المحددة بنعومة فائقة
        style.map('Treeview', background=[('selected', COLORS["secondary"])], foreground=[('selected', '#ffffff')])

        cols = ("row_num", "id", "full_name", "gender", "birth_date", "class_name", "status")
        col_texts = ["#", "معرّف ID", "الاسم واللقب", "الجنس", "تاريخ الميلاد", "التصنيف", "حالة البطاقة"]

        self.tree = ttk.Treeview(self.center_frame, columns=cols, show="headings")

        col_widths = {
            "row_num": 45, 
            "id": 65, 
            "full_name": 200, 
            "gender": 60,
            "birth_date": 110, 
            "class_name": 110, 
            "status": 100
        }

        for col, text in zip(cols, col_texts):
            anchor = "center" if col not in ("first_name", "last_name", "full_name") else "e"
            self.tree.heading(col, text=text, command=lambda c=col: self.sort_by_column(c))
            self.tree.column(col, anchor=anchor, width=col_widths.get(col, 100))

        # تعيين ألوان وتأثيرات الحالات الفاخرة بشكل رائع
        for status, c_info in STATUS_COLORS.items():
            self.tree.tag_configure(status, background=c_info["bg"], foreground=c_info["fg"])

        self.tree.pack(fill="both", expand=True, padx=10, pady=10)
        
        # ربط الأحداث بالجدول
        self.tree.bind("<<TreeviewSelect>>", self.on_card_select)
        self.tree.bind("<Button-3>", self.show_context_menu)
        self.tree.bind("<Double-1>", lambda e: self.open_edit_card_window())

    def sort_by_column(self, col):
        """الترتيب التلقائي للأعمدة عند النقر عليها بشكل تصاعدي/تنازلي."""
        if self.sort_column == col:
            self.sort_reverse = not self.sort_reverse
        else:
            self.sort_column = col
            self.sort_reverse = False

        col_map = {
            "row_num": None, "id": 0, "full_name": 1,
            "birth_date": 3, "class_name": 4, "status": 6
        }

        idx = col_map.get(col)
        if idx is not None and self.current_cards:
            self.current_cards.sort(key=lambda c: (c[idx] or ""), reverse=self.sort_reverse)
            self._populate_tree()

    def _populate_tree(self):
        """ملء الجدول بالبيانات المتاحة."""
        self.tree.delete(*self.tree.get_children())
        for i, card in enumerate(self.current_cards, 1):
            full_name = f"{card[1]} {card[2]}".strip()
            gender = card[10] if len(card) > 10 else "رجال"
            self.tree.insert("", "end",
                             values=(i, card[0], full_name, gender, card[3], card[4] or "—", card[6]),
                             tags=(card[6],))
        self.lbl_count.configure(text=f"📊 إجمالي النتائج الحالية: {len(self.current_cards)}")

    def show_context_menu(self, event):
        row_id = self.tree.identify_row(event.y)
        if row_id:
            self.tree.selection_set(row_id)
            card_id = self.tree.item(row_id)["values"][1]  # جلب الـ ID الحقيقي
            menu = Menu(self, tearoff=0, font=FONTS["small_bold"])

            # قائمة تغيير الحالات السريعة
            for status in STATUSES:
                icon = STATUS_ICONS.get(status, "🔵")
                menu.add_command(
                    label=f"{icon} تعيين كـ: {status}",
                    command=lambda s=status: self.quick_change_status(card_id, s))

            menu.add_separator()
            menu.add_command(label="✏️ تعديل تفاصيل البطاقة",
                             command=lambda: self.open_edit_card_window(card_id))
            menu.add_separator()
            menu.add_command(label="🗑️ حذف هذه البطاقة نهائيًا",
                             command=lambda: self.quick_delete_card(card_id))
            menu.post(event.x_root, event.y_root)

    def quick_change_status(self, card_id, new_status):
        database.update_card_status(card_id, new_status)
        self.refresh_data()
        self.set_status(f"⚡ تم تحديث حالة البطاقة بنجاح إلى: {new_status}")

    def quick_delete_card(self, card_id):
        if messagebox.askyesno("تأكيد الحذف نهائياً", "⚠️ هل أنت متأكد تماماً من حذف هذه البطاقة من الأرشيف؟ لا يمكن التراجع!"):
            database.delete_card(card_id)
            self.refresh_data()
            self.lbl_details.configure(text="اختر بطاقة من الجدول\nلعرض تفاصيلها وبياناتها هنا.")
            self._clear_detail_buttons()
            self.set_status("🗑️ تم مسح البطاقة المحددة بنجاح من الأرشيف.")

    def delete_selected_card(self):
        sel = self.tree.selection()
        if sel:
            card_id = self.tree.item(sel[0])["values"][1]
            self.quick_delete_card(card_id)

    # ═══════════════════════════════════════════════════════════
    # اللوحة اليمنى الفاخرة (تفاصيل البطاقة + الإحصائيات الدقيقة)
    # ═══════════════════════════════════════════════════════════
    def create_right_panel(self):
        self.right_frame = ctk.CTkFrame(
            self, width=280, corner_radius=15, 
            fg_color=COLORS["bg_panel"], border_width=1, border_color=COLORS["border"]
        )
        self.right_frame.grid(row=1, column=2, sticky="nsew", padx=15, pady=(5, 15))
        self.right_frame.grid_propagate(False)

        # عنوان لوحة التفاصيل
        ctk.CTkLabel(self.right_frame, text="📄 بطاقة البيانات المعروضة",
                     font=FONTS["subtitle"], text_color=COLORS["text_title"]).pack(pady=15)

        # حاوية عرض البيانات المصممة بطريقة Glassmorphism
        self.details_wrapper = ctk.CTkFrame(
            self.right_frame, fg_color=COLORS["bg_card"], corner_radius=12,
            border_width=1, border_color=COLORS["border"]
        )
        self.details_wrapper.pack(fill="both", expand=True, padx=12, pady=5)

        self.lbl_details = ctk.CTkLabel(
            self.details_wrapper,
            text="اختر بطاقة من الجدول\nلعرض تفاصيلها وبياناتها هنا.",
            font=FONTS["body"], justify="right", wraplength=230, text_color=COLORS["text_main"]
        )
        self.lbl_details.pack(pady=15, fill="both", expand=True, padx=10)

        # أزرار الإجراءات للبطاقة المحددة
        self.action_btns_frame = ctk.CTkFrame(self.right_frame, fg_color="transparent")
        self.action_btns_frame.pack(fill="x", padx=12, pady=10)

        self.btn_edit_card = ctk.CTkButton(
            self.action_btns_frame, text="✏️ تعديل البيانات",
            font=FONTS["body_bold"], height=34, corner_radius=8,
            fg_color=COLORS["primary"], hover_color=COLORS["primary_hover"],
            state="disabled",
            command=self.open_edit_card_window
        )
        self.btn_edit_card.pack(side="right", padx=4, fill="x", expand=True)

        self.btn_delete_card = ctk.CTkButton(
            self.action_btns_frame, text="🗑️ حذف",
            font=FONTS["body_bold"], height=34, corner_radius=8,
            fg_color=COLORS["danger"], hover_color=COLORS["danger_hover"],
            state="disabled",
            command=self._delete_card_from_panel
        )
        self.btn_delete_card.pack(side="left", padx=4, fill="x", expand=True)

        # خط فاصل رفيع وجميل
        ctk.CTkFrame(self.right_frame, height=1, fg_color=COLORS["border"]).pack(fill="x", padx=15, pady=8)

        # لوحة الإحصائيات الدقيقة
        ctk.CTkLabel(self.right_frame, text="📊 إحصائيات الأرشيف",
                     font=FONTS["heading"], text_color=COLORS["text_title"]).pack(pady=(0, 5))

        self.stats_container = ctk.CTkFrame(
            self.right_frame, fg_color=COLORS["bg_card"], corner_radius=12,
            border_width=1, border_color=COLORS["border"]
        )
        self.stats_container.pack(fill="x", padx=12, pady=(0, 15))

    def _create_stat_row(self, parent, icon, label, value, color="#ffffff"):
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x", pady=4, padx=10)
        
        ctk.CTkLabel(row, text=f"{icon} {label}", font=FONTS["small_bold"],
                     anchor="e", text_color=COLORS["text_main"]).pack(side="right")
                     
        ctk.CTkLabel(row, text=str(value), font=FONTS["body_bold"],
                     anchor="w", text_color=color, fg_color=COLORS["bg_main"],
                     width=35, height=22, corner_radius=6).pack(side="left")

    def update_statistics_ui(self):
        for w in self.stats_container.winfo_children():
            w.destroy()

        stats = database.get_detailed_statistics()
        self._create_stat_row(self.stats_container, "📦", "إجمالي البطاقات:", stats["total"], COLORS["primary"])
        self._create_stat_row(self.stats_container, "📁", "إجمالي الكلاسات:", stats["classes"], COLORS["secondary"])
        
        # خط فاصل داخل الإحصائيات
        ctk.CTkFrame(self.stats_container, height=1, fg_color=COLORS["border"]).pack(fill="x", pady=4, padx=10)
        
        # الحالات الفردية بألوانها الجميلة
        self._create_stat_row(self.stats_container, "🟢", "بطاقات موجودة:", stats["موجودة"], "#34d399")
        self._create_stat_row(self.stats_container, "⚫", "بطاقات مسحوبة:", stats["مسحوبة"], "#9ca3af")
        self._create_stat_row(self.stats_container, "🔴", "بطاقات ناقصة:", stats["ناقصة"], "#fca5a5")
        self._create_stat_row(self.stats_container, "🟡", "عند الزبون:", stats["عند الزبون"], "#fcd34d")

        # خط فاصل إضافي لإحصائيات الجنس
        ctk.CTkFrame(self.stats_container, height=1, fg_color=COLORS["border"]).pack(fill="x", pady=4, padx=10)
        self._create_stat_row(self.stats_container, "👨", "عدد الرجال:", stats.get("رجال", 0), "#60a5fa")
        self._create_stat_row(self.stats_container, "👩", "عدد النساء:", stats.get("نساء", 0), "#f472b6")

    def _clear_detail_buttons(self):
        self.btn_edit_card.configure(state="disabled")
        self.btn_delete_card.configure(state="disabled")

    def _delete_card_from_panel(self):
        sel = self.tree.selection()
        if sel:
            card_id = self.tree.item(sel[0])["values"][1]
            self.quick_delete_card(card_id)

    # ═══════════════════════════════════════════════════════════
    # الأحداث والتفاعلات النشطة
    # ═══════════════════════════════════════════════════════════
    def on_search(self, event):
        self.load_cards_ui()

    def on_filter_change(self, value):
        self.load_cards_ui()
        self.set_status(f"🔍 تم تغيير الفلترة التلقائية لعرض الحالة: {value}")

    def on_card_select(self, event):
        sel = self.tree.selection()
        if sel:
            card_id = self.tree.item(sel[0])["values"][1]
            for c in self.current_cards:
                if c[0] == card_id:
                    status_icon = STATUS_ICONS.get(c[6], "🔵")
                    
                    full_name = f"{c[1]} {c[2]}".strip()
                    gender_val = c[10] if len(c) > 10 else "رجال"
                    gender_icon = "👨" if gender_val == "رجال" else "👩"
                    
                    # صياغة محتوى التفاصيل الفخم جداً باللغة العربية
                    details_text = (
                        f"👤 الاسم واللقب:\n   {full_name}\n\n"
                        f"{gender_icon} الجنس:\n   {gender_val}\n\n"
                        f"🎂 تاريخ الميلاد:\n   {c[3] or '—'}\n\n"
                        f"📁 كلاس الملف:\n   {c[4] or 'بدون تصنيف'}\n\n"
                        f"{status_icon} حالة البطاقة حالياً:\n   {c[6]}\n\n"
                        f"📝 ملاحظات وتنبيهات:\n   {c[5] or 'لا توجد ملاحظات مسجلة'}\n\n"
                        f"📅 تاريخ الإدخال الأول:\n   {c[7][:16]}\n"
                        f"🔄 تاريخ التحديث الأخير:\n   {c[8][:16]}"
                    )
                    self.lbl_details.configure(text=details_text, justify="right")
                    self.btn_edit_card.configure(state="normal")
                    self.btn_delete_card.configure(state="normal")
                    break

    # ═══════════════════════════════════════════════════════════
    # تحميل وتصفية ومعالجة البيانات
    # ═══════════════════════════════════════════════════════════
    def load_cards_ui(self):
        query = self.search_entry.get()
        status_val = self.status_filter_var.get()
        status_filter = None if status_val == "كل الحالات" else status_val
        
        gender_val = self.gender_filter_var.get()
        gender_filter = None if gender_val == "كل الأجناس" else gender_val

        self.current_cards = database.search_cards(
            query=query,
            class_id=self.selected_class_id,
            status_filter=status_filter,
            gender_filter=gender_filter
        )
        self._populate_tree()

    def refresh_data(self):
        self.load_classes_ui()
        self.load_cards_ui()
        self.update_statistics_ui()
        self.update_network_status_ui()

    # ═══════════════════════════════════════════════════════════
    # نافذة إضافة كلاس جديد
    # ═══════════════════════════════════════════════════════════
    def open_add_class_window(self):
        dialog = ctk.CTkToplevel(self)
        dialog.title("إضافة كلاس جديد")
        dialog.geometry("380x550")
        dialog.attributes("-topmost", True)
        dialog.resizable(False, False)
        dialog.configure(fg_color=COLORS["bg_panel"])

        ctk.CTkLabel(dialog, text="📁 إضافة تصنيف كلاس جديد", font=FONTS["heading"], text_color=COLORS["primary"]).pack(pady=15)

        ctk.CTkLabel(dialog, text="اسم التصنيف الكلاس:", font=FONTS["body"], text_color=COLORS["text_main"]).pack(pady=(5, 0))
        entry_name = ctk.CTkEntry(dialog, justify="right", width=260, fg_color=COLORS["bg_main"], border_color=COLORS["border"])
        entry_name.pack(pady=5)
        entry_name.focus()

        # إضافة حقل تصنيف جنس الكلاس
        ctk.CTkLabel(dialog, text="تصنيف جنس الكلاس:", font=FONTS["body_bold"], text_color=COLORS["text_main"]).pack(pady=(10, 0))
        combo_gender = ctk.CTkComboBox(
            dialog, values=["عام", "رجال", "نساء"], justify="right", width=260,
            fg_color=COLORS["bg_main"], border_color=COLORS["border"],
            button_color=COLORS["primary"], button_hover_color=COLORS["primary_hover"],
            dropdown_fg_color=COLORS["bg_card"], dropdown_hover_color=COLORS["primary"]
        )
        combo_gender.set("عام")
        combo_gender.pack(pady=5)

        # إدخال اللون الخفي/التلقائي
        entry_color = ctk.CTkEntry(dialog, justify="right", width=260, fg_color=COLORS["bg_main"], border_color=COLORS["border"])
        entry_color.insert(0, "#10b981") # اللون الافتراضي (أخضر Chifa زمردي)
        
        # شبكة الألوان الجاهزة (Preset Colors Grid)
        ctk.CTkLabel(dialog, text="اختر لوناً للتصنيف:", font=FONTS["body_bold"], text_color=COLORS["text_main"]).pack(pady=(10, 2))
        colors_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        colors_frame.pack(pady=5)

        def select_preset_color(c):
            entry_color.delete(0, 'end')
            entry_color.insert(0, c)
            color_preview.configure(fg_color=c)

        for idx, c in enumerate(PRESET_COLORS):
            row = idx // 4
            col = idx % 4
            btn = ctk.CTkButton(
                colors_frame, text="", width=32, height=32, corner_radius=16,
                fg_color=c, hover_color=c, border_width=1, border_color="#ffffff",
                command=lambda val=c: select_preset_color(val)
            )
            btn.grid(row=row, column=col, padx=8, pady=4)

        # زر اختيار لون مخصص بالكامل
        def pick_custom_color():
            chosen = colorchooser.askcolor(title="اختر لوناً مخصصاً", initialcolor=entry_color.get())
            if chosen and chosen[1]:
                select_preset_color(chosen[1])

        ctk.CTkButton(
            dialog, text="🎨 اختر لوناً مخصصاً بالكامل...", font=FONTS["small_bold"],
            fg_color=COLORS["bg_card"], hover_color=COLORS["border_highlight"],
            text_color=COLORS["primary"], border_width=1, border_color=COLORS["border"],
            height=30, command=pick_custom_color
        ).pack(pady=5)

        # معاينة اللون مباشرة
        color_preview = ctk.CTkFrame(dialog, width=260, height=25, corner_radius=6, fg_color="#10b981")
        color_preview.pack(pady=8)

        def save():
            name = entry_name.get().strip()
            color = entry_color.get().strip()
            gender = combo_gender.get()
            if name:
                database.add_class(name, color, gender)
                self.refresh_data()
                self.set_status(f"📁 تم حفظ وإدراج الكلاس «{name}» بنجاح.")
                dialog.destroy()
            else:
                messagebox.showwarning("تنبيه هام", "يرجى كتابة اسم التصنيف لإنشاء الكلاس!")

        ctk.CTkButton(
            dialog, text="💾 حفظ وإضافة", font=FONTS["body_bold"],
            fg_color=COLORS["primary"], hover_color=COLORS["primary_hover"],
            command=save, width=180, height=36, corner_radius=8
        ).pack(pady=15)

    # ═══════════════════════════════════════════════════════════
    # نافذة إضافة بطاقة شفاء جديدة
    # ═══════════════════════════════════════════════════════════
    def open_add_card_window(self):
        classes = database.get_classes()
        if not classes:
            messagebox.showwarning("خطأ في التهيئة", "⚠️ يجب عليك إنشاء كلاس (تصنيف ملفات) واحد على الأقل قبل إضافة أي بطاقة!")
            return

        dialog = ctk.CTkToplevel(self)
        dialog.title("إضافة بطاقة شفاء جديدة")
        dialog.geometry("440x680")
        dialog.attributes("-topmost", True)
        dialog.resizable(False, False)
        dialog.configure(fg_color=COLORS["bg_panel"])

        ctk.CTkLabel(dialog, text="✨ تسجيل بطاقة شفاء جديدة", font=FONTS["heading"], text_color=COLORS["primary"]).pack(pady=15)

        fields_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        fields_frame.pack(fill="x", padx=30)

        # حقل الاسم واللقب المدمج
        ctk.CTkLabel(fields_frame, text=":الاسم واللقب الكامل", font=FONTS["small_bold"], text_color=COLORS["text_main"]).pack(anchor="e")
        entry_name = ctk.CTkEntry(fields_frame, justify="right", width=340, fg_color=COLORS["bg_main"], border_color=COLORS["border"])
        entry_name.pack(pady=4)
        entry_name.focus()

        # حقل تاريخ الميلاد
        ctk.CTkLabel(fields_frame, text=":تاريخ الميلاد", font=FONTS["small_bold"], text_color=COLORS["text_main"]).pack(anchor="e", pady=(6, 0))
        entry_birth = ctk.CTkEntry(fields_frame, justify="right", width=340, placeholder_text="YYYY-MM-DD", fg_color=COLORS["bg_main"], border_color=COLORS["border"])
        entry_birth.pack(pady=4)

        # حقل الجنس
        ctk.CTkLabel(fields_frame, text=":الجنس", font=FONTS["small_bold"], text_color=COLORS["text_main"]).pack(anchor="e", pady=(6, 0))
        combo_gender = ctk.CTkComboBox(
            fields_frame, values=["رجال", "نساء"], justify="right", width=340,
            fg_color=COLORS["bg_main"], border_color=COLORS["border"],
            button_color=COLORS["primary"], button_hover_color=COLORS["primary_hover"],
            dropdown_fg_color=COLORS["bg_card"], dropdown_hover_color=COLORS["primary"],
            command=lambda e: filter_classes()
        )
        combo_gender.pack(pady=4)

        # حقل تصنيف الكلاس
        ctk.CTkLabel(fields_frame, text=":التصنيف أو الكلاس", font=FONTS["small_bold"], text_color=COLORS["text_main"]).pack(anchor="e", pady=(6, 0))
        class_dict = {c[1]: c[0] for c in classes}
        
        # حقل البحث السريع لتسهيل اختيار الكلاس
        entry_class_search = ctk.CTkEntry(
            fields_frame, justify="right", width=340,
            placeholder_text="🔍 ابحث عن كلاس لتصفيته...",
            fg_color=COLORS["bg_main"], border_color=COLORS["border"]
        )
        entry_class_search.pack(pady=4)

        combo_class = ctk.CTkComboBox(
            fields_frame, values=[c[1] for c in classes], justify="right", width=340,
            fg_color=COLORS["bg_main"], border_color=COLORS["border"],
            button_color=COLORS["primary"], button_hover_color=COLORS["primary_hover"],
            dropdown_fg_color=COLORS["bg_card"], dropdown_hover_color=COLORS["primary"]
        )
        combo_class.pack(pady=4)

        def filter_classes(event=None):
            search_val = entry_class_search.get().strip()
            from database import normalize_arabic
            norm_search = normalize_arabic(search_val)
            
            card_gender = combo_gender.get()
            
            filtered = []
            for c in classes:
                cls_name = c[1]
                cls_gender = c[4] if len(c) > 4 else "عام"
                
                # تصفية حسب الجنس والبحث النصي
                if (cls_gender == "عام" or cls_gender == card_gender) and (not norm_search or norm_search in normalize_arabic(cls_name)):
                    filtered.append(cls_name)
                    
            combo_class.configure(values=filtered if filtered else ["لا توجد نتائج"])
            if filtered:
                if combo_class.get() not in filtered:
                    combo_class.set(filtered[0])
            else:
                combo_class.set("لا توجد نتائج")

        entry_class_search.bind("<KeyRelease>", filter_classes)
        
        # تشغيل الفلترة المبدئية بناء على الجنس الافتراضي
        filter_classes()

        # حقل حالة الملف
        ctk.CTkLabel(fields_frame, text=":حالة البطاقة الفورية", font=FONTS["small_bold"], text_color=COLORS["text_main"]).pack(anchor="e", pady=(6, 0))
        combo_status = ctk.CTkComboBox(
            fields_frame, values=STATUSES, justify="right", width=340,
            fg_color=COLORS["bg_main"], border_color=COLORS["border"],
            button_color=COLORS["primary"], button_hover_color=COLORS["primary_hover"],
            dropdown_fg_color=COLORS["bg_card"], dropdown_hover_color=COLORS["primary"]
        )
        combo_status.pack(pady=4)

        # حقل ملاحظات
        ctk.CTkLabel(fields_frame, text=":ملاحظات (مثل رقم العلبة أو الرف)", font=FONTS["small_bold"], text_color=COLORS["text_main"]).pack(anchor="e", pady=(6, 0))
        entry_notes = ctk.CTkEntry(fields_frame, justify="right", width=340, fg_color=COLORS["bg_main"], border_color=COLORS["border"])
        entry_notes.pack(pady=4)

        def save_card(continuous=False):
            name_val = entry_name.get().strip()
            if not name_val:
                messagebox.showwarning("تنبيه هام", "⚠️ يرجى تعبئة حقل الاسم واللقب أولاً لحفظ البيانات!")
                return
            class_name = combo_class.get()
            if class_name not in class_dict:
                messagebox.showwarning("تنبيه هام", "⚠️ يرجى اختيار تصنيف صالح وموجود!")
                return

            database.add_card(
                name_val, entry_birth.get().strip(),
                class_dict[class_name], entry_notes.get().strip(), combo_status.get(),
                combo_gender.get()
            )
            self.refresh_data()
            self.set_status(f"✨ تم تسجيل بطاقة الشفاء للزبون «{name_val}» بنجاح.")

            if continuous:
                entry_name.delete(0, 'end')
                entry_birth.delete(0, 'end')
                entry_notes.delete(0, 'end')
                entry_class_search.delete(0, 'end')
                combo_gender.set("رجال")
                filter_classes()
                entry_name.focus()
            else:
                dialog.destroy()

        btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_frame.pack(pady=20)
        
        ctk.CTkButton(
            btn_frame, text="💾 حفظ وإغلاق", font=FONTS["body_bold"],
            fg_color=COLORS["primary"], hover_color=COLORS["primary_hover"],
            command=lambda: save_card(False), width=150, height=36, corner_radius=8
        ).pack(side="left", padx=8)
        
        ctk.CTkButton(
            btn_frame, text="🔁 حفظ وإضافة أخرى", font=FONTS["body_bold"],
            fg_color=COLORS["secondary"], hover_color=COLORS["secondary_hover"],
            command=lambda: save_card(True), width=150, height=36, corner_radius=8
        ).pack(side="right", padx=8)

    # ═══════════════════════════════════════════════════════════
    # نافذة تعديل بيانات بطاقة الشفاء
    # ═══════════════════════════════════════════════════════════
    def open_edit_card_window(self, card_id=None):
        if card_id is None:
            sel = self.tree.selection()
            if not sel:
                return
            card_id = self.tree.item(sel[0])["values"][1]

        card = database.get_card_by_id(card_id)
        if not card:
            messagebox.showerror("خطأ", "عذرًا، لم يتم العثور على البطاقة المطلوبة.")
            return

        classes = database.get_classes()
        if not classes:
            messagebox.showwarning("تنبيه", "لا توجد أي تصنيفات مضافة حتى الآن!")
            return

        dialog = ctk.CTkToplevel(self)
        dialog.title("✏️ تعديل بيانات البطاقة")
        dialog.geometry("440x680")
        dialog.attributes("-topmost", True)
        dialog.resizable(False, False)
        dialog.configure(fg_color=COLORS["bg_panel"])

        ctk.CTkLabel(dialog, text=f"✏️ تعديل بطاقة الشفاء رقم #{card[0]}", font=FONTS["heading"], text_color=COLORS["primary"]).pack(pady=15)

        fields_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        fields_frame.pack(fill="x", padx=30)

        # حقل الاسم واللقب المدمج
        ctk.CTkLabel(fields_frame, text=":الاسم واللقب", font=FONTS["small_bold"], text_color=COLORS["text_main"]).pack(anchor="e")
        entry_name = ctk.CTkEntry(fields_frame, justify="right", width=340, fg_color=COLORS["bg_main"], border_color=COLORS["border"])
        full_name = f"{card[1]} {card[2]}".strip()
        entry_name.insert(0, full_name)
        entry_name.pack(pady=4)
        entry_name.focus()

        # تاريخ الميلاد
        ctk.CTkLabel(fields_frame, text=":تاريخ الميلاد", font=FONTS["small_bold"], text_color=COLORS["text_main"]).pack(anchor="e", pady=(6, 0))
        entry_birth = ctk.CTkEntry(fields_frame, justify="right", width=340, fg_color=COLORS["bg_main"], border_color=COLORS["border"])
        entry_birth.insert(0, card[3] or "")
        entry_birth.pack(pady=4)

        # الجنس
        ctk.CTkLabel(fields_frame, text=":الجنس", font=FONTS["small_bold"], text_color=COLORS["text_main"]).pack(anchor="e", pady=(6, 0))
        combo_gender = ctk.CTkComboBox(
            fields_frame, values=["رجال", "نساء"], justify="right", width=340,
            fg_color=COLORS["bg_main"], border_color=COLORS["border"],
            button_color=COLORS["primary"], button_hover_color=COLORS["primary_hover"],
            dropdown_fg_color=COLORS["bg_card"], dropdown_hover_color=COLORS["primary"],
            command=lambda e: filter_classes_edit()
        )
        current_gender = card[10] if len(card) > 10 else "رجال"
        combo_gender.set(current_gender)
        combo_gender.pack(pady=4)

        # تصنيف الكلاس
        ctk.CTkLabel(fields_frame, text=":التصنيف أو الكلاس", font=FONTS["small_bold"], text_color=COLORS["text_main"]).pack(anchor="e", pady=(6, 0))
        class_dict = {c[1]: c[0] for c in classes}
        
        # حقل البحث السريع لتسهيل اختيار الكلاس
        entry_class_search = ctk.CTkEntry(
            fields_frame, justify="right", width=340,
            placeholder_text="🔍 ابحث عن كلاس لتصفيته...",
            fg_color=COLORS["bg_main"], border_color=COLORS["border"]
        )
        entry_class_search.pack(pady=4)

        combo_class = ctk.CTkComboBox(
            fields_frame, values=[c[1] for c in classes], justify="right", width=340,
            fg_color=COLORS["bg_main"], border_color=COLORS["border"],
            button_color=COLORS["primary"], button_hover_color=COLORS["primary_hover"],
            dropdown_fg_color=COLORS["bg_card"], dropdown_hover_color=COLORS["primary"]
        )
        current_class_name = card[4] or ""
        combo_class.pack(pady=4)

        def filter_classes_edit(event=None):
            search_val = entry_class_search.get().strip()
            from database import normalize_arabic
            norm_search = normalize_arabic(search_val)
            
            card_gender = combo_gender.get()
            
            filtered = []
            for c in classes:
                cls_name = c[1]
                cls_gender = c[4] if len(c) > 4 else "عام"
                
                if (cls_gender == "عام" or cls_gender == card_gender) and (not norm_search or norm_search in normalize_arabic(cls_name)):
                    filtered.append(cls_name)
                    
            combo_class.configure(values=filtered if filtered else ["لا توجد نتائج"])
            if filtered:
                if combo_class.get() not in filtered:
                    combo_class.set(filtered[0])
            else:
                combo_class.set("لا توجد نتائج")

        entry_class_search.bind("<KeyRelease>", filter_classes_edit)
        
        # تشغيل الفلترة المبدئية وتعيين الكلاس الحالي بعد الفلترة
        filter_classes_edit()
        if current_class_name in [c[1] for c in classes]:
            combo_class.set(current_class_name)

        # حالة الملف
        ctk.CTkLabel(fields_frame, text=":حالة الملف الحالية", font=FONTS["small_bold"], text_color=COLORS["text_main"]).pack(anchor="e", pady=(6, 0))
        combo_status = ctk.CTkComboBox(
            fields_frame, values=STATUSES, justify="right", width=340,
            fg_color=COLORS["bg_main"], border_color=COLORS["border"],
            button_color=COLORS["primary"], button_hover_color=COLORS["primary_hover"],
            dropdown_fg_color=COLORS["bg_card"], dropdown_hover_color=COLORS["primary"]
        )
        combo_status.set(card[6] or "موجودة")
        combo_status.pack(pady=4)

        # ملاحظات
        ctk.CTkLabel(fields_frame, text=":ملاحظات الأرشيف والعلبة", font=FONTS["small_bold"], text_color=COLORS["text_main"]).pack(anchor="e", pady=(6, 0))
        entry_notes = ctk.CTkEntry(fields_frame, justify="right", width=340, fg_color=COLORS["bg_main"], border_color=COLORS["border"])
        entry_notes.insert(0, card[5] or "")
        entry_notes.pack(pady=4)

        def save_edit():
            name_val = entry_name.get().strip()
            if not name_val:
                messagebox.showwarning("تنبيه هام", "⚠️ يرجى كتابة الاسم واللقب لتتم عملية التعديل بنجاح!")
                return
            class_name = combo_class.get()
            if class_name not in class_dict:
                messagebox.showwarning("تنبيه هام", "⚠️ يرجى اختيار تصنيف صحيح ومسجل!")
                return

            database.update_card(
                card_id, name_val, entry_birth.get().strip(),
                class_dict[class_name], entry_notes.get().strip(), combo_status.get(),
                combo_gender.get()
            )
            self.refresh_data()
            self.set_status(f"✏️ تم تعديل وحفظ بيانات الزبون «{name_val}» بنجاح.")
            dialog.destroy()

        ctk.CTkButton(
            dialog, text="💾 حفظ وتطبيق التعديل", font=FONTS["body_bold"],
            fg_color=COLORS["primary"], hover_color=COLORS["primary_hover"],
            command=save_edit, width=220, height=38, corner_radius=10
        ).pack(pady=22)

    # ═══════════════════════════════════════════════════════════
    # النسخ الاحتياطي اليدوي وتصدير الأرشيف
    # ═══════════════════════════════════════════════════════════
    def manual_backup(self):
        success, result = database.backup_database()
        if success:
            self.set_status(f"💾 تم إنشاء نسخة احتياطية آمنة للأرشيف في المجلد: {result}")
            messagebox.showinfo("النسخ الاحتياطي", f"تم حماية ونسخ قاعدة البيانات للأرشيف بنجاح.\n\n📍 المسار: {result}")
        else:
            messagebox.showerror("خطأ", f"عذرًا، فشل إنشاء النسخة الاحتياطية:\n{result}")

    def export_csv(self):
        filepath = filedialog.asksaveasfilename(
            title="تصدير الأرشيف بالكامل",
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv")],
            initialfile=f"chifa_archive_{__import__('datetime').datetime.now().strftime('%Y%m%d')}.csv"
        )
        if filepath:
            success, msg = database.export_to_csv(filepath)
            if success:
                self.set_status(f"📤 تم تصدير الأرشيف بنجاح: {msg}")
                messagebox.showinfo("تصدير الأرشيف", f"✨ تم تصدير كافة بطاقات الشفاء كملف إكسل/CSV بنجاح.\n\n📍 الملف: {filepath}")
            else:
                messagebox.showerror("خطأ", f"عذرًا، حدث خطأ أثناء التصدير:\n{msg}")

    # ═══════════════════════════════════════════════════════════
    # إعدادات المشاركة والشبكة المحلية (Local Network Settings)
    # ═══════════════════════════════════════════════════════════
    def open_network_window(self):
        dialog = ctk.CTkToplevel(self)
        dialog.title("🌐 إعدادات مشاركة الشبكة المحلية")
        dialog.geometry("460x600")
        dialog.attributes("-topmost", True)
        dialog.resizable(False, False)
        dialog.configure(fg_color=COLORS["bg_panel"])

        ctk.CTkLabel(dialog, text="🌐 مشاركة البيانات في الشبكة المحلية", font=FONTS["heading"], text_color=COLORS["primary"]).pack(pady=15)

        # تحميل الإعدادات الحالية
        current_cfg = database.load_network_config()
        current_mode = current_cfg.get("mode", "local")
        current_ip = current_cfg.get("server_ip", "127.0.0.1")
        current_port = current_cfg.get("server_port", 8000)

        # إطار اختيار وضع الشبكة
        mode_frame = ctk.CTkFrame(dialog, fg_color=COLORS["bg_card"], corner_radius=12, border_width=1, border_color=COLORS["border"])
        mode_frame.pack(fill="x", padx=30, pady=10)

        ctk.CTkLabel(mode_frame, text="اختر وضع تشغيل الجهاز:", font=FONTS["body_bold"], text_color=COLORS["text_title"]).pack(anchor="e", padx=15, pady=(10, 5))

        mode_var = ctk.StringVar(value=current_mode)

        # حاويات الإدخال الديناميكية
        dynamic_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        dynamic_frame.pack(fill="both", expand=True, padx=30, pady=10)

        def on_mode_change():
            # تفريغ الإطار الديناميكي وإعادة بنائه حسب الوضع المختار
            for widget in dynamic_frame.winfo_children():
                widget.destroy()

            selected = mode_var.get()

            if selected == "local":
                # وضع جهاز مستقل
                info_text = (
                    "💻 الوضع المحلي (جهاز منفرد):\n\n"
                    "• يعمل البرنامج بشكل مستقل تماماً على هذا الجهاز.\n"
                    "• تُحفظ وتُقرأ البيانات من قاعدة البيانات المحلية الحالية.\n"
                    "• لا يشارك هذا الجهاز بياناته مع أي أجهزة أخرى."
                )
                lbl_info = ctk.CTkLabel(dynamic_frame, text=info_text, font=FONTS["body"], justify="right", text_color=COLORS["text_main"], wraplength=360)
                lbl_info.pack(pady=20, fill="both", expand=True)

            elif selected == "server":
                # وضع خادم رئيسي
                local_ip = database.get_local_ip()
                info_text = (
                    "📡 وضع خادم البيانات الرئيسي (Server Mode):\n\n"
                    "• يجعل هذا الجهاز هو المركز الأساسي لقاعدة البيانات.\n"
                    "• يجب تشغيل البرنامج على هذا الجهاز أولاً لتتمكن بقية الأجهزة من الاتصال به.\n"
                    "• يرجى تزويد الأجهزة الفرعية بعنوان IP التالي الخاص بهذا الجهاز:"
                )
                ctk.CTkLabel(dynamic_frame, text=info_text, font=FONTS["body"], justify="right", text_color=COLORS["text_main"], wraplength=360).pack(pady=(10, 5))

                # صندوق عرض الـ IP الأنيق والقابل للنسخ
                ip_frame = ctk.CTkFrame(dynamic_frame, fg_color=COLORS["bg_main"], corner_radius=8, border_width=1, border_color=COLORS["primary"])
                ip_frame.pack(fill="x", pady=10, padx=20)

                ip_entry = ctk.CTkEntry(ip_frame, justify="center", font=(FONT_FAMILY, 15, "bold"), text_color=COLORS["primary"], fg_color="transparent", border_width=0, width=180)
                ip_entry.insert(0, local_ip)
                ip_entry.configure(state="readonly")
                ip_entry.pack(side="right", padx=10, pady=8, expand=True, fill="x")

                def copy_ip():
                    dialog.clipboard_clear()
                    dialog.clipboard_append(local_ip)
                    self.set_status("📋 تم نسخ عنوان IP الخادم إلى الحافظة بنجاح.")
                    messagebox.showinfo("نسخ العنوان", "تم نسخ عنوان IP بنجاح! يمكنك إدخاله الآن في الأجهزة الفرعية.")

                btn_copy = ctk.CTkButton(ip_frame, text="📋 نسخ", font=FONTS["small_bold"], width=60, height=28, fg_color=COLORS["primary"], hover_color=COLORS["primary_hover"], command=copy_ip)
                btn_copy.pack(side="left", padx=10)

                ctk.CTkLabel(dynamic_frame, text="⚠️ المنفذ الافتراضي للاتصال هو: 8000", font=FONTS["small"], text_color=COLORS["text_muted"]).pack(pady=5)

            elif selected == "client":
                # وضع جهاز فرعي عميل
                ctk.CTkLabel(dynamic_frame, text="🔌 وضع جهاز فرعي متصل (Client Mode):\n\nيتصل هذا الجهاز بالجهاز الرئيسي لقراءة وتعديل البيانات بالكامل بالزمن الحقيقي.", font=FONTS["small_bold"], justify="right", text_color=COLORS["text_main"], wraplength=360).pack(pady=(5, 10))

                # حقل إدخال IP الخادم
                ctk.CTkLabel(dynamic_frame, text="عنوان IP الخاص بالجهاز الرئيسي:", font=FONTS["body"], text_color=COLORS["text_main"]).pack(anchor="e", pady=(5, 2))
                ip_input = ctk.CTkEntry(dynamic_frame, justify="center", font=(FONT_FAMILY, 13, "bold"), fg_color=COLORS["bg_main"], border_color=COLORS["border"], width=300)
                ip_input.insert(0, current_ip if current_ip != "127.0.0.1" else "")
                ip_input.configure(placeholder_text="مثال: 192.168.1.15")
                ip_input.pack(pady=4)

                # حقل إدخال منفذ الخادم
                ctk.CTkLabel(dynamic_frame, text="منفذ الاتصال (افتراضي 8000):", font=FONTS["body"], text_color=COLORS["text_main"]).pack(anchor="e", pady=(8, 2))
                port_input = ctk.CTkEntry(dynamic_frame, justify="center", font=(FONT_FAMILY, 12), fg_color=COLORS["bg_main"], border_color=COLORS["border"], width=300)
                port_input.insert(0, str(current_port))
                port_input.pack(pady=4)

                # زر اختبار الاتصال بالشبكة
                def test_connection():
                    target_ip = ip_input.get().strip()
                    target_port = port_input.get().strip()

                    if not target_ip:
                        messagebox.showwarning("تنبيه", "يرجى كتابة عنوان IP الجهاز الرئيسي أولاً!")
                        return

                    btn_test.configure(text="⚡ جاري الفحص...", state="disabled")
                    dialog.update()

                    try:
                        import xmlrpc.client
                        # اختبار الاتصال باستخدام مهلة قصيرة جداً (3 ثوانٍ) لمنع تعليق النافذة
                        test_url = f"http://{target_ip}:{target_port}/"
                        proxy = xmlrpc.client.ServerProxy(test_url, allow_none=True, timeout=3)
                        
                        # نداء دالة ping
                        if proxy.ping():
                            messagebox.showinfo("نجاح الاتصال", "🟢 نجح الاتصال بالشبكة!\n\nتم العثور على الجهاز الرئيسي وهو يعمل وجاهز للربط الفوري.")
                        else:
                            raise Exception("استجابة غير صالحة")
                    except Exception as e:
                        messagebox.showerror("فشل الاتصال", f"🔴 تعذر الاتصال بالجهاز الرئيسي!\n\nتأكد من:\n1. أن البرنامج مفتوح على الجهاز الرئيسي.\n2. أن وضع الجهاز الرئيسي (Server) مفعل هناك.\n3. صحة عنوان IP وكتابته بشكل سليم.\n4. أن كلا الجهازين متصلان بنفس شبكة Wi-Fi أو الكابل.")
                    finally:
                        btn_test.configure(text="⚡ اختبار الاتصال بالشبكة", state="normal")

                btn_test = ctk.CTkButton(
                    dynamic_frame, text="⚡ اختبار الاتصال بالشبكة", font=FONTS["body_bold"],
                    fg_color=COLORS["secondary"], hover_color=COLORS["secondary_hover"],
                    height=32, corner_radius=8, command=test_connection
                )
                btn_test.pack(pady=15)

        # إضافة الراديو بوتنز بطريقة عصرية
        r_local = ctk.CTkRadioButton(mode_frame, text="جهاز مستقل (محلي)", font=FONTS["body_bold"], variable=mode_var, value="local", text_color=COLORS["text_main"], fg_color=COLORS["primary"], hover_color=COLORS["primary_hover"], command=on_mode_change)
        r_local.pack(anchor="e", padx=25, pady=6)

        r_server = ctk.CTkRadioButton(mode_frame, text="الجهاز الرئيسي (خادم - Server)", font=FONTS["body_bold"], variable=mode_var, value="server", text_color=COLORS["text_main"], fg_color=COLORS["primary"], hover_color=COLORS["primary_hover"], command=on_mode_change)
        r_server.pack(anchor="e", padx=25, pady=6)

        r_client = ctk.CTkRadioButton(mode_frame, text="الجهاز الفرعي (عميل - Client)", font=FONTS["body_bold"], variable=mode_var, value="client", text_color=COLORS["text_main"], fg_color=COLORS["primary"], hover_color=COLORS["primary_hover"], command=on_mode_change)
        r_client.pack(anchor="e", padx=25, pady=8)

        # تشغيل التحديث الأولي للشاشات
        on_mode_change()

        # زر الحفظ والتطبيق النهائي
        def save_and_apply():
            selected_mode = mode_var.get()
            target_ip = "127.0.0.1"
            target_port = 8000

            if selected_mode == "client":
                # العثور على المدخلات من الإطار الديناميكي
                inputs = [w for w in dynamic_frame.winfo_children() if isinstance(w, ctk.CTkEntry)]
                if len(inputs) >= 2:
                    target_ip = inputs[0].get().strip()
                    target_port = inputs[1].get().strip()
                
                if not target_ip:
                    messagebox.showwarning("تنبيه هام", "يرجى إدخال عنوان IP الجهاز الرئيسي لحفظ الوضع!")
                    return
                
                try:
                    target_port = int(target_port)
                except ValueError:
                    messagebox.showwarning("تنبيه هام", "المنفذ يجب أن يكون رقماً صحيحاً (مثل 8000)!")
                    return

            # حفظ الإعدادات في JSON
            database.save_network_config(selected_mode, target_ip, target_port)
            self.set_status("💾 تم حفظ وتحديث إعدادات الشبكة بنجاح.")
            
            # سؤال المستخدم حول إعادة تشغيل البرنامج فوراً لتطبيق التغييرات
            if messagebox.askyesno("تطبيق الإعدادات", "تم حفظ إعدادات الشبكة بنجاح!\n\nهل ترغب في إغلاق البرنامج الآن لتطبيق الإعدادات الجديدة عند تشغيله مرة أخرى؟"):
                self.destroy()
            else:
                dialog.destroy()

        ctk.CTkButton(
            dialog, text="💾 حفظ وتطبيق الإعدادات", font=FONTS["body_bold"],
            fg_color=COLORS["primary"], hover_color=COLORS["primary_hover"],
            height=38, corner_radius=10, width=200, command=save_and_apply
        ).pack(pady=20)


# ═══════════════════════════════════════════════════════════════
# تشغيل التطبيق بنمط الواجهات الحديثة
# ═══════════════════════════════════════════════════════════════
if __name__ == "__main__":
    app = ChifaApp()
    app.mainloop()
