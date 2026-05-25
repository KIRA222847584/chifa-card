"""
Chifa Indexer Pro — أداة إنشاء اختصار سطح المكتب تلقائياً
يعمل على جميع أنظمة Windows دون الحاجة لتثبيت أي مكتبات خارجية!
"""

import os
import sys
import subprocess

def create_desktop_shortcut():
    # الحصول على مسارات المجلدات الحالية ومجلد سطح المكتب
    current_dir = os.path.dirname(os.path.abspath(__file__))
    
    # 1. إنشاء ملف تشغيل سريع (batch file)
    bat_path = os.path.join(current_dir, "Chifa_Indexer.bat")
    with open(bat_path, "w", encoding="utf-8") as bat_file:
        bat_file.write(f'@echo off\n')
        bat_file.write(f'cd /d "{current_dir}"\n')
        bat_file.write(f'start "" "{sys.executable}" main.py\n')
    
    print(f"Created launch helper: {bat_path}")

    # 2. إنشاء الاختصار الفعلي على سطح المكتب باستخدام PowerShell
    desktop = os.path.join(os.environ['USERPROFILE'], 'Desktop')
    shortcut_path = os.path.join(desktop, "Khlifi Chifa.lnk")
    icon_path = os.path.join(current_dir, "chifa_icon.ico")
    
    # صياغة أمر PowerShell لإنشاء الاختصار
    powershell_cmd = (
        f'$WshShell = New-Object -ComObject WScript.Shell; '
        f'$Shortcut = $WshShell.CreateShortcut("{shortcut_path}"); '
        f'$Shortcut.TargetPath = "{bat_path}"; '
        f'$Shortcut.WorkingDirectory = "{current_dir}"; '
        f'$Shortcut.IconLocation = "{icon_path}"; '
        f'$Shortcut.Description = "Khlifi Chifa — برنامج فهرسة وإدارة بطاقات الشفاء للصيدلية"; '
        f'$Shortcut.Save()'
    )
    
    try:
        # تشغيل الأمر عبر PowerShell بصمت
        subprocess.run(
            ["powershell", "-Command", powershell_cmd],
            capture_output=True,
            check=True
        )
        print("==================================================")
        print("✨ تم إنشاء اختصار التطبيق على سطح المكتب بنجاح! ✨")
        print("==================================================")
        print(f"اسم الاختصار: Khlifi Chifa")
        print(f"الموقع: سطح المكتب (Desktop)")
        print(f"الأيقونة المخصصة: {icon_path}")
        print("==================================================")
    except Exception as e:
        print(f"عذرًا، حدث خطأ أثناء إنشاء الاختصار: {e}")
        print("لكن تم إنشاء ملف التشغيل المباشر 'Chifa_Indexer.bat' في المجلد الرئيسي بنجاح.")

if __name__ == "__main__":
    create_desktop_shortcut()
    input("\nاضغط على زر Enter للإغلاق...")
