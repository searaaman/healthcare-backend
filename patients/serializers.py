from datetime import date

from rest_framework import serializers
from rest_framework.validators import UniqueTogetherValidator

from doctors.serializers import DoctorSerializer

from .models import Patient, PatientDoctor


class PatientSerializer(serializers.ModelSerializer):
    age = serializers.SerializerMethodField()

    class Meta:
        model = Patient
        fields = ["id", "name", "date_of_birth", "age", "gender", "phone", "email", "address", "medical_history", "created_at", "updated_at"]

    def get_age(self, obj):
        today = date.today()
        dob = obj.date_of_birth
        return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))

    def validate_date_of_birth(self, value):
        if value > date.today():
            raise serializers.ValidationError("Date of birth cannot be in the future.")
        if value.year < date.today().year - 130:
            raise serializers.ValidationError("Date of birth is too far in the past.")
        return value


class MappingSerializer(serializers.ModelSerializer):
    patient = serializers.PrimaryKeyRelatedField(queryset=Patient.objects.none())
    patient_name = serializers.CharField(source="patient.name", read_only=True)
    doctor_detail = DoctorSerializer(source="doctor", read_only=True)

    class Meta:
        model = PatientDoctor
        fields = ["id", "patient", "patient_name", "doctor", "doctor_detail", "created_at"]
        validators = [
            UniqueTogetherValidator(
                queryset=PatientDoctor.objects.all(),
                fields=["patient", "doctor"],
                message="This doctor is already assigned to this patient.",
            )
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Only the user's own patients can be assigned; anyone else's looks like it doesn't exist.
        request = self.context.get("request")
        if request:
            self.fields["patient"].queryset = Patient.objects.filter(created_by=request.user)
