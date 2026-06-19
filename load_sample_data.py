import os
import django

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'gmmotors_project.settings')
django.setup()

import io
import requests
from django.contrib.auth.models import User
from django.core.files.base import ContentFile
from store.models import Category, Product, Review, Order, OrderItem, Payment, UserProfile, Notification

# High-quality real stock photos mapping for car accessories from Unsplash
IMAGE_URLS = {
    'PERF-TURB-01': 'https://images.unsplash.com/photo-1606577924006-27d39b132c2a?w=600&q=80', # Turbo/Engine part
    'PERF-ECU-02': 'https://images.unsplash.com/photo-1518770660439-4636190af475?w=600&q=80',  # ECU chip board
    'EXT-SPO-01': 'https://images.unsplash.com/photo-1618843479313-40f8afb4b4d8?w=600&q=80',   # Spoiler details
    'EXT-WRP-02': 'https://images.unsplash.com/photo-1508962914676-134849a727f0?w=600&q=80',   # Carbon texture
    'INT-SEC-01': 'https://images.unsplash.com/photo-1552519507-da3b142c6e3d?w=600&q=80',   # Leather seat covers
    'INT-MAT-02': 'https://images.unsplash.com/photo-1605559424843-9e4c228bf1c2?w=600&q=80',   # Floor mat details
    'LGT-AMB-01': 'https://images.unsplash.com/photo-1508974239320-0a029497e820?w=600&q=80',   # Ambient neon cockpit
    'LGT-LED-02': 'https://images.unsplash.com/photo-1511919884226-fd3cad34687c?w=600&q=80',   # LED glow headlights
    'AUD-STR-01': 'https://images.unsplash.com/photo-1600706432502-75a0e2b3b99a?w=600&q=80',   # Android touchscreen screen
    'AUD-CAM-02': 'https://images.unsplash.com/photo-1557683316-973673baf926?w=600&q=80',   # Glass lens camera
    'AUD-SPK-03': 'https://images.unsplash.com/photo-1545454675-3531b543be5d?w=600&q=80',   # JBL speakers
    'SAF-TPM-01': 'https://images.unsplash.com/photo-1580273916550-e323be2ae537?w=600&q=80',   # TPMS numbers dashboard
    'SAF-KIT-02': 'https://images.unsplash.com/photo-1603386329225-868f9b1ee6c9?w=600&q=80',   # Emergency warning triangle
    'CAR-CER-01': 'https://images.unsplash.com/photo-1607860108855-64acf2078ed9?w=600&q=80',   # Ceramic coating detailing
    'CAR-VAC-02': 'https://images.unsplash.com/photo-1527515637462-cff94eecc1ac?w=600&q=80',   # Vacuum interior tool
    'ELE-JMP-01': 'https://images.unsplash.com/photo-1620223438218-c2b647f525bf?w=600&q=80',   # Battery cables jumper
    'ELE-BAT-02': 'https://images.unsplash.com/photo-1619642751034-765dfdf7c58e?w=600&q=80',   # Battery engine bay
    'UTL-BOX-01': 'https://images.unsplash.com/photo-1533473359331-0135ef1b58bf?w=600&q=80',   # Cargo roof box
    'UTL-ORG-02': 'https://images.unsplash.com/photo-1583121274602-3e2820c69888?w=600&q=80',   # Organizer box trunk
    'WHL-TYR-01': 'https://images.unsplash.com/photo-1549399542-7e3f8b79c341?w=600&q=80',   # Michelin sports tyre tread
    'WHL-SPC-02': 'https://images.unsplash.com/photo-1506015391300-4802dc74de2e?w=600&q=80'    # Wheel alloy spacers spacer
}

