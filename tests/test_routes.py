"""
Account API Service Test Suite

Test cases can be run with the following:
  nosetests -v --with-spec --spec-color
  coverage report -m
"""
import os
import logging
from unittest import TestCase
from tests.factories import AccountFactory
from service.common import status  # HTTP Status Codes
from service.models import db, Account, init_db
from service.routes import app
from service import talisman

DATABASE_URI = os.getenv(
    "DATABASE_URI", "postgresql://postgres:postgres@localhost:5432/postgres"
)

BASE_URL = "/accounts"


######################################################################
#  T E S T   C A S E S
######################################################################
class TestAccountService(TestCase):
    """Account Service Tests"""

    @classmethod
    def setUpClass(cls):
        """Run once before all tests"""
        app.config["TESTING"] = True
        app.config["DEBUG"] = False
        app.config["SQLALCHEMY_DATABASE_URI"] = DATABASE_URI
        app.logger.setLevel(logging.CRITICAL)
        init_db(app)

    @classmethod
    def tearDownClass(cls):
        """Runs once before test suite"""

    def setUp(self):
        """Runs before each test"""
        db.session.query(Account).delete()  # clean up the last tests
        db.session.commit()

        talisman.force_https = False
        self.client = app.test_client()

    def tearDown(self):
        """Runs once after each test case"""
        db.session.remove()

    ######################################################################
    #  H E L P E R   M E T H O D S
    ######################################################################

    def _create_accounts(self, count):
        """Factory method to create accounts in bulk"""
        accounts = []
        for _ in range(count):
            account = AccountFactory()
            response = self.client.post(BASE_URL, json=account.serialize())
            self.assertEqual(
                response.status_code,
                status.HTTP_201_CREATED,
                "Could not create test Account",
            )
            new_account = response.get_json()
            account.id = new_account["id"]
            accounts.append(account)
        return accounts

    ######################################################################
    #  A C C O U N T   T E S T   C A S E S
    ######################################################################

    def test_index(self):
        """It should get 200_OK from the Home Page"""
        response = self.client.get("/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_health(self):
        """It should be healthy"""
        resp = self.client.get("/health")
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertEqual(data["status"], "OK")

    def test_create_account(self):
        """It should Create a new Account"""
        account = AccountFactory()
        response = self.client.post(
            BASE_URL,
            json=account.serialize(),
            content_type="application/json"
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        # Make sure location header is set
        location = response.headers.get("Location", None)
        self.assertIsNotNone(location)
        self.assertTrue(location.endswith(f"/accounts/{response.get_json()['id']}"))

        # Check the data is correct
        new_account = response.get_json()
        self.assertEqual(new_account["name"], account.name)
        self.assertEqual(new_account["email"], account.email)
        self.assertEqual(new_account["address"], account.address)
        self.assertEqual(new_account["phone_number"], account.phone_number)
        self.assertEqual(new_account["date_joined"], str(account.date_joined))

    def test_bad_request(self):
        """It should not Create an Account when sending the wrong data"""
        response = self.client.post(BASE_URL, json={"name": "not enough data"})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_unsupported_media_type(self):
        """It should not Create an Account when sending the wrong media type"""
        account = AccountFactory()
        response = self.client.post(
            BASE_URL,
            json=account.serialize(),
            content_type="test/html"
        )
        self.assertEqual(response.status_code, status.HTTP_415_UNSUPPORTED_MEDIA_TYPE)

    def test_list_accounts(self):
        """It should list all accounts, including an empty collection."""
        result = self.client.get(BASE_URL)
        self.assertEqual(result.status_code, 200)
        self.assertEqual(result.get_json(), [])
        accounts = self._create_accounts(3)
        result = self.client.get(BASE_URL)
        self.assertEqual(result.status_code, 200)
        self.assertEqual({item["id"] for item in result.get_json()},
                         {account.id for account in accounts})

    def test_read_account(self):
        """It should read an account by id."""
        account = self._create_accounts(1)[0]
        result = self.client.get(f"{BASE_URL}/{account.id}")
        self.assertEqual(result.status_code, 200)
        self.assertEqual(result.get_json(), account.serialize())

    def test_read_missing_account(self):
        """It should return 404 for a missing account."""
        result = self.client.get(f"{BASE_URL}/99999999")
        self.assertEqual(result.status_code, 404)

    def test_update_account(self):
        """It should update and persist an account."""
        account = self._create_accounts(1)[0]
        body = account.serialize()
        body["name"] = "Updated Customer"
        body["id"] = account.id + 100
        result = self.client.put(f"{BASE_URL}/{account.id}", json=body)
        self.assertEqual(result.status_code, 200)
        self.assertEqual(result.get_json()["id"], account.id)
        self.assertEqual(result.get_json()["name"], body["name"])
        result = self.client.get(f"{BASE_URL}/{account.id}")
        self.assertEqual(result.get_json()["name"], body["name"])

    def test_update_missing_account(self):
        """It should return 404 when updating a missing account."""
        result = self.client.put(f"{BASE_URL}/99999999", json=AccountFactory().serialize())
        self.assertEqual(result.status_code, 404)

    def test_update_invalid_account(self):
        """It should reject invalid updates without changing the record."""
        account = self._create_accounts(1)[0]
        result = self.client.put(f"{BASE_URL}/{account.id}", json={"name": "Incomplete"})
        self.assertEqual(result.status_code, 400)
        self.assertEqual(self.client.get(f"{BASE_URL}/{account.id}").get_json(),
                         account.serialize())

    def test_delete_account(self):
        """It should delete an account and return 204."""
        account = self._create_accounts(1)[0]
        result = self.client.delete(f"{BASE_URL}/{account.id}")
        self.assertEqual(result.status_code, 204)
        self.assertEqual(result.data, b"")
        self.assertEqual(self.client.get(f"{BASE_URL}/{account.id}").status_code, 404)
        self.assertEqual(self.client.delete(f"{BASE_URL}/{account.id}").status_code, 204)

    def test_list_accounts_by_name(self):
        """It should optionally filter accounts by name."""
        self._create_accounts(2)
        account = self._create_accounts(1)[0]
        result = self.client.get(BASE_URL, query_string={"name": account.name})
        self.assertEqual(result.status_code, 200)
        self.assertTrue(all(item["name"] == account.name for item in result.get_json()))
        self.assertIn(account.id, [item["id"] for item in result.get_json()])

    def test_create_invalid_date(self):
        """It should reject invalid dates."""
        data = AccountFactory().serialize()
        data["date_joined"] = "invalid-date"
        self.assertEqual(self.client.post(BASE_URL, json=data).status_code, 400)

    def test_create_without_optional_fields(self):
        """It should accept omitted phone number and joined date."""
        data = AccountFactory().serialize()
        data.pop("phone_number")
        data.pop("date_joined")
        response = self.client.post(BASE_URL, json=data)
        self.assertEqual(response.status_code, 201)
        self.assertIsNone(response.get_json()["phone_number"])

    def test_create_non_object(self):
        """It should reject a JSON value that is not an account object."""
        self.assertEqual(self.client.post(BASE_URL, json=[]).status_code, 400)

    def test_json_with_charset(self):
        """It should support a JSON media type with charset parameters."""
        response = self.client.post(
            BASE_URL, json=AccountFactory().serialize(),
            content_type="application/json; charset=utf-8"
        )
        self.assertEqual(response.status_code, 201)

    def test_method_not_allowed(self):
        """It should reject an unsupported method."""
        self.assertEqual(self.client.patch(BASE_URL).status_code, 405)

    def test_security_headers(self):
        """It should return Talisman security headers."""
        response = self.client.get("/")
        self.assertEqual(response.headers.get("X-Frame-Options"), "SAMEORIGIN")
        self.assertEqual(response.headers.get("X-Content-Type-Options"), "nosniff")
        self.assertIn("default-src", response.headers["Content-Security-Policy"])

    def test_cors(self):
        """It should allow the configured browser origin and preflight."""
        origin = "https://example.test"
        response = self.client.get(BASE_URL, headers={"Origin": origin})
        self.assertEqual(response.headers.get("Access-Control-Allow-Origin"), origin)
        response = self.client.options(BASE_URL, headers={
            "Origin": origin, "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "Content-Type",
        })
        self.assertEqual(response.status_code, 200)
        self.assertIn("POST", response.headers.get("Access-Control-Allow-Methods", ""))
        self.assertNotIn("Access-Control-Allow-Credentials", response.headers)

    def test_https_redirect(self):
        """It should redirect HTTP when HTTPS is required."""
        talisman.force_https = True
        try:
            response = self.client.get("/", base_url="http://localhost")
            self.assertIn(response.status_code, (301, 302))
            self.assertTrue(response.headers["Location"].startswith("https://"))
        finally:
            talisman.force_https = False

    def test_error_handler(self):
        """It should format internal errors without exposing internals."""
        from service.common.error_handlers import internal_server_error
        with app.test_request_context("/"):
            response, code = internal_server_error("private diagnostic")
            self.assertEqual(code, 500)
            self.assertNotIn("private diagnostic", response.get_data(as_text=True))
