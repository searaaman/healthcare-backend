from rest_framework.test import APITestCase


class AuthTests(APITestCase):
    def test_register_login_and_protected_access(self):
        res = self.client.post("/api/auth/register/", {"name": "Asha", "email": "Asha@Example.com", "password": "Str0ng!pass"})
        self.assertEqual(res.status_code, 201)
        self.assertNotIn("password", res.data)

        dup = self.client.post("/api/auth/register/", {"name": "A", "email": "asha@example.com", "password": "Str0ng!pass"})
        self.assertEqual(dup.status_code, 400)

        self.assertEqual(self.client.get("/api/patients/").status_code, 401)

        bad = self.client.post("/api/auth/login/", {"email": "asha@example.com", "password": "wrong"})
        self.assertEqual(bad.status_code, 401)

        login = self.client.post("/api/auth/login/", {"email": "asha@example.com", "password": "Str0ng!pass"})
        self.assertEqual(login.status_code, 200)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {login.data['access']}")
        self.assertEqual(self.client.get("/api/patients/").status_code, 200)