# Categories header photos
CAT_IMAGE_URLS = {
    'Performance Parts': 'https://images.unsplash.com/photo-1616788494707-ec28f08d05a1?w=600&q=80',
    'Exterior Accessories': 'https://images.unsplash.com/photo-1503376780353-7e6692767b70?w=600&q=80',
    'Interior Accessories': 'https://images.unsplash.com/photo-1617814076367-b759c7d7e738?w=600&q=80',
    'Lighting': 'https://images.unsplash.com/photo-1546518071-fddcdda754ac?w=600&q=80',
    'Audio & Multimedia': 'https://images.unsplash.com/photo-1516223725307-6f76b9ec8742?w=600&q=80',
    'Safety & Security': 'https://images.unsplash.com/photo-1508962914676-134849a727f0?w=600&q=80',
    'Car Care': 'https://images.unsplash.com/photo-1607860108855-64acf2078ed9?w=600&q=80',
    'Electrical': 'https://images.unsplash.com/photo-1620223438218-c2b647f525bf?w=600&q=80',
    'Utility & Travel': 'https://images.unsplash.com/photo-1533473359331-0135ef1b58bf?w=600&q=80',
    'Wheels & Tyres': 'https://images.unsplash.com/photo-1549399542-7e3f8b79c341?w=600&q=80'
}

def download_product_image(url, filename, fallback_color="#00f0ff", fallback_text="Item"):
    """
    Downloads product photos from Unsplash, falling back to a PIL generated image on error.
    """
    try:
        print(f"Downloading real photo: {url}...")
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            return ContentFile(response.content, name=filename)
    except Exception as e:
        print(f"Download failed: {e}. Generating placeholder fallback...")
        
    # Pillow fallback graphic
    from PIL import Image, ImageDraw
    img = Image.new('RGB', (600, 450), color='#161c24')
    draw = ImageDraw.Draw(img)
    draw.rectangle([10, 10, 590, 440], outline=fallback_color, width=3)
    draw.text((40, 200), fallback_text, fill="#ffffff")
    
    img_byte_arr = io.BytesIO()
    img.save(img_byte_arr, format='PNG')
    img_byte_arr.seek(0)
    return ContentFile(img_byte_arr.read(), name=filename)

