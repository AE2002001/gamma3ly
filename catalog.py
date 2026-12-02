"""
Spec tables for the PC builder.

score  = rough relative gaming performance at 1080p (higher is better).
         CPU: Ryzen 5 7600X ~ 93.  GPU: RTX 4060 = 100.
         These are approximations for ranking builds against each other, not FPS.
cooler = what the retail box gives you:
         "ok"   box cooler is fine for gaming
         "weak" box cooler exists but runs hot / loud -> the tool adds a cooler
         "none" no cooler in the box -> the tool adds a cooler
heavy  = needs a strong cooler (dual tower air or 240mm+ AIO)
watts  = power to budget for the PSU (CPU real gaming draw / GPU board power)
"""

# ------------------------------------------------------------------ CPUs
# key: (name, brand, socket, memory types, score, watts, cooler, heavy)
_CPU = {
    # Intel 10th / 11th gen (LGA1200)
    "I5-10400F": ("Core i5-10400F", "Intel", "LGA1200", ["DDR4"], 60, 90, "ok", False),
    "I5-10400":  ("Core i5-10400", "Intel", "LGA1200", ["DDR4"], 60, 90, "ok", False),
    "I3-10100F": ("Core i3-10100F", "Intel", "LGA1200", ["DDR4"], 50, 70, "ok", False),
    "I5-11400F": ("Core i5-11400F", "Intel", "LGA1200", ["DDR4"], 68, 110, "ok", False),
    "I5-11400":  ("Core i5-11400", "Intel", "LGA1200", ["DDR4"], 68, 110, "ok", False),
    # Intel 12th-14th gen (LGA1700)
    "I3-12100F": ("Core i3-12100F", "Intel", "LGA1700", ["DDR4", "DDR5"], 70, 70, "ok", False),
    "I3-12100":  ("Core i3-12100", "Intel", "LGA1700", ["DDR4", "DDR5"], 70, 70, "ok", False),
    "I3-13100F": ("Core i3-13100F", "Intel", "LGA1700", ["DDR4", "DDR5"], 72, 70, "ok", False),
    "I3-13100":  ("Core i3-13100", "Intel", "LGA1700", ["DDR4", "DDR5"], 72, 70, "ok", False),
    "I3-14100F": ("Core i3-14100F", "Intel", "LGA1700", ["DDR4", "DDR5"], 73, 70, "ok", False),
    "I3-14100":  ("Core i3-14100", "Intel", "LGA1700", ["DDR4", "DDR5"], 73, 70, "ok", False),
    "I5-12400F": ("Core i5-12400F", "Intel", "LGA1700", ["DDR4", "DDR5"], 82, 90, "ok", False),
    "I5-12400":  ("Core i5-12400", "Intel", "LGA1700", ["DDR4", "DDR5"], 82, 90, "ok", False),
    "I5-13400F": ("Core i5-13400F", "Intel", "LGA1700", ["DDR4", "DDR5"], 86, 110, "weak", False),
    "I5-13400":  ("Core i5-13400", "Intel", "LGA1700", ["DDR4", "DDR5"], 86, 110, "weak", False),
    "I5-14400F": ("Core i5-14400F", "Intel", "LGA1700", ["DDR4", "DDR5"], 87, 110, "weak", False),
    "I5-14400":  ("Core i5-14400", "Intel", "LGA1700", ["DDR4", "DDR5"], 87, 110, "weak", False),
    "I5-12600K": ("Core i5-12600K", "Intel", "LGA1700", ["DDR4", "DDR5"], 92, 125, "none", False),
    "I5-12600KF": ("Core i5-12600KF", "Intel", "LGA1700", ["DDR4", "DDR5"], 92, 125, "none", False),
    "I5-13600K": ("Core i5-13600K", "Intel", "LGA1700", ["DDR4", "DDR5"], 100, 150, "none", True),
    "I5-13600KF": ("Core i5-13600KF", "Intel", "LGA1700", ["DDR4", "DDR5"], 100, 150, "none", True),
    "I5-14600K": ("Core i5-14600K", "Intel", "LGA1700", ["DDR4", "DDR5"], 102, 150, "none", True),
    "I5-14600KF": ("Core i5-14600KF", "Intel", "LGA1700", ["DDR4", "DDR5"], 102, 150, "none", True),
    "I7-12700F": ("Core i7-12700F", "Intel", "LGA1700", ["DDR4", "DDR5"], 96, 140, "weak", False),
    "I7-12700K": ("Core i7-12700K", "Intel", "LGA1700", ["DDR4", "DDR5"], 98, 160, "none", True),
    "I7-12700KF": ("Core i7-12700KF", "Intel", "LGA1700", ["DDR4", "DDR5"], 98, 160, "none", True),
    "I7-13700F": ("Core i7-13700F", "Intel", "LGA1700", ["DDR4", "DDR5"], 104, 160, "weak", True),
    "I7-13700K": ("Core i7-13700K", "Intel", "LGA1700", ["DDR4", "DDR5"], 106, 180, "none", True),
    "I7-13700KF": ("Core i7-13700KF", "Intel", "LGA1700", ["DDR4", "DDR5"], 106, 180, "none", True),
    "I7-14700F": ("Core i7-14700F", "Intel", "LGA1700", ["DDR4", "DDR5"], 106, 160, "weak", True),
    "I7-14700":  ("Core i7-14700", "Intel", "LGA1700", ["DDR4", "DDR5"], 106, 160, "weak", True),
    "I7-14700K": ("Core i7-14700K", "Intel", "LGA1700", ["DDR4", "DDR5"], 108, 190, "none", True),
    "I7-14700KF": ("Core i7-14700KF", "Intel", "LGA1700", ["DDR4", "DDR5"], 108, 190, "none", True),
    "I9-13900K": ("Core i9-13900K", "Intel", "LGA1700", ["DDR4", "DDR5"], 111, 220, "none", True),
    "I9-13900KF": ("Core i9-13900KF", "Intel", "LGA1700", ["DDR4", "DDR5"], 111, 220, "none", True),
    "I9-14900K": ("Core i9-14900K", "Intel", "LGA1700", ["DDR4", "DDR5"], 112, 230, "none", True),
    "I9-14900KF": ("Core i9-14900KF", "Intel", "LGA1700", ["DDR4", "DDR5"], 112, 230, "none", True),
    # Intel Core Ultra 200 (LGA1851)
    "U5-225F":   ("Core Ultra 5 225F", "Intel", "LGA1851", ["DDR5"], 85, 90, "weak", False),
    "U5-225":    ("Core Ultra 5 225", "Intel", "LGA1851", ["DDR5"], 85, 90, "weak", False),
    "U5-245K":   ("Core Ultra 5 245K", "Intel", "LGA1851", ["DDR5"], 97, 130, "none", True),
    "U5-245KF":  ("Core Ultra 5 245KF", "Intel", "LGA1851", ["DDR5"], 97, 130, "none", True),
    "U5-250K":   ("Core Ultra 5 250K Plus", "Intel", "LGA1851", ["DDR5"], 100, 140, "none", True),
    "U5-250KF":  ("Core Ultra 5 250KF Plus", "Intel", "LGA1851", ["DDR5"], 100, 140, "none", True),
    "U7-265K":   ("Core Ultra 7 265K", "Intel", "LGA1851", ["DDR5"], 104, 160, "none", True),
    "U7-265KF":  ("Core Ultra 7 265KF", "Intel", "LGA1851", ["DDR5"], 104, 160, "none", True),
    "U7-265F":   ("Core Ultra 7 265F", "Intel", "LGA1851", ["DDR5"], 100, 130, "weak", True),
    "U7-270K":   ("Core Ultra 7 270K Plus", "Intel", "LGA1851", ["DDR5"], 106, 170, "none", True),
    "U7-265":    ("Core Ultra 7 265", "Intel", "LGA1851", ["DDR5"], 100, 130, "weak", True),
    "I3-10105F": ("Core i3-10105F", "Intel", "LGA1200", ["DDR4"], 50, 70, "ok", False),
    "I3-10105":  ("Core i3-10105", "Intel", "LGA1200", ["DDR4"], 50, 70, "ok", False),
    "U9-285K":   ("Core Ultra 9 285K", "Intel", "LGA1851", ["DDR5"], 108, 200, "none", True),
    # AMD AM4
    "R3-3200G":  ("Ryzen 3 3200G", "AMD", "AM4", ["DDR4"], 42, 60, "ok", False),
    "R5-3400G":  ("Ryzen 5 3400G", "AMD", "AM4", ["DDR4"], 45, 60, "ok", False),
    "R3-4100":   ("Ryzen 3 4100", "AMD", "AM4", ["DDR4"], 52, 60, "ok", False),
    "R5-3600":   ("Ryzen 5 3600", "AMD", "AM4", ["DDR4"], 62, 80, "ok", False),
    "R5-4500":   ("Ryzen 5 4500", "AMD", "AM4", ["DDR4"], 60, 65, "ok", False),
    "R5-5500":   ("Ryzen 5 5500", "AMD", "AM4", ["DDR4"], 68, 65, "ok", False),
    "R5-5500GT": ("Ryzen 5 5500GT", "AMD", "AM4", ["DDR4"], 64, 65, "ok", False),
    "R5-5600G":  ("Ryzen 5 5600G", "AMD", "AM4", ["DDR4"], 66, 65, "ok", False),
    "R5-5600GT": ("Ryzen 5 5600GT", "AMD", "AM4", ["DDR4"], 67, 65, "ok", False),
    "R5-5600":   ("Ryzen 5 5600", "AMD", "AM4", ["DDR4"], 75, 75, "ok", False),
    "R5-5600T":  ("Ryzen 5 5600T", "AMD", "AM4", ["DDR4"], 76, 75, "ok", False),
    "R5-5600X":  ("Ryzen 5 5600X", "AMD", "AM4", ["DDR4"], 77, 80, "ok", False),
    "R5-5600XT": ("Ryzen 5 5600XT", "AMD", "AM4", ["DDR4"], 78, 80, "ok", False),
    "R7-5700":   ("Ryzen 7 5700", "AMD", "AM4", ["DDR4"], 72, 75, "weak", False),
    "R7-5700G":  ("Ryzen 7 5700G", "AMD", "AM4", ["DDR4"], 70, 75, "weak", False),
    "R7-5700X":  ("Ryzen 7 5700X", "AMD", "AM4", ["DDR4"], 79, 80, "none", False),
    "R7-5800X":  ("Ryzen 7 5800X", "AMD", "AM4", ["DDR4"], 81, 120, "none", False),
    "R7-5700X3D": ("Ryzen 7 5700X3D", "AMD", "AM4", ["DDR4"], 92, 100, "none", False),
    "R7-5800X3D": ("Ryzen 7 5800X3D", "AMD", "AM4", ["DDR4"], 95, 110, "none", False),
    "R5-2600":   ("Ryzen 5 2600", "AMD", "AM4", ["DDR4"], 52, 80, "ok", False),
    "R9-5900X":  ("Ryzen 9 5900X", "AMD", "AM4", ["DDR4"], 83, 140, "none", True),
    "R9-5900XT": ("Ryzen 9 5900XT", "AMD", "AM4", ["DDR4"], 84, 140, "none", True),
    "R9-5950X":  ("Ryzen 9 5950X", "AMD", "AM4", ["DDR4"], 84, 140, "none", True),
    # AMD AM5
    "R5-8400F":  ("Ryzen 5 8400F", "AMD", "AM5", ["DDR5"], 78, 65, "ok", False),
    "R5-8500G":  ("Ryzen 5 8500G", "AMD", "AM5", ["DDR5"], 75, 65, "ok", False),
    "R5-8600G":  ("Ryzen 5 8600G", "AMD", "AM5", ["DDR5"], 80, 65, "ok", False),
    "R7-8700G":  ("Ryzen 7 8700G", "AMD", "AM5", ["DDR5"], 83, 80, "weak", False),
    "R7-8700F":  ("Ryzen 7 8700F", "AMD", "AM5", ["DDR5"], 83, 80, "weak", False),
    "R5-7400F":  ("Ryzen 5 7400F", "AMD", "AM5", ["DDR5"], 88, 65, "weak", False),
    "R5-7400":   ("Ryzen 5 7400", "AMD", "AM5", ["DDR5"], 88, 65, "weak", False),
    "R5-7500F":  ("Ryzen 5 7500F", "AMD", "AM5", ["DDR5"], 90, 75, "none", False),
    "R5-7600":   ("Ryzen 5 7600", "AMD", "AM5", ["DDR5"], 91, 80, "weak", False),
    "R5-7600X":  ("Ryzen 5 7600X", "AMD", "AM5", ["DDR5"], 93, 105, "none", False),
    "R7-7700":   ("Ryzen 7 7700", "AMD", "AM5", ["DDR5"], 95, 90, "ok", False),
    "R7-7700X":  ("Ryzen 7 7700X", "AMD", "AM5", ["DDR5"], 96, 120, "none", False),
    "R5-7500X3D": ("Ryzen 5 7500X3D", "AMD", "AM5", ["DDR5"], 108, 80, "none", False),
    "R7-7800X3D": ("Ryzen 7 7800X3D", "AMD", "AM5", ["DDR5"], 118, 90, "none", False),
    "R9-7900":   ("Ryzen 9 7900", "AMD", "AM5", ["DDR5"], 97, 100, "weak", True),
    "R9-7900X":  ("Ryzen 9 7900X", "AMD", "AM5", ["DDR5"], 98, 170, "none", True),
    "R9-7950X":  ("Ryzen 9 7950X", "AMD", "AM5", ["DDR5"], 100, 200, "none", True),
    "R9-7900X3D": ("Ryzen 9 7900X3D", "AMD", "AM5", ["DDR5"], 110, 120, "none", True),
    "R9-7950X3D": ("Ryzen 9 7950X3D", "AMD", "AM5", ["DDR5"], 118, 140, "none", True),
    "R5-9500F":  ("Ryzen 5 9500F", "AMD", "AM5", ["DDR5"], 92, 65, "weak", False),
    "R5-9600":   ("Ryzen 5 9600", "AMD", "AM5", ["DDR5"], 96, 75, "weak", False),
    "R5-9600X":  ("Ryzen 5 9600X", "AMD", "AM5", ["DDR5"], 98, 90, "none", False),
    "R7-9700X":  ("Ryzen 7 9700X", "AMD", "AM5", ["DDR5"], 102, 100, "none", False),
    "R7-9800X3D": ("Ryzen 7 9800X3D", "AMD", "AM5", ["DDR5"], 128, 120, "none", False),
    "R7-9850X3D": ("Ryzen 7 9850X3D", "AMD", "AM5", ["DDR5"], 130, 120, "none", False),
    "R9-9900X":  ("Ryzen 9 9900X", "AMD", "AM5", ["DDR5"], 104, 160, "none", True),
    "R9-9950X":  ("Ryzen 9 9950X", "AMD", "AM5", ["DDR5"], 106, 200, "none", True),
    "R9-9900X3D": ("Ryzen 9 9900X3D", "AMD", "AM5", ["DDR5"], 120, 140, "none", True),
    "R9-9950X3D": ("Ryzen 9 9950X3D", "AMD", "AM5", ["DDR5"], 126, 170, "none", True),
}

