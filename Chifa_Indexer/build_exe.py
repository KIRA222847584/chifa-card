"""
Chifa Indexer Pro — أداة التجميع والتحويل التلقائي لملف تنفيذي مستقل (.exe)
يقوم بتثبيت المتطلبات وتحويل البرنامج بالكامل لملف واحد محمي بالأيقونة الرسمية
"""

import sys
import os
import subprocess
import shutil

def build_executable():
    current_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(current_dir)
    
    print("==================================================")
    print("🏥 جاري البدء في تجميع تطبيق خليفي شفا (Khlifi Chifa) 🏥")
    print("==================================================")
    
    # 1. التأكد من تثبيت PyInstaller
    try:
        import PyInstaller
        print("✅ PyInstaller مثبت بالفعل.")
    except ImportError:
        print("⏳ PyInstaller غير مثبت. جاري التثبيت الآن...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
        print("✅ تم تثبيت PyInstaller بنجاح.")

    # 2. التأكد من تثبيت CustomTkinter
    try:
        import customtkinter
        print("✅ customtkinter مثبت بالفعل.")
    except ImportError:
        print("⏳ customtkinter غير مثبت. جاري التثبيت...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "customtkinter"])
        print("✅ تم تثبيت customtkinter بنجاح.")

    # 3. تشغيل عملية التجميع
    print("\n⏳ جاري تجميع التطبيق وتحويله لملف تنفيذي واحد (قد يستغرق ذلك دقيقة)...")
    
    # صياغة أمر التجميع مع تضمين الأيقونة والملفات التابعة
    cmd = [
        "pyinstaller",
        "--noconsole",
        "--onefile",
        "--name=Khlifi_Chifa",
        "--icon=chifa_icon.ico",
        "--add-data=config.py;.",
        "--add-data=database.py;.",
        "main.py"
    ]
    
    try:
        subprocess.run(cmd, check=True)
        print("\n==================================================")
        print("✨ تم تجميع التطبيق بنجاح تام! ✨")
        print("==================================================")
        
        # نقل الملف التنفيذي للمجلد الرئيسي لسهولة الوصول
        exe_src = os.path.join(current_dir, "dist", "Khlifi_Chifa.exe")
        exe_dst = os.path.join(current_dir, "Khlifi_Chifa.exe")
        
        if os.path.exists(exe_src):
            if os.path.exists(exe_dst):
                os.remove(exe_dst)
            shutil.copy2(exe_src, exe_dst)
            print(f"📍 الملف التنفيذي جاهز في المجلد الرئيسي باسم: Khlifi_Chifa.exe")
            print("ويمكنك الآن مشاركة هذا الملف المنفرد مباشرة مع أي شخص!")
        
        # تنظيف مجلدات البناء المؤقتة للحفاظ على نظافة المجلد
        print("\n⏳ جاري تنظيف ملفات البناء المؤقتة...")
        for folder in ["build", "dist"]:
            folder_path = os.path.join(current_dir, folder)
            if os.path.exists(folder_path):
                shutil.rmtree(folder_path)
        
        spec_file = os.path.join(current_dir, "Khlifi_Chifa.spec")
        if os.path.exists(spec_file):
            os.remove(spec_file)
            
        print("🧹 تم تنظيف الملفات المؤقتة بنجاح.")
        print("==================================================")
        
    except Exception as e:
        print(f"\n❌ عذرًا، حدث خطأ أثناء عملية التجميع: {e}")

if __name__ == "__main__":
    build_executable()
    input("\nاضغط على زر Enter للإغلاق...")
