import uuid
import re
import os

file_path = "robot.kicad_sch"

if not os.path.exists(file_path):
    print("Hata: Dosya bulunamadı!")
    exit()

with open(file_path, "r", encoding="utf-8") as file:
    content = file.read()

# 1. DOSYAYI İKİYE BÖL (Çiplerin iç yapısını bozmamak için)
# (lib_symbols bloğundan hemen sonraki ilk yerleştirilmiş parçayı buluruz)
match = re.search(r'\n\t\((label|symbol|wire|text) ', content)
if not match:
    print("Hata: Şemada parça bulunamadı.")
    exit()

split_idx = match.start()
header = content[:split_idx]  # Kütüphane kısmı (BUNA DOKUNMUYORUZ)
body = content[split_idx:]    # Senin çizdiğin kısım (BUNU KAYDIRIYORUZ)

# 2. ANTET (TITLE BLOCK) EKLEME (Header kısmına)
title_block = """
\t(title_block
\t\t(title "Otonom Mobil Robot (AMR) - Ana Kontrol Kartı")
\t\t(date "2026-02-28")
\t\t(rev "v1.0")
\t\t(company "TED Ankara Koleji Robotik Kulübü")
\t)"""

# Eski title_block varsa temizle, yenisini kağıt ayarının altına çak
header = re.sub(r'\n\t\(title_block.*?\n\t\)', '', header, flags=re.DOTALL)
header = re.sub(r'(\(paper "[^"]+"\))', r'\1' + title_block, header)

# 3. KOORDİNAT KAYDIRMA (Sadece body kısmındaki parçaları merkeze alıyoruz)
dx = 35.0  # Sağa kaydır
dy = 40.0  # Aşağı kaydır

def offset_xy(m):
    return f"{m.group(1)}{float(m.group(2))+dx:g}{m.group(3)}{float(m.group(4))+dy:g}{m.group(5)}"

def offset_at(m):
    return f"{m.group(1)}{float(m.group(2))+dx:g}{m.group(3)}{float(m.group(4))+dy:g}"

body = re.sub(r'(\(xy\s+)([\d\.\-]+)(\s+)([\d\.\-]+)(\))', offset_xy, body)
body = re.sub(r'(\(at\s+)([\d\.\-]+)(\s+)([\d\.\-]+)', offset_at, body)

# 4. MANTIKSAL BÖLGELER (ZONING TEXTS)
# Bozuk şekil (shape) eklemek yerine KiCad'in çok sevdiği saf metin etiketleri koyuyoruz
zones = f"""
\t(text "POWER MANAGEMENT" (at {60+dx} {9+dy} 0)
\t\t(effects (font (size 2.5 2.5) (thickness 0.5) (bold yes)) (justify center bottom))
\t\t(uuid "{str(uuid.uuid4())}")
\t)
\t(text "EDGE AI & LOGIC" (at {160+dx} {9+dy} 0)
\t\t(effects (font (size 2.5 2.5) (thickness 0.5) (bold yes)) (justify center bottom))
\t\t(uuid "{str(uuid.uuid4())}")
\t)
"""
body = body.replace('\n\t(sheet_instances', zones + '\n\t(sheet_instances')

# 5. DOSYAYI BİRLEŞTİR VE KAYDET
new_content = header + body
with open(file_path, "w", encoding="utf-8") as file:
    file.write(new_content)

print("HACK BAŞARILI! Kütüphaneye dokunulmadan parçalar ortalandı, antet girildi ve bölge başlıkları eklendi.")
