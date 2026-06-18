from django.core.management.base import BaseCommand
from django.utils import timezone

from policy.models import PolicyPage, PolicySection


DEFAULT_POLICIES = [
    {
        "title": "Privacy Policy",
        "slug": "privacy-policy",
        "nav_label": "Privacy Policy",
        "sort_order": 1,
        "eyebrow": "Policies",
        "description": "Learn how Buniadi collects, uses, and protects customer information.",
        "cta_title": "Need help with privacy questions?",
        "cta_description": "Contact our support team if you have questions about your personal information or account data.",
        "sections": [
            {
                "section_id": "information-we-collect",
                "title": "Information We Collect",
                "content": "We collect information needed to process orders, provide customer support, and improve your shopping experience.",
                "list_items": [
                    "Name, phone number, email address, and delivery address.",
                    "Order details, payment method, and customer notes.",
                    "Messages you send through contact or support forms.",
                ],
            },
            {
                "section_id": "how-we-use-information",
                "title": "How We Use Your Information",
                "content": "Your information helps us confirm orders, arrange delivery, respond to support requests, and improve Buniadi services.",
                "list_items": [
                    "To process and deliver your order.",
                    "To contact you about order confirmation or delivery updates.",
                    "To provide customer support and improve our store.",
                ],
            },
            {
                "section_id": "data-protection",
                "title": "Data Protection",
                "content": "We take reasonable steps to keep customer information secure and limit access to authorized team members only.",
                "list_items": [
                    "We do not sell customer data.",
                    "We only keep information needed for business and legal purposes.",
                    "You may contact us for privacy-related questions.",
                ],
            },
        ],
    },
    {
        "title": "Terms & Conditions",
        "slug": "terms-conditions",
        "nav_label": "Terms & Conditions",
        "sort_order": 2,
        "eyebrow": "Policies",
        "description": "Read the terms that apply when you browse, order, or use Buniadi services.",
        "cta_title": "Have questions about our terms?",
        "cta_description": "Our support team can help explain order, payment, and service-related terms.",
        "sections": [
            {
                "section_id": "use-of-website",
                "title": "Use of Website",
                "content": "By using the Buniadi website, you agree to use it responsibly and provide accurate information when placing orders.",
                "list_items": [
                    "Do not submit false order information.",
                    "Do not misuse website content, images, or product details.",
                    "Prices and product availability may change without prior notice.",
                ],
            },
            {
                "section_id": "orders-and-confirmation",
                "title": "Orders & Confirmation",
                "content": "An order is confirmed after our team verifies product availability, delivery details, and payment method.",
                "list_items": [
                    "Order placement does not always guarantee stock availability.",
                    "We may contact you by phone, email, or message for confirmation.",
                    "We may cancel orders with incomplete or incorrect information.",
                ],
            },
            {
                "section_id": "product-information",
                "title": "Product Information",
                "content": "Buniadi products are handcrafted, so small variations in texture, color, size, or finish may naturally occur.",
                "list_items": [
                    "Handcrafted products may vary slightly from photos.",
                    "Natural jute texture may differ from piece to piece.",
                    "Care instructions should be followed for long-lasting use.",
                ],
            },
        ],
    },
    {
        "title": "Shipping & Returns",
        "slug": "shipping-returns",
        "nav_label": "Shipping & Returns",
        "sort_order": 3,
        "eyebrow": "Policies",
        "description": "Understand delivery, shipping timelines, return eligibility, and customer responsibilities.",
        "cta_title": "Need delivery support?",
        "cta_description": "Contact us if you need help with delivery timing, address changes, or return-related questions.",
        "sections": [
            {
                "section_id": "shipping-coverage",
                "title": "Shipping Coverage",
                "content": "Buniadi delivers selected products across Bangladesh, depending on courier availability and product size.",
                "list_items": [
                    "Delivery availability may vary by location.",
                    "Large or custom items may require extra handling time.",
                    "Our team may contact you before dispatch.",
                ],
            },
            {
                "section_id": "delivery-time",
                "title": "Delivery Time",
                "content": "Delivery time depends on location, product availability, and courier processing. Ready items are shipped after order confirmation.",
                "list_items": [
                    "Dhaka delivery may be faster than outside Dhaka.",
                    "Custom items may take longer to prepare.",
                    "Unexpected courier delays may occur.",
                ],
            },
            {
                "section_id": "return-eligibility",
                "title": "Return Eligibility",
                "content": "Return requests are reviewed based on product condition, timing, and reason for return.",
                "list_items": [
                    "Product must be unused and in original condition.",
                    "Return request should be made soon after delivery.",
                    "Customized products may not be eligible for return unless defective.",
                ],
            },
        ],
    },
    {
        "title": "Refund Policy",
        "slug": "refund-policy",
        "nav_label": "Refund Policy",
        "sort_order": 4,
        "eyebrow": "Policies",
        "description": "Learn when refunds may apply and how Buniadi handles approved refund requests.",
        "cta_title": "Need help with a refund request?",
        "cta_description": "Contact our support team with your order number and refund-related details.",
        "sections": [
            {
                "section_id": "refund-eligibility",
                "title": "Refund Eligibility",
                "content": "Refunds may be considered when an eligible return is approved or if an order cannot be fulfilled.",
                "list_items": [
                    "Refund approval depends on product condition and order status.",
                    "Damaged or incorrect items should be reported as soon as possible.",
                    "Custom orders may have limited refund eligibility.",
                ],
            },
            {
                "section_id": "refund-process",
                "title": "Refund Process",
                "content": "Once a refund is approved, our team will guide you through the next steps based on your payment method.",
                "list_items": [
                    "Cash on Delivery refunds may require manual verification.",
                    "Online payment refunds may depend on gateway processing time.",
                    "We may request order details or product photos for verification.",
                ],
            },
            {
                "section_id": "non-refundable-items",
                "title": "Non-refundable Items",
                "content": "Some items may not be refundable due to customization, usage, or hygiene and condition concerns.",
                "list_items": [
                    "Used or damaged products caused by customer handling.",
                    "Customized items made according to customer request.",
                    "Items returned without approval or required information.",
                ],
            },
        ],
    },
]


class Command(BaseCommand):
    help = "Seed default Buniadi policy pages."

    def handle(self, *args, **options):
        today = timezone.localdate()

        for policy_data in DEFAULT_POLICIES:
            sections = policy_data.pop("sections")

            policy, created = PolicyPage.objects.update_or_create(
                slug=policy_data["slug"],
                defaults={
                    **policy_data,
                    "status": PolicyPage.Status.PUBLISHED,
                    "is_active": True,
                    "last_updated": today,
                    "cta_primary_label": "Contact support",
                    "cta_primary_href": "/contact",
                    "cta_secondary_label": "Continue shopping",
                    "cta_secondary_href": "/shop",
                },
            )

            for index, section_data in enumerate(sections, start=1):
                list_items = section_data.pop("list_items", [])

                PolicySection.objects.update_or_create(
                    policy=policy,
                    section_id=section_data["section_id"],
                    defaults={
                        **section_data,
                        "list_items": "\n".join(list_items),
                        "sort_order": index,
                        "is_active": True,
                    },
                )

            self.stdout.write(
                self.style.SUCCESS(
                    f"{'Created' if created else 'Updated'} policy: {policy.title}"
                )
            )

        self.stdout.write(self.style.SUCCESS("Default policies seeded successfully."))