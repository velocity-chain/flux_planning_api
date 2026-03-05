"""
Unit tests for Scenario routes.

These tests validate the Flask route layer for the Scenario domain, using the
generated blueprint factory and mocking out the underlying service and
token/breadcrumb helpers from api_utils.
"""
import unittest
from unittest.mock import patch
from flask import Flask
from src.routes.scenario_routes import create_scenario_routes


class TestScenarioRoutes(unittest.TestCase):
    """Test cases for Scenario routes."""

    def setUp(self):
        """Set up the Flask test client and app context."""
        self.app = Flask(__name__)
        self.app.register_blueprint(
            create_scenario_routes(),
            url_prefix="/api/scenario",
        )
        self.client = self.app.test_client()

        self.mock_token = {"user_id": "test_user", "roles": ["admin"]}
        self.mock_breadcrumb = {"at_time": "sometime", "correlation_id": "correlation_ID"}

    @patch("src.routes.scenario_routes.create_flask_token")
    @patch("src.routes.scenario_routes.create_flask_breadcrumb")
    @patch("src.routes.scenario_routes.ScenarioService.create_scenario")
    @patch("src.routes.scenario_routes.ScenarioService.get_scenario")
    def test_create_scenario_success(
        self,
        mock_get_scenario,
        mock_create_scenario,
        mock_create_breadcrumb,
        mock_create_token,
    ):
        """Test POST /api/scenario for successful creation."""
        mock_create_token.return_value = self.mock_token
        mock_create_breadcrumb.return_value = self.mock_breadcrumb

        mock_create_scenario.return_value = "123"
        mock_get_scenario.return_value = {
            "_id": "123",
            "name": "test-scenario",
            "status": "active",
        }

        response = self.client.post(
            "/api/scenario",
            json={"name": "test-scenario", "status": "active"},
        )

        self.assertEqual(response.status_code, 201)
        data = response.json
        self.assertEqual(data["_id"], "123")
        mock_create_scenario.assert_called_once()
        mock_get_scenario.assert_called_once_with(
            "123", self.mock_token, self.mock_breadcrumb
        )

    @patch("src.routes.scenario_routes.create_flask_token")
    @patch("src.routes.scenario_routes.create_flask_breadcrumb")
    @patch("src.routes.scenario_routes.ScenarioService.get_scenarios")
    def test_get_scenarios_no_filter(
        self,
        mock_get_scenarios,
        mock_create_breadcrumb,
        mock_create_token,
    ):
        """Test GET /api/scenario without name filter."""
        mock_create_token.return_value = self.mock_token
        mock_create_breadcrumb.return_value = self.mock_breadcrumb

        mock_get_scenarios.return_value = {
            "items": [
                {"_id": "123", "name": "scenario1"},
                {"_id": "456", "name": "scenario2"},
            ],
            "limit": 10,
            "has_more": False,
            "next_cursor": None,
        }

        response = self.client.get("/api/scenario")

        self.assertEqual(response.status_code, 200)
        data = response.json
        self.assertIsInstance(data, dict)
        self.assertIn("items", data)
        self.assertEqual(len(data["items"]), 2)
        mock_get_scenarios.assert_called_once_with(
            self.mock_token,
            self.mock_breadcrumb,
            name=None,
            after_id=None,
            limit=10,
            sort_by="name",
            order="asc",
        )

    @patch("src.routes.scenario_routes.create_flask_token")
    @patch("src.routes.scenario_routes.create_flask_breadcrumb")
    @patch("src.routes.scenario_routes.ScenarioService.get_scenarios")
    def test_get_scenarios_with_name_filter(
        self,
        mock_get_scenarios,
        mock_create_breadcrumb,
        mock_create_token,
    ):
        """Test GET /api/scenario with name query parameter."""
        mock_create_token.return_value = self.mock_token
        mock_create_breadcrumb.return_value = self.mock_breadcrumb

        mock_get_scenarios.return_value = {
            "items": [{"_id": "123", "name": "test-scenario"}],
            "limit": 10,
            "has_more": False,
            "next_cursor": None,
        }

        response = self.client.get("/api/scenario?name=test")

        self.assertEqual(response.status_code, 200)
        data = response.json
        self.assertIsInstance(data, dict)
        self.assertIn("items", data)
        self.assertEqual(len(data["items"]), 1)
        mock_get_scenarios.assert_called_once_with(
            self.mock_token,
            self.mock_breadcrumb,
            name="test",
            after_id=None,
            limit=10,
            sort_by="name",
            order="asc",
        )

    @patch("src.routes.scenario_routes.create_flask_token")
    @patch("src.routes.scenario_routes.create_flask_breadcrumb")
    @patch("src.routes.scenario_routes.ScenarioService.get_scenario")
    def test_get_scenario_success(
        self,
        mock_get_scenario,
        mock_create_breadcrumb,
        mock_create_token,
    ):
        """Test GET /api/scenario/<id> for successful response."""
        mock_create_token.return_value = self.mock_token
        mock_create_breadcrumb.return_value = self.mock_breadcrumb

        mock_get_scenario.return_value = {
            "_id": "123",
            "name": "scenario1",
        }

        response = self.client.get("/api/scenario/123")

        self.assertEqual(response.status_code, 200)
        data = response.json
        self.assertEqual(data["_id"], "123")
        mock_get_scenario.assert_called_once_with(
            "123", self.mock_token, self.mock_breadcrumb
        )

    @patch("src.routes.scenario_routes.create_flask_token")
    @patch("src.routes.scenario_routes.create_flask_breadcrumb")
    @patch("src.routes.scenario_routes.ScenarioService.get_scenario")
    def test_get_scenario_not_found(
        self,
        mock_get_scenario,
        mock_create_breadcrumb,
        mock_create_token,
    ):
        """Test GET /api/scenario/<id> when document is not found."""
        from api_utils.flask_utils.exceptions import HTTPNotFound

        mock_create_token.return_value = self.mock_token
        mock_create_breadcrumb.return_value = self.mock_breadcrumb

        mock_get_scenario.side_effect = HTTPNotFound(
            "Scenario 999 not found"
        )

        response = self.client.get("/api/scenario/999")

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json["error"], "Scenario 999 not found")

    @patch("src.routes.scenario_routes.create_flask_token")
    def test_create_scenario_unauthorized(self, mock_create_token):
        """Test POST /api/scenario when token is invalid."""
        from api_utils.flask_utils.exceptions import HTTPUnauthorized

        mock_create_token.side_effect = HTTPUnauthorized("Invalid token")

        response = self.client.post(
            "/api/scenario",
            json={"name": "test"},
        )

        self.assertEqual(response.status_code, 401)
        self.assertIn("error", response.json)


if __name__ == "__main__":
    unittest.main()