CPU = {k: dict(zip(("name", "brand", "socket", "mem", "score", "watts", "cooler", "heavy"), v))
       for k, v in _CPU.items()}

# Built-in graphics good enough to game on without a card (same scale as GPU score).
# Intel UHD 730/770 is left out on purpose: fine for office, not for games.
IGPU = {
    "R3-3200G": ("Vega 8", 12), "R5-3400G": ("Vega 11", 14),
    "R5-5500GT": ("Vega 7", 17), "R5-5600G": ("Vega 7", 18), "R5-5600GT": ("Vega 7", 18),
    "R7-5700G": ("Vega 8", 20), "R5-8500G": ("Radeon 740M", 22),
    "R5-8600G": ("Radeon 760M", 38), "R7-8700G": ("Radeon 780M", 45),
}
for _k, (_n, _s) in IGPU.items():
    CPU[_k]["igpu"] = {"name": _n, "score": _s}

# ------------------------------------------------------------------ GPUs
# key: (name, brand, score, board power W)
_GPU = {
    "GTX 1650": ("GTX 1650", "NVIDIA", 45, 75),
    "RTX 3050 6": ("RTX 3050 6GB", "NVIDIA", 55, 70),
    "RTX 3050 8": ("RTX 3050 8GB", "NVIDIA", 68, 130),
    "RTX 3060 8": ("RTX 3060 8GB", "NVIDIA", 75, 170),
    "RTX 3060 12": ("RTX 3060 12GB", "NVIDIA", 85, 170),
    "RTX 3060 TI": ("RTX 3060 Ti", "NVIDIA", 108, 200),
    "RTX 3070": ("RTX 3070", "NVIDIA", 120, 220),
    "RTX 4060": ("RTX 4060", "NVIDIA", 100, 115),
    "RTX 4060 TI 8": ("RTX 4060 Ti 8GB", "NVIDIA", 120, 160),
    "RTX 4060 TI 16": ("RTX 4060 Ti 16GB", "NVIDIA", 122, 165),
    "RTX 4070": ("RTX 4070", "NVIDIA", 155, 200),
    "RTX 4070 SUPER": ("RTX 4070 Super", "NVIDIA", 175, 220),
    "RTX 4070 TI": ("RTX 4070 Ti", "NVIDIA", 190, 285),
    "RTX 4070 TI SUPER": ("RTX 4070 Ti Super", "NVIDIA", 200, 285),
    "RTX 4080": ("RTX 4080", "NVIDIA", 228, 320),
    "RTX 4080 SUPER": ("RTX 4080 Super", "NVIDIA", 235, 320),
    "RTX 4090": ("RTX 4090", "NVIDIA", 290, 450),
    "RTX 5050": ("RTX 5050", "NVIDIA", 95, 130),
    "RTX 5060": ("RTX 5060", "NVIDIA", 120, 145),
    "RTX 5060 TI 8": ("RTX 5060 Ti 8GB", "NVIDIA", 135, 180),
    "RTX 5060 TI 16": ("RTX 5060 Ti 16GB", "NVIDIA", 138, 180),
    "RTX 5070": ("RTX 5070", "NVIDIA", 185, 250),
    "RTX 5070 TI": ("RTX 5070 Ti", "NVIDIA", 220, 300),
    "RTX 5080": ("RTX 5080", "NVIDIA", 255, 360),
    "RTX 5090": ("RTX 5090", "NVIDIA", 340, 575),
    "RX 6500 XT": ("RX 6500 XT", "AMD", 50, 107),
    "RX 6600": ("RX 6600", "AMD", 88, 132),
    "RX 6650 XT": ("RX 6650 XT", "AMD", 100, 180),
    "RX 6700 XT": ("RX 6700 XT", "AMD", 115, 230),
    "RX 6750 XT": ("RX 6750 XT", "AMD", 122, 250),
    "RX 6800": ("RX 6800", "AMD", 140, 250),
    "RX 7600": ("RX 7600", "AMD", 100, 165),
    "RX 7600 XT": ("RX 7600 XT", "AMD", 104, 190),
    "RX 7700 XT": ("RX 7700 XT", "AMD", 140, 245),
    "RX 7800 XT": ("RX 7800 XT", "AMD", 160, 263),
    "RX 7900 GRE": ("RX 7900 GRE", "AMD", 175, 260),
    "RX 7900 XT": ("RX 7900 XT", "AMD", 205, 315),
    "RX 7900 XTX": ("RX 7900 XTX", "AMD", 240, 355),
    "RX 9060 XT 8": ("RX 9060 XT 8GB", "AMD", 130, 160),
    "RX 9060 XT 16": ("RX 9060 XT 16GB", "AMD", 133, 182),
    "RX 9070 GRE": ("RX 9070 GRE", "AMD", 180, 220),
    "RX 9070": ("RX 9070", "AMD", 195, 220),
    "RX 9070 XT": ("RX 9070 XT", "AMD", 215, 304),
}

GPU = {k: dict(zip(("name", "brand", "score", "watts"), v)) for k, v in _GPU.items()}

# GPUs sold in two memory sizes: key without size -> default if the title has no size
GPU_DEFAULT_MEM = {"RTX 3050": "8", "RTX 3060": "12", "RTX 4060 TI": "8", "RTX 5060 TI": "16",
                   "RX 9060 XT": "16"}

# ------------------------------------------------------------------ Motherboard chipsets
CHIPSET_SOCKET = {}
for c in ["H410", "B460", "H470", "Z490", "H510", "B560", "H570", "Z590"]:
    CHIPSET_SOCKET[c] = "LGA1200"
for c in ["H610", "B660", "H670", "Z690", "B760", "H770", "Z790"]:
    CHIPSET_SOCKET[c] = "LGA1700"
for c in ["H810", "B860", "Z890"]:
    CHIPSET_SOCKET[c] = "LGA1851"
for c in ["A320", "B350", "X370", "B450", "X470", "A520", "B550", "X570"]:
    CHIPSET_SOCKET[c] = "AM4"
for c in ["A620", "B650", "B650E", "X670", "X670E", "B840", "B850", "X870", "X870E"]:
    CHIPSET_SOCKET[c] = "AM5"
