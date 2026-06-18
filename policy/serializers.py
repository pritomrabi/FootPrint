from rest_framework import serializers

from .models import PolicyPage, PolicySection


class PolicySectionSerializer(serializers.ModelSerializer):
    id = serializers.CharField(source="section_id", read_only=True)
    list = serializers.SerializerMethodField()

    class Meta:
        model = PolicySection
        fields = [
            "id",
            "title",
            "content",
            "list",
            "sort_order",
        ]

    def get_list(self, obj):
        return obj.get_list()


class PolicyLinkSerializer(serializers.ModelSerializer):
    label = serializers.CharField(source="display_label", read_only=True)
    href = serializers.SerializerMethodField()

    class Meta:
        model = PolicyPage
        fields = [
            "id",
            "label",
            "slug",
            "href",
            "sort_order",
        ]

    def get_href(self, obj):
        return f"/policies/{obj.slug}"


class PolicyPageSerializer(serializers.ModelSerializer):
    lastUpdated = serializers.DateField(source="last_updated", read_only=True)
    sections = serializers.SerializerMethodField()
    cta = serializers.SerializerMethodField()

    class Meta:
        model = PolicyPage
        fields = [
            "id",
            "title",
            "slug",
            "nav_label",
            "eyebrow",
            "description",
            "intro_note",
            "lastUpdated",
            "sections",
            "cta",
        ]

    def get_sections(self, obj):
        sections = obj.sections.filter(is_active=True).order_by("sort_order", "id")
        return PolicySectionSerializer(sections, many=True).data

    def get_cta(self, obj):
        if not obj.cta_title and not obj.cta_description:
            return None

        return {
            "title": obj.cta_title,
            "description": obj.cta_description,
            "primaryLabel": obj.cta_primary_label or "Contact support",
            "primaryHref": obj.cta_primary_href or "/contact",
            "secondaryLabel": obj.cta_secondary_label or "Continue shopping",
            "secondaryHref": obj.cta_secondary_href or "/shop",
        }


class PolicyBootstrapSerializer(serializers.Serializer):
    links = PolicyLinkSerializer(many=True)
    policies = PolicyPageSerializer(many=True)