"""
سكربت لإنشاء أيقونة احترافية للغاية لتطبيق Chifa Indexer Pro
يقوم برسم بطاقة شفاء خضراء حديثة مع رقاقة ذهبية وصليب صيدلي أخضر مضيء
"""

import sys
import os

try:
    from PIL import Image, ImageDraw, ImageFilter
    print("Pillow is installed, generating premium icon...")
except ImportError:
    print("Pillow is not installed. Installing Pillow now...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "Pillow"])
    from PIL import Image, ImageDraw, ImageFilter

def generate_premium_icon():
    # إنشاء صورة بحجم 256x256 للتوافق مع أيقونات Windows عالية الجودة
    size = 256
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. رسم خلفية دائرية داكنة متوهجة (Dark Glowing background)
    margin = 10
    draw.ellipse(
        [margin, margin, size - margin, size - margin],
        fill=(15, 21, 36, 255),  # نفس لون اللوحة الداكنة
        outline=(30, 41, 59, 255),
        width=3
    )

    # 2. رسم بطاقة الشفاء المائلة الأنيقة (Chifa Card mockup)
    # الإحداثيات لبطاقة مستطيلة بزوايا دائرية ومائلة قليلاً
    card_color = (16, 185, 129, 255)  # أخضر زمردي
    card_coords = [60, 80, 200, 170]
    
    # رسم البطاقة الخضراء
    # Pillow doesn't easily support rotated rounded rects in draw, so we can draw it flat with premium details
    draw.rounded_rectangle(
        [50, 70, 206, 160],
        radius=14,
        fill=card_color,
        outline=(255, 255, 255, 100),
        width=2
    )

    # 3. رسم الرقاقة الذكية الذهبية (Golden Smart Chip)
    draw.rounded_rectangle(
        [70, 95, 105, 125],
        radius=4,
        fill=(251, 191, 36, 255),  # ذهبي
        outline=(217, 119, 6, 255),
        width=1
    )
    # تفاصيل الرقاقة
    draw.line([87, 95, 87, 125], fill=(217, 119, 6, 255), width=1)
    draw.line([70, 110, 105, 110], fill=(217, 119, 6, 255), width=1)

    # 4. خطوط بيضاء ناعمة في البطاقة تحاكي التصميم الأصلي لبطاقة الشفاء
    draw.rounded_rectangle(
        [125, 95, 185, 102],
        radius=2,
        fill=(255, 255, 255, 180)
    )
    draw.rounded_rectangle(
        [125, 115, 170, 122],
        radius=2,
        fill=(255, 255, 255, 140)
    )

    # 5. رسم صليب الصيدلية الأخضر المضيء في الخلفية (Glowing Pharmacy Cross)
    # صليب صغير في الزاوية العلوية اليسرى متداخل مع البطاقة
    cross_center = (180, 150)
    cross_w = 12
    cross_h = 36
    
    # رسم الخط العمودي للصليب
    draw.rounded_rectangle(
        [cross_center[0] - cross_w//2, cross_center[1] - cross_h//2, 
         cross_center[0] + cross_w//2, cross_center[1] + cross_h//2],
        radius=3,
        fill=(59, 130, 246, 255)  # أزرق متألق
    )
    # رسم الخط الأفقي للصليب
    draw.rounded_rectangle(
        [cross_center[0] - cross_h//2, cross_center[1] - cross_w//2, 
         cross_center[0] + cross_h//2, cross_center[1] + cross_w//2],
        radius=3,
        fill=(59, 130, 246, 255)  # أزرق متألق
    )

    # صليب أخضر إضافي صغير وجميل في المقدمة
    cross_center2 = (200, 75)
    cross_w2 = 8
    cross_h2 = 24
    draw.rounded_rectangle(
        [cross_center2[0] - cross_w2//2, cross_center2[1] - cross_h2//2, 
         cross_center2[0] + cross_w2//2, cross_center2[1] + cross_h2//2],
        radius=2,
        fill=(16, 185, 129, 255)  # أخضر زمردي
    )
    draw.rounded_rectangle(
        [cross_center2[0] - cross_h2//2, cross_center2[1] - cross_w2//2, 
         cross_center2[0] + cross_h2//2, cross_center2[1] + cross_w2//2],
        radius=2,
        fill=(16, 185, 129, 255)  # أخضر زمردي
    )

    # حفظ الملف كأيقونة نظام صالحة ومتعددة الأحجام
    img.save("chifa_icon.ico", format="ICO", sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    print("Stunning premium icon generated and saved as chifa_icon.ico successfully! ✅")

if __name__ == "__main__":
    generate_premium_icon()
