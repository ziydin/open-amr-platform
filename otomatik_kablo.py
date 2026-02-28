import uuid

# ---------------- AYARLAR ----------------
file_path = "robot.kicad_sch" 

# ---------------- FONKSİYONLAR ----------------
def make_wire(x1, y1, x2, y2):
    """İki nokta arasına düz bir çizgi (kablo) çizer."""
    return f"""
\t(wire (pts (xy {x1:.2f} {y1:.2f}) (xy {x2:.2f} {y2:.2f}))
\t\t(stroke (width 0) (type default))
\t\t(uuid "{str(uuid.uuid4())}")
\t)"""

def make_l_wire(x1, y1, x2, y2, horiz_first=True):
    """İki nokta arasına 90 derece köşeli (L şeklinde) kablo çizer."""
    if horiz_first:
        return make_wire(x1, y1, x2, y1) + make_wire(x2, y1, x2, y2)
    else:
        return make_wire(x1, y1, x1, y2) + make_wire(x1, y2, x2, y2)

# ---------------- ROUTING (KABLOLAMA) PLANI ----------------
wires = ""

# 1. GÜÇ RAYLARI (POWER RAILS) OTOYOLLARI
V12_RAIL_Y = 15.00  # Ekranın en üstünde 12V otoyolu
V5_RAIL_Y  = 20.00  # Hemen altında 5V otoyolu
GND_RAIL_Y = 105.00 # Ekranın en altında devasa GND (Toprak) otoyolu

# Ana Ray Çizgileri (Soldan sağa boydan boya)
wires += make_wire(25.00, V12_RAIL_Y, 95.00, V12_RAIL_Y)   # 12V Hattı
wires += make_wire(25.00, V5_RAIL_Y, 210.00, V5_RAIL_Y)    # 5V Hattı
wires += make_wire(25.00, GND_RAIL_Y, 210.00, GND_RAIL_Y)  # GND Hattı

# 2. BİLEŞENLERİ +12V RAYINA BAĞLAMA
wires += make_l_wire(33.02, 52.07, 33.02, V12_RAIL_Y, False) # Batarya J1 IN
wires += make_l_wire(33.02, 85.09, 25.00, V12_RAIL_Y, True)  # XL4015 J2 IN+
wires += make_l_wire(87.63, 62.23, 87.63, V12_RAIL_Y, False) # Aydınlatma LED +12V

# 3. BİLEŞENLERİ +5V RAYINA BAĞLAMA
wires += make_l_wire(33.02, 90.17, 25.00, V5_RAIL_Y, True)   # XL4015 J2 OUT+
wires += make_l_wire(121.92, 27.94, 121.92, V5_RAIL_Y, False) # RPi 5V (Pin 2)
wires += make_l_wire(121.92, 30.48, 125.00, V5_RAIL_Y, True)  # RPi 5V (Pin 4)
wires += make_l_wire(196.85, 78.74, 196.85, V5_RAIL_Y, False) # Servo J7 5V Girişi

# 4. BİLEŞENLERİ GND (TOPRAK) RAYINA BAĞLAMA
wires += make_l_wire(33.02, 54.61, 33.02, GND_RAIL_Y, False) # Batarya J1 GND
wires += make_l_wire(33.02, 87.63, 28.00, GND_RAIL_Y, True)  # XL4015 J2 IN-
wires += make_l_wire(33.02, 92.71, 33.02, GND_RAIL_Y, False) # XL4015 J2 OUT-
wires += make_l_wire(46.99, 33.02, 46.99, GND_RAIL_Y, False) # MOSFET GND
wires += make_l_wire(121.92, 33.02, 130.00, GND_RAIL_Y, True) # RPi GND
wires += make_l_wire(121.92, 43.18, 135.00, GND_RAIL_Y, True) # RPi GND
wires += make_l_wire(194.31, 41.91, 194.31, GND_RAIL_Y, False) # ESC J6 GND
wires += make_l_wire(196.85, 81.28, 196.85, GND_RAIL_Y, False) # Servo J7 GND

# 5. SİNYAL KABLOLARI (PWM ve KONTROL)
# RPi PWM (Pin 12) -> ESC PWM (J6 Pin 1)
wires += make_l_wire(121.92, 40.64, 194.31, 36.83, True)

# RPi PWM (Pin 33) -> Servo PWM (J7 Pin 1)
wires += make_l_wire(109.22, 68.58, 196.85, 76.20, True)

# RPi (Pin 11) -> Direnç (R1 Pin 2) -> MOSFET Gate (Q1 Pin 1)
wires += make_l_wire(121.92, 38.10, 82.55, 31.75, True) # RPi'den Dirence
wires += make_l_wire(82.55, 24.13, 39.37, 27.94, True)  # Dirençten MOSFET'e

# MOSFET Drain (Q1 Pin 2) -> LED Eksi (D1 Pin 1)
wires += make_l_wire(46.99, 22.86, 80.01, 62.23, False)

# ---------------- DOSYAYA YAZMA İŞLEMİ ----------------
with open(file_path, "r", encoding="utf-8") as file:
    content = file.read()

insert_pos = content.rfind("(sheet_instances")
new_content = content[:insert_pos] + wires + content[insert_pos:]

with open(file_path, "w", encoding="utf-8") as file:
    file.write(new_content)

print("ŞOV TAMAMLANDI! Tüm sistem profesyonel 'Güç Rayları' mimarisi ile fiziksel olarak bağlandı.")
