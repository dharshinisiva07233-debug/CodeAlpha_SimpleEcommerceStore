from django.core.management.base import BaseCommand
from shop.models import Product

DATA = """Wireless Headphones|Electronics|1999|🎧|Soft ear cushions and 30 hours of playback.
Smart Watch|Electronics|2499|⌚|Tracks steps, sleep and heart rate.
Bluetooth Speaker|Electronics|1299|🔊|Pocket size with deep bass.
Cotton T-Shirt|Fashion|399|👕|Breathable everyday cotton.
Running Shoes|Fashion|1599|👟|Light, cushioned and grippy.
Canvas Backpack|Fashion|899|🎒|Fits a 15 inch laptop.
Ceramic Mug|Home|249|☕|Holds 350 ml and is dishwasher safe.
Desk Lamp|Home|749|💡|Three brightness levels.
Indoor Plant|Home|349|🪴|Easy-care plant in a clay pot.
Notebook Set|Books|199|📓|Three ruled notebooks."""

class Command(BaseCommand):
    help = "Add sample products"
    def handle(self, *args, **kw):
        for line in DATA.splitlines():
            n, c, price, e, d = line.split("|")
            Product.objects.get_or_create(name=n, defaults=dict(category=c, price=price, emoji=e, description=d))
        self.stdout.write("Sample products added")
