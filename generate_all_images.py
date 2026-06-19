import os
import io
import math
from PIL import Image, ImageDraw, ImageFilter, ImageFont

# Ensure target directories exist
PRODUCTS_DIR = 'media/products'
CATEGORIES_DIR = 'media/categories'
os.makedirs(PRODUCTS_DIR, exist_ok=True)
os.makedirs(CATEGORIES_DIR, exist_ok=True)

def create_base_canvas(color_bg='#0a0e17', size=(600, 450)):
    """Creates a base canvas with a premium dark gradient and cyber-grid outline."""
    img = Image.new('RGB', size, color=color_bg)
    draw = ImageDraw.Draw(img)
    
    # Draw a subtle grid/pattern background
    for i in range(0, size[0], 30):
        draw.line([(i, 0), (i, size[1])], fill='#111827', width=1)
    for j in range(0, size[1], 30):
        draw.line([(0, j), (size[0], j)], fill='#111827', width=1)
        
    # Draw border glowing outline
    draw.rectangle([5, 5, size[0]-6, size[1]-6], outline='#1f2937', width=2)
    
    # Subtle brand watermark in the background (faint gray)
    draw.text((20, 415), "GM MOTORS • AUTHENTIC ACCESSORY", fill="#1b2536")
    return img, draw

def draw_ambient_lights_premium(path):
    """Draws Premium Dynamic Syncing Ambient LED Light Kit"""
    img, draw = create_base_canvas()
    
    # Outer box/controller
    draw.rounded_rectangle([150, 100, 450, 320], radius=12, fill='#111827', outline='#312e81', width=3)
    
    # Neon LED strip illustration wrapped around
    points = [(180, 260), (220, 200), (380, 200), (420, 260)]
    draw.line(points, fill='#4f46e5', width=12) # Blue layer
    draw.line(points, fill='#06b6d4', width=8)  # Cyan layer
    draw.line(points, fill='#ffffff', width=3)  # White core
    
    # RGB controller display on the box
    draw.rounded_rectangle([250, 120, 350, 170], radius=5, fill='#1f2937', outline='#4b5563')
    draw.text((275, 138), "RGB SYNC", fill="#00ffff")
    
    # IR remote controller
    draw.rounded_rectangle([320, 220, 390, 300], radius=6, fill='#1f2937', outline='#00f0ff', width=2)
    for rx in range(330, 385, 12):
        for ry in range(235, 290, 15):
            draw.circle((rx, ry), 4, fill='#ef4444' if rx<350 else '#10b981')
            
    # Glow light effect radiating outwards
    draw.text((180, 50), "DYNAMIC LED SYSTEM", fill="#ffffff")
    draw.text((200, 350), "APP CONTROL • MUSIC SYNC", fill="#00f0ff")
    img.save(path, format='PNG')

def draw_led_bulbs_premium(path):
    """Draws Premium High-Intensity Philips LED Headlight Bulbs H7"""
    img, draw = create_base_canvas()
    
    # Draw a metallic base heatsink
    draw.rounded_rectangle([220, 220, 380, 350], radius=10, fill='#374151', outline='#9ca3af', width=3)
    # Heatsink ridges with brushed steel colors
    for y in range(240, 340, 15):
        draw.rectangle([210, y, 390, y+8], fill='#1f2937', outline='#4b5563')
        
    # Copper heat pipe core
    draw.rectangle([285, 120, 315, 220], fill='#ea580c', outline='#fdba74', width=2)
    # Bright LED chip on core
    draw.rectangle([292, 140, 308, 160], fill='#eab308', outline='#ffffff', width=1)
    
    # Lens/Bulb top cap
    draw.polygon([(275, 120), (325, 120), (300, 80)], fill='#9ca3af', outline='#ffffff')
    
    # Powerful beams of light glowing outwards
    draw.line([(300, 150), (100, 50)], fill='#00f0ff', width=3)
    draw.line([(300, 150), (500, 50)], fill='#00f0ff', width=3)
    
    # Metal base connector pins
    draw.rectangle([260, 350, 280, 380], fill='#d1d5db')
    draw.rectangle([320, 350, 340, 380], fill='#d1d5db')
    
    draw.text((200, 30), "PHILIPS H7 LED", fill="#ffffff")
    draw.text((220, 395), "6000K ULTRA WHITE", fill="#00f0ff")
    img.save(path, format='PNG')

