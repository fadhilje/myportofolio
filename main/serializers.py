from django.utils.html import strip_tags
from rest_framework import serializers

import re

from main.models import Education, Project, Experience, Skills

class ProjectSerializer(serializers.ModelSerializer):
    star_count = serializers.SerializerMethodField()
    is_starred = serializers.SerializerMethodField()
    starred_by_names = serializers.SerializerMethodField()

    class Meta:
        model = Project
        fields =[
            "id", "title", "description", "tech_stack",
            "project_url", "project_image_url", "star_count",
            "is_starred", "starred_by_names",
        ]
        read_only_fields = ["id"]

    def validate_title(self, value):
        value = strip_tags(value).strip()
        if not value:
            raise serializers.ValidationError("Title cannot be empty")
        return value

    def validate_description(self, value):
        return strip_tags(value)

    def validate_tech_stack(self, value):
        return strip_tags(value)

    def get_star_count(self, obj):
        return obj.starred_by.count()

    def get_is_starred(self, obj):
        request = self.context.get("request")
        if request is None or not request.user.is_authenticated:
            return False
        return request.user in obj.starred_by.all()

    def get_starred_by_names(self, obj):
        return ",".join(user.username for user in obj.starred_by.all())

class ExperienceSerializer(serializers.ModelSerializer):
    category_display = serializers.CharField(
        source="get_category_display", read_only=True,
    )
    is_ongoing = serializers.BooleanField(read_only=True)
    star_count = serializers.SerializerMethodField()
    is_starred = serializers.SerializerMethodField()
 
    class Meta:
        model = Experience
        fields = [
            "id", "title", "description", "category", "category_display",
            "thumbnail", "started_at", "ended_at", "is_ongoing",
            "star_count", "is_starred",
        ]
        read_only_fields = ["id", "started_at"]
 
    def validate_title(self, value):
        value = strip_tags(value).strip()
        if not value:
            raise serializers.ValidationError(
                "Judul tidak boleh kosong atau hanya berisi tag HTML."
            )
        return value
 
    def validate_description(self, value):
        value = strip_tags(value).strip()
        if not value:
            raise serializers.ValidationError(
                "Deskripsi tidak boleh kosong atau hanya berisi tag HTML."
            )
        return value
 
    def get_star_count(self, obj):
        return len(obj.starred_by.all())
 
    def get_is_starred(self, obj):
        request = self.context.get("request")
        if request is None or not request.user.is_authenticated:
            return False
        return any(user.pk == request.user.pk for user in obj.starred_by.all())

class SkillSerializer(serializers.ModelSerializer):
    category_display = serializers.CharField(
        source="get_category_display", read_only=True,
    )

    class Meta:
        model = Skills
        fields = [
            "id", "name", "proficiency", "category", "category_display",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]

    def validate_name(self, value):
        value = strip_tags(value).strip()
        if not value:
            raise serializers.ValidationError(
                "Nama skill tidak boleh kosong atau hanya berisi tag HTML."
            )
        return value

    def validate_proficiency(self, value):
        if value < 0 or value > 100:
            raise serializers.ValidationError(
                "Proficiency harus di antara 0 dan 100."
            )
        return value


class EducationSerializer(serializers.ModelSerializer):
    level_display = serializers.CharField(
        source="get_level_display", read_only=True,
    )
    is_ongoing = serializers.BooleanField(read_only=True)

    class Meta:
        model = Education
        fields = [
            "id", "institution", "level", "level_display", "major",
            "start_date", "end_date", "is_ongoing", "gpa", "activities",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]

    def _clean_required_text(self, value, field_name):
        value = strip_tags(value).strip()
        if not value:
            raise serializers.ValidationError(
                f"{field_name} tidak boleh kosong atau hanya berisi tag HTML."
            )
        return value

    def validate_institution(self, value):
        return self._clean_required_text(value, "Nama institusi")

    def validate_major(self, value):
        return self._clean_required_text(value, "Jurusan/Program studi")

    def validate_activities(self, value):
        return strip_tags(value).strip()

    def validate_gpa(self, value):
        value = value.strip().replace(",", ".")
        if value == "-":
            return value
        if not re.fullmatch(r"\d(\.\d{1,2})?", value) or float(value) > 4:
            raise serializers.ValidationError(
                'IPK harus angka 0.00 - 4.00 atau "-".'
            )
        return value

    def validate(self, attrs):
        start = attrs.get("start_date", getattr(self.instance, "start_date", None))
        end = attrs.get("end_date", getattr(self.instance, "end_date", None))
        if start and end and end < start:
            raise serializers.ValidationError(
                {"end_date": "Tanggal selesai tidak boleh sebelum tanggal mulai."}
            )
        return attrs
