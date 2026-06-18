# python manage.py seed_catalog

from django.core.management.base import BaseCommand

from catalog.models import (
    Category,
    ProductAttribute,
    ProductAttributeOption,
    ProductCollection,
)


class Command(BaseCommand):
    """
    Default categories, attributes, and collections seed kore footwear site er jonno.

    Usage:
        python manage.py seed_catalog

    Eta safe vabe baar baar run kora jay (get_or_create use kore), tai
    already existing data duplicate hobe na.

    Note:
    ProductAttributeValue (jemon "Size: 42" ba "Color: Black") protyek
    product/variant er sathe free-text hisebe direct link thake -- eta
    ekta master/dropdown list na. Color hex code ar consistent size/gender
    reference er jonno ekta alada ProductAttributeOption table use kora
    hoy, jeta ei command e seed kora hoy. Variant create korar somoy
    apnake niche deya exact spelling/casing use korte hobe (e.g. shobshomoy
    "Black", "black" na), tahole hex code ar filter thik moto match korbe.
    """

    help = "Seed default footwear categories, attributes, attribute options, and collections."

    def handle(self, *args, **options):
        self.seed_categories()
        self.seed_attributes()
        self.seed_attribute_options()
        self.seed_collections()
        self.stdout.write(self.style.SUCCESS("Catalog seed data ready."))

    def seed_categories(self):
        self.stdout.write("Seeding categories...")

        category_tree = {
            "Men's Shoes": [
                "Men's Sneakers",
                "Men's Formal Shoes",
                "Men's Loafers",
                "Men's Sandals",
            ],
            "Women's Shoes": [
                "Women's Sneakers",
                "Women's Heels",
                "Women's Flats",
                "Women's Sandals",
            ],
            "Kids Shoes": [
                "Boys Shoes",
                "Girls Shoes",
            ],
        }

        sort_order = 0

        for parent_name, children in category_tree.items():
            parent, created = Category.objects.get_or_create(
                name=parent_name,
                defaults={
                    "slug": self.slugify_name(parent_name),
                    "is_active": True,
                    "sort_order": sort_order,
                },
            )
            self.report(parent_name, created)
            sort_order += 1

            child_sort_order = 0

            for child_name in children:
                _, child_created = Category.objects.get_or_create(
                    name=child_name,
                    defaults={
                        "slug": self.slugify_name(child_name),
                        "parent": parent,
                        "is_active": True,
                        "sort_order": child_sort_order,
                    },
                )
                self.report(f"  - {child_name}", child_created)
                child_sort_order += 1

    def seed_attributes(self):
        self.stdout.write("Seeding attributes...")

        attributes = [
            {"name": "Size", "is_filterable": True, "sort_order": 0},
            {"name": "Color", "is_filterable": True, "sort_order": 1},
            {"name": "Gender", "is_filterable": True, "sort_order": 2},
            {"name": "Sole Type", "is_filterable": False, "sort_order": 3},
            {"name": "Brand", "is_filterable": True, "sort_order": 4},
        ]

        for attribute_data in attributes:
            _, created = ProductAttribute.objects.get_or_create(
                name=attribute_data["name"],
                defaults={
                    "slug": self.slugify_name(attribute_data["name"]),
                    "is_filterable": attribute_data["is_filterable"],
                    "sort_order": attribute_data["sort_order"],
                },
            )
            self.report(attribute_data["name"], created)

    def seed_attribute_options(self):
        self.stdout.write("Seeding attribute options (sizes, colors, gender)...")

        colors = [
            ("Black", "#000000"),
            ("White", "#FFFFFF"),
            ("Brown", "#8B4513"),
            ("Tan", "#D2B48C"),
            ("Navy Blue", "#001F54"),
            ("Grey", "#808080"),
            ("Red", "#DC2626"),
            ("Maroon", "#800000"),
            ("Beige", "#F5F5DC"),
            ("Olive", "#6B8E23"),
            ("Pink", "#FFC0CB"),
            ("Multicolor", ""),
        ]

        sizes = [
            "28", "29", "30", "31", "32", "33", "34", "35",
            "36", "37", "38", "39", "40", "41", "42", "43", "44", "45", "46",
        ]

        genders = ["Men", "Women", "Unisex", "Kids"]

        self.seed_options_for_attribute("Color", colors)
        self.seed_options_for_attribute("Size", [(size, "") for size in sizes])
        self.seed_options_for_attribute("Gender", [(gender, "") for gender in genders])

    def seed_options_for_attribute(self, attribute_name, value_hex_pairs):
        attribute = ProductAttribute.objects.filter(name=attribute_name).first()

        if attribute is None:
            self.stdout.write(
                self.style.WARNING(
                    f"  Skipped options for '{attribute_name}': attribute not found. "
                    f"Run seed_attributes first."
                )
            )
            return

        for sort_order, (value, hex_code) in enumerate(value_hex_pairs):
            _, created = ProductAttributeOption.objects.get_or_create(
                attribute=attribute,
                value=value,
                defaults={
                    "hex_code": hex_code,
                    "sort_order": sort_order,
                },
            )
            label = f"{attribute_name}: {value}" + (f" ({hex_code})" if hex_code else "")
            self.report(f"  - {label}", created)

    def seed_collections(self):
        self.stdout.write("Seeding collections...")

        collections = [
            "New Arrivals",
            "Best Sellers",
            "Summer Collection",
            "Sale",
        ]

        for index, name in enumerate(collections):
            _, created = ProductCollection.objects.get_or_create(
                name=name,
                defaults={
                    "slug": self.slugify_name(name),
                    "is_active": True,
                    "sort_order": index,
                },
            )
            self.report(name, created)

    def slugify_name(self, name):
        from django.utils.text import slugify

        return slugify(name)

    def report(self, label, created):
        if created:
            self.stdout.write(self.style.SUCCESS(f"  Created: {label}"))
        else:
            self.stdout.write(f"  Already exists: {label}")