def draw_dashcam_premium(path):
    """Draws Premium 4K Dual Lens Smart Dash Camera System"""
    img, draw = create_base_canvas()
    
    # Main dashcam chassis (Premium dark carbon shell)
    draw.rounded_rectangle([140, 120, 420, 300], radius=15, fill='#111827', outline='#374151', width=4)
    # Carbon fiber pattern on shell
    for x in range(150, 410, 15):
        draw.line([(x, 130), (x+10, 290)], fill='#1f2937', width=1)
        
    # Large Camera Lens structure (Multi-coated reflection)
    cx, cy = 280, 210
    draw.ellipse([cx-75, cy-75, cx+75, cy+75], fill='#030712', outline='#9ca3af', width=4)
    draw.ellipse([cx-55, cy-55, cx+55, cy+55], fill='#1e1b4b', outline='#818cf8', width=3) # Blue coating ring
    draw.ellipse([cx-35, cy-35, cx+35, cy+35], fill='#311042', outline='#db2777', width=2) # Magenta ring
    draw.ellipse([cx-15, cy-15, cx+15, cy+15], fill='#020617') # Center lens element
    # Shiny gloss reflections
    draw.ellipse([cx-30, cy-30, cx-10, cy-10], fill='#ffffff')
    
    # Secondary Rear Camera
    draw.rounded_rectangle([440, 200, 500, 260], radius=6, fill='#1f2937', outline='#4b5563', width=2)
    draw.ellipse([455, 215, 485, 245], fill='#020617', outline='#ef4444', width=2)
    
    # Red status indicator
    draw.circle((170, 150), 6, fill='#ef4444')
    draw.text((185, 142), "REC 4K HDR", fill="#ef4444")
    
    draw.text((215, 330), "4K DUAL DASH CAMERA", fill="#ffffff")
    img.save(path, format='PNG')

def draw_speakers_premium(path):
    """Draws Premium JBL Club Coaxial Car Speakers"""
    img, draw = create_base_canvas()
    
    # Premium speaker metal basket outer ring
    draw.ellipse([140, 60, 460, 380], fill='#1f2937', outline='#4b5563', width=5)
    # Textured rubber surround ring
    draw.ellipse([170, 90, 430, 350], fill='#030712', outline='#ea580c', width=4) # Orange accent
    
    # Coaxial speaker cone with Carbon Fiber Kevlar mesh
    for r in range(120, 220, 20):
        draw.ellipse([300-r, 220-r, 300+r, 220+r], fill=None, outline='#374151', width=3)
        
    # Premium Tweeter dome in center
    draw.ellipse([240, 160, 360, 280], fill='#1e2937', outline='#ea580c', width=2)
    draw.ellipse([270, 190, 330, 250], fill='#111827', outline='#e5e7eb', width=2)
    # Tweeter dispersion bridge
    draw.line([(240, 220), (360, 220)], fill='#ea580c', width=6)
    
    draw.text((230, 25), "JBL CLUB COAXIAL", fill="#ffffff")
    draw.text((240, 400), "POWERFUL BASS DRIVER", fill="#ea580c")
    img.save(path, format='PNG')

def draw_tpms_premium(path):
    """Draws Premium Digital Tire Pressure Monitoring System (TPMS)"""
    img, draw = create_base_canvas()
    
    # Display Receiver Unit (Solar charging panel on top)
    draw.rounded_rectangle([130, 110, 370, 290], radius=12, fill='#1f2937', outline='#4b5563', width=3)
    # Solar Grid
    draw.rectangle([170, 120, 330, 140], fill='#0f172a', outline='#3b82f6', width=1)
    for sx in range(180, 330, 15):
        draw.line([(sx, 120), (sx, 140)], fill='#3b82f6')
        
    # High-contrast active LCD display screen
    draw.rectangle([145, 150, 355, 275], fill='#020617')
    # Car wireframe chassis
    draw.rounded_rectangle([230, 170, 270, 240], radius=5, fill='#1f2937')
    # Tire pressure readings
    draw.text((160, 170), "32.0", fill="#10b981")
    draw.text((160, 185), "PSI", fill="#6b7280")
    draw.text((300, 170), "32.2", fill="#10b981")
    draw.text((300, 185), "PSI", fill="#6b7280")
    draw.text((160, 225), "31.8", fill="#10b981")
    draw.text((160, 240), "PSI", fill="#6b7280")
    draw.text((300, 225), "32.1", fill="#10b981")
    draw.text((300, 240), "PSI", fill="#6b7280")
    
    # Valve sensors
    scx, scy = 450, 200
    draw.rectangle([scx-15, scy-10, scx+15, scy+50], fill='#374151', outline='#d1d5db')
    draw.ellipse([scx-25, scy-25, scx+25, scy-5], fill='#111827', outline='#10b981', width=3)
    draw.text((scx-15, scy-20), "TPMS", fill="#10b981")
    
    draw.text((200, 60), "DIGITAL TPMS MONITOR", fill="#ffffff")
    draw.text((220, 320), "SOLAR WIRELESS SYSTEM", fill="#10b981")
    img.save(path, format='PNG')

