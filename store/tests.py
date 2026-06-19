from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from .models import Category, Product, Cart, CartItem

class ECommerceTestCase(TestCase):
    def setUp(self):
        # Setup testing category and product
        self.category = Category.objects.create(
            name="Performance Accessories",
            description="Upgrades for car performance"
        )
        self.product = Product.objects.create(
            name="Stage 2 ECU Remap Tune",
            sku="TUNE-ECU-01",
            category=self.category,
            description="Increase horsepower by 25%",
            price=20000.00,
            discount_price=17500.00,
            stock=5,
            image="placeholder.png"
        )

    def test_category_slug_generation(self):
        """Verifies categories automatically generate slugified tags on save."""
        self.assertEqual(self.category.slug, "performance-accessories")

    def test_product_price_and_discount(self):
        """Verifies get_price property uses discount price if available."""
        self.assertEqual(self.product.get_price, 17500.00)
        self.assertEqual(self.product.get_discount_percentage, 12) # (20000-17500)/20000 = 12.5% -> 12%

    def test_homepage_access(self):
        """Verifies storefront main page loads successfully."""
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'store/home.html')

