from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

User = get_user_model()
PATIENT = {"name": "Ravi", "date_of_birth": "1990-05-01", "gender": "M", "phone": "+919876543210"}
DOCTOR = {"name": "Meera", "specialization": "Cardiology", "email": "meera@clinic.in", "phone": "9876543210"}


class PatientIsolationTests(APITestCase):
    def setUp(self):
        self.alice = User.objects.create_user("alice@example.com", "pass", name="Alice")
        self.bob = User.objects.create_user("bob@example.com", "pass", name="Bob")
        self.client.force_authenticate(self.alice)
        self.patient_id = self.client.post("/api/patients/", PATIENT).data["id"]
        self.doctor_id = self.client.post("/api/doctors/", DOCTOR).data["id"]

    def test_other_users_patient_is_invisible(self):
        self.client.force_authenticate(self.bob)
        self.assertEqual(self.client.get("/api/patients/").data, [])
        self.assertEqual(self.client.get(f"/api/patients/{self.patient_id}/").status_code, 404)
        self.assertEqual(self.client.delete(f"/api/patients/{self.patient_id}/").status_code, 404)
        # Bob can read Alice's doctor but not edit it.
        self.assertEqual(self.client.get(f"/api/doctors/{self.doctor_id}/").status_code, 200)
        self.assertEqual(self.client.put(f"/api/doctors/{self.doctor_id}/", DOCTOR).status_code, 403)

    def test_mapping_rules(self):
        mapping = {"patient": self.patient_id, "doctor": self.doctor_id}
        self.assertEqual(self.client.post("/api/mappings/", mapping).status_code, 201)
        self.assertEqual(self.client.post("/api/mappings/", mapping).status_code, 400)  # duplicate
        self.assertEqual(len(self.client.get(f"/api/mappings/{self.patient_id}/").data), 1)

        self.client.force_authenticate(self.bob)
        self.assertEqual(self.client.post("/api/mappings/", mapping).status_code, 400)  # not Bob's patient
        self.assertEqual(self.client.get(f"/api/mappings/{self.patient_id}/").status_code, 404)

    def test_validation_errors_are_400(self):
        res = self.client.post("/api/patients/", {**PATIENT, "date_of_birth": "2999-01-01", "phone": "abc"})
        self.assertEqual(res.status_code, 400)
        self.assertIn("date_of_birth", res.data)
        self.assertIn("phone", res.data)