def draw_safety_kit_premium(path):
    """Draws Premium Car Safety Kit"""
    img, draw = create_base_canvas()
    
    # Reflective warning triangle
    draw.polygon([(360, 120), (480, 330), (240, 330)], fill='#dc2626')
    draw.polygon([(360, 150), (450, 310), (270, 310)], fill='#ea580c')
    draw.polygon([(360, 180), (420, 290), (300, 290)], fill='#0a0e17')
    
    # Fire extinguisher body
    draw.rounded_rectangle([130, 170, 210, 380], radius=8, fill='#b91c1c', outline='#ef4444', width=2)
    # Label
    draw.rectangle([140, 230, 200, 310], fill='#ffffff')
    draw.text((150, 250), "ABC DRY", fill="#dc2626")
    draw.text((148, 270), "POWDER", fill="#000000")
    # Valve & nozzle
    draw.rectangle([150, 110, 190, 170], fill='#4b5563', outline='#d1d5db')
    draw.line([(130, 130), (170, 150)], fill='#111827', width=6)
    
    # Glass breaker hammer
    draw.rectangle([250, 350, 350, 370], fill='#eab308')
    draw.rectangle([285, 330, 315, 350], fill='#374151')
    
    draw.text((220, 60), "EMERGENCY SAFETY KIT", fill="#ffffff")
    img.save(path, format='PNG')

def draw_cargo_box_premium(path):
    """Draws Premium Aerodynamic Hard Shell Cargo Roof Box 320L"""
    img, draw = create_base_canvas()
    
    # Roof rails
    draw.line([(100, 300), (500, 300)], fill='#374151', width=5)
    draw.line([(160, 300), (160, 360)], fill='#111827', width=8)
    draw.line([(440, 300), (440, 360)], fill='#111827', width=8)
    
    # Sleek aerodynamic design shell (Dual tone black & grey)
    draw.polygon([
        (110, 270), (470, 250),
        (490, 290), (130, 290)
    ], fill='#1f2937', outline='#9ca3af', width=3)
    
    # Upper lid (high-end contours)
    draw.polygon([
        (130, 270), (450, 250),
        (420, 180), (180, 190)
    ], fill='#111827', outline='#ffffff', width=2)
    
    # Safe lock details
    draw.circle((290, 265), 5, fill='#9ca3af')
    draw.text((310, 255), "SECURE CLAMP", fill="#10b981")
    
    draw.text((200, 130), "320L CARGO ROOF BOX", fill="#ffffff")
    img.save(path, format='PNG')

def draw_trunk_organizer_premium(path):
    """Draws Premium Foldable Multi-Pocket Trunk Organizer Bag"""
    img, draw = create_base_canvas()
    
    # Oxford fabric textured organizer compartments
    draw.polygon([(110, 180), (250, 140), (250, 330), (110, 370)], fill='#111827', outline='#4b5563', width=3)
    draw.polygon([(250, 140), (390, 110), (390, 300), (250, 330)], fill='#1f2937', outline='#4b5563', width=3)
    draw.polygon([(390, 110), (470, 130), (470, 320), (390, 300)], fill='#111827', outline='#4b5563', width=3)
    
    # Premium metal handles on sides
    draw.line([(90, 260), (110, 280)], fill='#f59e0b', width=6)
    draw.line([(470, 210), (495, 230)], fill='#f59e0b', width=6)
    
    # Net/Mesh front accessories pocket
    draw.rectangle([125, 220, 235, 320], fill='#374151', outline='#cbd5e0')
    draw.text((140, 250), "AUTO GEAR", fill="#ffffff")
    
    draw.text((200, 60), "TRUNK ORGANIZER BAG", fill="#ffffff")
    img.save(path, format='PNG')

