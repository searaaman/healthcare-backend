from rest_framework import serializers

from .models import Doctor


class DoctorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Doctor
        fields = ["id", "name", "specialization", "email", "phone", "experience_years", "created_by", "created_at", "updated_at"]
        read_only_fields = ["created_by"]

    def validate_email(self, value):
        return value.lower()