def load_data():
    print("Clearing existing database records for fresh reload...")
    Payment.objects.all().delete()
    OrderItem.objects.all().delete()
    Order.objects.all().delete()
    Review.objects.all().delete()
    Notification.objects.all().delete()
    Product.objects.all().delete()
    Category.objects.all().delete()

    # Clear old physical files in media folder to prevent Django suffixing names e.g., _p0t9R0y.png
    import shutil
    from django.conf import settings
    media_prod_dir = os.path.join(settings.MEDIA_ROOT, 'products')
    media_cat_dir = os.path.join(settings.MEDIA_ROOT, 'categories')
    if os.path.exists(media_prod_dir):
        shutil.rmtree(media_prod_dir)
    if os.path.exists(media_cat_dir):
        shutil.rmtree(media_cat_dir)
        
    os.makedirs(media_prod_dir, exist_ok=True)
    os.makedirs(media_cat_dir, exist_ok=True)

    print("Setting up sample e-commerce data for GM Motors Accessories...")

    # 1. Create staff admin and standard user
    admin_user, created = User.objects.get_or_create(
        username='admin',
        email='admin@gmmotors.com',
        defaults={'is_staff': True, 'is_superuser': True}
    )
    if created or admin_user:
        admin_user.set_password('adminpass')
        admin_user.save()
        print("Superuser ready: admin / adminpass")

    standard_user, created = User.objects.get_or_create(
        username='driver',
        email='driver@gmail.com'
    )
    if created or standard_user:
        standard_user.set_password('driverpass')
        standard_user.save()
        
        # Edit profile address
        profile = standard_user.profile
        profile.phone = "9876543210"
        profile.address = "Flat 101, Track Side Apartments, Racing Ring Road"
        profile.city = "Chennai"
        profile.state = "Tamil Nadu"
        profile.zip_code = "600001"
        profile.save()
        print("Standard User ready: driver / driverpass")

    # 2. Categories Creation
    categories_spec = [
        ('Performance Parts', 'fa-gauge-simple-high', '#1c2833', 'Superchargers, Turbochargers, cold air intakes, clutches, performance filters.'),
        ('Exterior Accessories', 'fa-car-side', '#ff5733', 'Spoilers, alloy rims, custom car wraps, window tinting, mud flaps, door visors.'),
        ('Interior Accessories', 'fa-couch', '#1f618d', 'Premium seat covers, steering wheel covers, 7D floor mats, sun shades, dashboard covers.'),
        ('Lighting', 'fa-lightbulb', '#6c3483', 'Interior ambient lights, underbody glowing lights, LED headlights, fog lamps, DRLs.'),
        ('Audio & Multimedia', 'fa-compact-disc', '#117a65', 'Android touch stereos, dashboard cameras, subwoofers, reverse cameras, speakers.'),
        ('Safety & Security', 'fa-shield-halved', '#c0392b', 'TPMS sensor kits, parking sensors, emergency hammers, fire extinguishers, first aid.'),
        ('Car Care', 'fa-soap', '#2980b9', 'Ceramic coatings, premium wax polishes, car shampoo, dashboard cleaner, vacuum cleaners.'),
        ('Electrical', 'fa-bolt', '#f1c40f', 'Heavy duty car batteries, portable jump starters, smart battery chargers, power inverters.'),
        ('Utility & Travel', 'fa-suitcase', '#d35400', 'Cargo roof racks, trunk organizers, bike carriers, cargo nets, towing hooks.'),
        ('Wheels & Tyres', 'fa-circle-notch', '#7f8c8d', 'Performance track tyres, all-terrain tyres, alloy wheel spacers, wheel covers, inflators.')
    ]

    cats = {}
    for name, icon, color_hex, desc in categories_spec:
        cat = Category.objects.create(
            name=name,
            description=desc,
            icon_class=icon
        )
        # Download real photo for category
        cat_url = CAT_IMAGE_URLS.get(name)
        img_file = download_product_image(cat_url, f"cat_{cat.slug}.png", fallback_color=color_hex, fallback_text=name)
        cat.image.save(f"cat_{cat.slug}.png", img_file, save=True)
        print(f"Category created: {name}")
        cats[name] = cat

    # 3. Products Spec
    products_spec = [
        # Performance Parts
        ('Garrett Stage-2 Twin Turbocharger Kit', 'PERF-TURB-01', 'Performance Parts', 85000.00, 78000.00, 3, True, 'Performance Parts', 'High-performance Garrett ball bearing twin turbocharger system engineered for maximum boost response.'),
        ('Stage 2 ECU Tuning Module', 'PERF-ECU-02', 'Performance Parts', 24900.00, 21999.00, 10, True, 'Performance Parts', 'Custom programmed engine mapping plug-and-play tuning module offering up to 25% horsepower gains.'),
        
        # Exterior Accessories
        ('Carbon Fiber Rear spoiler Wing', 'EXT-SPO-01', 'Exterior Accessories', 18500.00, 16999.00, 7, True, 'Exterior Accessories', 'Racing carbon fiber bootlid wing spoiler adding downforce and premium sports aesthetics.'),
        ('Luxury Carbon Fiber Car Wrap Roll', 'EXT-WRP-02', 'Exterior Accessories', 9500.00, 8500.00, 15, False, 'Exterior Accessories', 'Bubble-free 3D texture dry carbon fiber vinyl wrap roll for full or partial exterior panels.'),
        
        # Interior Accessories
        ('Custom-Fit Premium Leatherette Seat Covers', 'INT-SEC-01', 'Interior Accessories', 15000.00, 12500.00, 12, True, 'Interior Accessories', 'Fully customized double-stitched breathable faux-leather premium front and rear seat covers.'),
        ('7D All-Weather Heavy Duty Floor Mats', 'INT-MAT-02', 'Interior Accessories', 5200.00, 4800.00, 20, False, 'Interior Accessories', 'Custom-fit waterproof diamond stitched floor protection mats with removable noodle coils.'),
        
        # Lighting
        ('Dynamic Syncing Ambient LED Light Kit', 'LGT-AMB-01', 'Lighting', 4500.00, 3500.00, 30, True, 'Lighting', 'App-controlled Bluetooth multi-color interior neon ambient lighting syncing to dashboard music rhythms.'),
        ('High-Intensity Philips LED Headlight Bulbs H7', 'LGT-LED-02', 'Lighting', 6500.00, 5800.00, 25, False, 'Lighting', 'Ultinon LED conversion bulbs delivering crisp 6000K daylight beam patterns without glare.'),
        
        # Audio & Multimedia
        ('9-inch Android 12 Touchscreen Stereo Display', 'AUD-STR-01', 'Audio & Multimedia', 19000.00, 16999.00, 8, True, 'Audio & Multimedia', 'Double-din stereo dashboard display featuring Apple CarPlay, Android Auto, and GPS Navigation.'),
        ('4K Dual Lens Smart Dash Camera System', 'AUD-CAM-02', 'Audio & Multimedia', 12500.00, 9999.00, 6, True, 'Audio & Multimedia', 'Front & Rear dual Recording dashboard camera with G-Sensor, parking monitor, and loop recording.'),
        ('JBL Club Coaxial Car Speakers', 'AUD-SPK-03', 'Audio & Multimedia', 5500.00, 4999.00, 15, True, 'Audio & Multimedia', 'High-performance 6.5-inch coaxial car speakers from JBL delivering deep bass and clear highs.'),
        
        # Safety & Security
        ('Digital Tire Pressure Monitoring System (TPMS)', 'SAF-TPM-01', 'Safety & Security', 4800.00, 3999.00, 15, False, 'Safety & Security', 'Wireless solar-powered external TPMS sensors delivering real-time pressure & temp values.'),
        ('Car Safety Kit (Extinguisher + Hammer + Triangle)', 'SAF-KIT-02', 'Safety & Security', 2500.00, 1999.00, 40, False, 'Safety & Security', 'Essential emergency rescue bundle including fire extinguisher, reflective triangle, and glass hammer.'),
        
        # Car Care
        ('Meguiars Ceramic Coating Detailing Kit', 'CAR-CER-01', 'Car Care', 8200.00, 6999.00, 10, True, 'Car Care', 'Professional grade hybrid ceramic liquid wax kit offering water-beading paint protection.'),
        ('Premium High-Power Car Vacuum Cleaner', 'CAR-VAC-02', 'Car Care', 3200.00, 2699.00, 18, False, 'Car Care', 'Handheld 12V 120W dry & wet car interior dust cleaner with extension hose and HEPA filter.'),
        
        # Electrical
        ('Heavy-Duty Portable Car Jump Starter Powerbank', 'ELE-JMP-01', 'Electrical', 7500.00, 5999.00, 12, True, 'Electrical', '12000mAh portable battery pack jump starter for petrol and diesel engines with emergency LED torch.'),
        ('Exide Mileage 12V Car Battery', 'ELE-BAT-02', 'Electrical', 5800.00, 5200.00, 5, False, 'Electrical', 'Maintenance-free Exide car battery backed with 48 months warranty for passenger cars.'),
        
        # Utility & Travel
        ('Aerodynamic Hard Shell Cargo Roof Box 320L', 'UTL-BOX-01', 'Utility & Travel', 22000.00, 19500.00, 4, True, 'Utility & Travel', 'Waterproof roof-mounted cargo box luggage storage complete with lockable security clamp brackets.'),
        ('Foldable Multi-Pocket Trunk Organizer Bag', 'UTL-ORG-02', 'Utility & Travel', 1800.00, 1399.00, 50, False, 'Utility & Travel', 'Collapsible heavy-duty oxford trunk storage box with straps, divider panels, and mesh pockets.'),
        
        # Wheels & Tyres
        ('Michelin Pilot Sport 5 Tyres 205/55 R16', 'WHL-TYR-01', 'Wheels & Tyres', 9800.00, 8900.00, 16, True, 'Wheels & Tyres', 'Ultra-high-performance road tyre built for excellent cornering grip, wet braking, and long tread life.'),
        ('Forged Alloy Wheel Spacers 20mm (Set of 4)', 'WHL-SPC-02', 'Wheels & Tyres', 6200.00, 5500.00, 10, False, 'Wheels & Tyres', 'Hubcentric wheel spacers set engineered to widen wheel stance for stable driving curves.')
    ]

    prods = {}
    for name, sku, cat_name, price, d_price, stock, feat, label_txt, desc in products_spec:
        prod = Product.objects.create(
            name=name,
            sku=sku,
            category=cats[cat_name],
            description=desc,
            price=price,
            discount_price=d_price,
            stock=stock,
            is_featured=feat
        )
        
        # Get real photo URL mapping
        photo_url = IMAGE_URLS.get(sku)
        img_file = download_product_image(photo_url, f"prod_{prod.slug}.png", fallback_color="#00f0ff", fallback_text=name)
        
        # Save exact filename (directory is empty, so no suffixes will be appended!)
        prod.image.save(f"prod_{prod.slug}.png", img_file, save=True)
        print(f"Product catalogued: {name} -> {prod.image.name}")
        prods[name] = prod

    # 4. Reviews
    Review.objects.create(
        product=prods['Garrett Stage-2 Twin Turbocharger Kit'],
        user=standard_user,
        rating=5,
        comment="Absolutely changes the game. Installed this on my build and dyno results went up by 115 HP! Pure boost heaven."
    )
    Review.objects.create(
        product=prods['Dynamic Syncing Ambient LED Light Kit'],
        user=standard_user,
        rating=4,
        comment="Awesome lights, colors are very vibrant. The mobile app sync is clean, music sync mode is so much fun during night cruises."
    )
    Review.objects.create(
        product=prods['Michelin Pilot Sport 5 Tyres 205/55 R16'],
        user=admin_user,
        rating=5,
        comment="Incredible wet weather grip. Road noise is virtually zero. Recommended upgrade for any performance street sedan."
    )
    print("Sample user reviews populated.")

    # 5. Simulated Orders to build admin sales graphs
    # Order 1 (Paid)
    order1 = Order.objects.create(
        user=standard_user,
        order_number="GM8F2B8D21",
        shipping_name="John Driver",
        shipping_phone="9876543210",
        shipping_address="Track Side Apts, Lane 4",
        shipping_city="Chennai",
        shipping_state="Tamil Nadu",
        shipping_zip_code="600001",
        total_amount=78000.00,
        discount_amount=0.00,
        final_amount=92190.00, # with 18% tax
        status='Confirmed',
        payment_status='Paid'
    )
    OrderItem.objects.create(
        order=order1,
        product=prods['Garrett Stage-2 Twin Turbocharger Kit'],
        price=78000.00,
        quantity=1
    )
    Payment.objects.create(
        order=order1,
        payment_method='Razorpay',
        transaction_id='pay_mock_112233',
        amount=92190.00,
        status='Success'
    )

    # Order 2 (Paid)
    order2 = Order.objects.create(
        user=standard_user,
        order_number="GM9A12B890",
        shipping_name="John Driver",
        shipping_phone="9876543210",
        shipping_address="Track Side Apts, Lane 4",
        shipping_city="Chennai",
        shipping_state="Tamil Nadu",
        shipping_zip_code="600001",
        total_amount=9000.00,
        discount_amount=1800.00, # 20% off
        final_amount=8646.00,
        status='Delivered',
        payment_status='Paid'
    )
    OrderItem.objects.create(
        order=order2,
        product=prods['Dynamic Syncing Ambient LED Light Kit'],
        price=3500.00,
        quantity=1
    )
    OrderItem.objects.create(
        order=order2,
        product=prods['Forged Alloy Wheel Spacers 20mm (Set of 4)'],
        price=5500.00,
        quantity=1
    )
    Payment.objects.create(
        order=order2,
        payment_method='UPI',
        transaction_id='upi-ref-77889900',
        amount=8646.00,
        status='Success'
    )
    print("Sample orders and payments logged.")

    # Send Notification to Standard User
    Notification.objects.create(
        user=standard_user,
        title="Garage Account Configured!",
        message="Your garage is fully loaded with 10 collections of premium automotive parts. Get your vehicle ready!"
    )

    print("Sample database loading sequence completed successfully!")

if __name__ == '__main__':
    load_data()