def draw_spacers_premium(path):
    """Draws Premium Forged Alloy Wheel Spacers"""
    img, draw = create_base_canvas()
    
    # CNC machined brushed aluminum cylinder disk
    draw.ellipse([150, 70, 450, 370], fill='#9ca3af', outline='#cbd5e0', width=6)
    # Multi concentric machining grooves
    draw.ellipse([180, 100, 420, 340], fill=None, outline='#374151', width=1)
    draw.ellipse([210, 130, 390, 310], fill=None, outline='#4b5563', width=1)
    # Center bore hole
    draw.ellipse([230, 150, 370, 290], fill='#0a0e17', outline='#1f2937', width=3)
    
    # Hardened lug stud holes with chrome borders
    cx, cy = 300, 220
    radius = 100
    for i in range(5):
        angle = i * (360 / 5)
        rad = math.radians(angle)
        hx = cx + radius * math.cos(rad)
        hy = cy + radius * math.sin(rad)
        draw.ellipse([hx-14, hy-14, hx+14, hy+14], fill='#020617', outline='#ffffff', width=2)
        
    draw.text((180, 25), "CNC FORGED WHEEL SPACERS", fill="#ffffff")
    draw.text((250, 400), "20MM HUB CENTRIC", fill="#00f0ff")
    img.save(path, format='PNG')

def main():
    print("Beginning high-fidelity Pillow vector graphics updates...")
    
    # Apply premium updates to the 9 requested products
    draw_ambient_lights_premium(os.path.join(PRODUCTS_DIR, 'prod_dynamic-syncing-ambient-led-light-kit.png'))
    draw_led_bulbs_premium(os.path.join(PRODUCTS_DIR, 'prod_high-intensity-philips-led-headlight-bulbs-h7.png'))
    draw_dashcam_premium(os.path.join(PRODUCTS_DIR, 'prod_4k-dual-lens-smart-dash-camera-system.png'))
    draw_speakers_premium(os.path.join(PRODUCTS_DIR, 'prod_jbl-club-coaxial-car-speakers.png'))
    draw_tpms_premium(os.path.join(PRODUCTS_DIR, 'prod_digital-tire-pressure-monitoring-system-tpms.png'))
    draw_safety_kit_premium(os.path.join(PRODUCTS_DIR, 'prod_car-safety-kit-extinguisher-hammer-triangle.png'))
    draw_cargo_box_premium(os.path.join(PRODUCTS_DIR, 'prod_aerodynamic-hard-shell-cargo-roof-box-320l.png'))
    draw_trunk_organizer_premium(os.path.join(PRODUCTS_DIR, 'prod_foldable-multi-pocket-trunk-organizer-bag.png'))
    draw_spacers_premium(os.path.join(PRODUCTS_DIR, 'prod_forged-alloy-wheel-spacers-20mm-set-of-4.png'))
    
    print("All 9 product vector illustrations upgraded in media/products/.")

def add_watermark_to_file(filepath):
    """Adds a subtle brand watermark to an existing image file."""
    if not os.path.exists(filepath):
        return
    try:
        img = Image.open(filepath)
        draw = ImageDraw.Draw(img)
        # Subtle brand watermark overlay in bottom-left corner of the photo
        # Using a faint color that sits well over dark/light spots
        draw.text((20, img.height - 35), "GM MOTORS • AUTHENTIC ACCESSORY", fill="#3b4252")
        img.save(filepath)
        print(f"Watermark added to existing photo: {filepath}")
    except Exception as e:
        print(f"Failed to watermark {filepath}: {e}")

if __name__ == '__main__':
    main()
    
    # Also add watermark overlays to all 5 existing photorealistic catalog images
    add_watermark_to_file(os.path.join(PRODUCTS_DIR, 'prod_garrett-stage-2-twin-turbocharger-kit.png'))
    add_watermark_to_file(os.path.join(PRODUCTS_DIR, 'prod_carbon-fiber-rear-spoiler-wing.png'))
    add_watermark_to_file(os.path.join(PRODUCTS_DIR, 'prod_9-inch-android-12-touchscreen-stereo-display.png'))
    add_watermark_to_file(os.path.join(PRODUCTS_DIR, 'prod_michelin-pilot-sport-5-tyres-20555-r16.png'))
    add_watermark_to_file(os.path.join(PRODUCTS_DIR, 'prod_stage-2-ecu-tuning-module.png'))
