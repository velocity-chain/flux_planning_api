"""
Unit tests for Demand routes.

These tests validate the Flask route layer for the Demand domain, using the
generated blueprint factory and mocking out the underlying service and
token/breadcrumb helpers from api_utils.
"""
import unittest
from unittest.mock import patch
from flask import Flask
from src.routes.demand_routes import create_demand_routes


class TestDemandRoutes(unittest.TestCase):
    """Test cases for Demand routes."""

    def setUp(self):
        """Set up the Flask test client and app context."""
        self.app = Flask(__name__)
        self.app.register_blueprint(
            create_demand_routes(),
            url_prefix="/api/demand",
        )
        self.client = self.app.test_client()

        self.mock_token = {"user_id": "test_user", "roles": ["admin"]}
        self.mock_breadcrumb = {"at_time": "sometime", "correlation_id": "correlation_ID"}

    @patch("src.routes.demand_routes.create_flask_token")
    @patch("src.routes.demand_routes.create_flask_breadcrumb")
    @patch("src.routes.demand_routes.DemandService.create_demand")
    @patch("src.routes.demand_routes.DemandService.get_demand")
    def test_create_demand_success(
        self,
        mock_get_demand,
        mock_create_demand,
        mock_create_breadcrumb,
        mock_create_token,
    ):
        """Test POST /api/demand for successful creation."""
        mock_create_token.return_value = self.mock_token
        mock_create_breadcrumb.return_value = self.mock_breadcrumb

        mock_create_demand.return_value = "123"
        mock_get_demand.return_value = {
            "_id": "123",
            "name": "test-demand",
            "status": "active",
        }

        response = self.client.post(
            "/api/demand",
            json={"name": "test-demand", "status": "active"},
        )

        self.assertEqual(response.status_code, 201)
        data = response.json
        self.assertEqual(data["_id"], "123")
        mock_create_demand.assert_called_once()
        mock_get_demand.assert_called_once_with(
            "123", self.mock_token, self.mock_breadcrumb
        )

    @patch("src.routes.demand_routes.create_flask_token")
    @patch("src.routes.demand_routes.create_flask_breadcrumb")
    @patch("src.routes.demand_routes.DemandService.get_demands")
    def test_get_demands_no_filter(
        self,
        mock_get_demands,
        mock_create_breadcrumb,
        mock_create_token,
    ):
        """Test GET /api/demand without name filter."""
        mock_create_token.return_value = self.mock_token
        mock_create_breadcrumb.return_value = self.mock_breadcrumb

        mock_get_demands.return_value = {
            "items": [
                {"_id": "123", "name": "demand1"},
                {"_id": "456", "name": "demand2"},
            ],
            "limit": 10,
            "has_more": False,
            "next_cursor": None,
        }

        response = self.client.get("/api/demand")

        self.assertEqual(response.status_code, 200)
        data = response.json
        self.assertIsInstance(data, dict)
        self.assertIn("items", data)
        self.assertEqual(len(data["items"]), 2)
        mock_get_demands.assert_called_once_with(
            self.mock_token,
            self.mock_breadcrumb,
            name=None,
            after_id=None,
            limit=10,
            sort_by="name",
            order="asc",
        )

    @patch("src.routes.demand_routes.create_flask_token")
    @patch("src.routes.demand_routes.create_flask_breadcrumb")
    @patch("src.routes.demand_routes.DemandService.get_demands")
    def test_get_demands_with_name_filter(
        self,
        mock_get_demands,
        mock_create_breadcrumb,
        mock_create_token,
    ):
        """Test GET /api/demand with name query parameter."""
        mock_create_token.return_value = self.mock_token
        mock_create_breadcrumb.return_value = self.mock_breadcrumb

        mock_get_demands.return_value = {
            "items": [{"_id": "123", "name": "test-demand"}],
            "limit": 10,
            "has_more": False,
            "next_cursor": None,
        }

        response = self.client.get("/api/demand?name=test")

        self.assertEqual(response.status_code, 200)
        data = response.json
        self.assertIsInstance(data, dict)
        self.assertIn("items", data)
        self.assertEqual(len(data["items"]), 1)
        mock_get_demands.assert_called_once_with(
            self.mock_token,
            self.mock_breadcrumb,
            name="test",
            after_id=None,
            limit=10,
            sort_by="name",
            order="asc",
        )

    @patch("src.routes.demand_routes.create_flask_token")
    @patch("src.routes.demand_routes.create_flask_breadcrumb")
    @patch("src.routes.demand_routes.DemandService.get_demand")
    def test_get_demand_success(
        self,
        mock_get_demand,
        mock_create_breadcrumb,
        mock_create_token,
    ):
        """Test GET /api/demand/<id> for successful response."""
        mock_create_token.return_value = self.mock_token
        mock_create_breadcrumb.return_value = self.mock_breadcrumb

        mock_get_demand.return_value = {
            "_id": "123",
            "name": "demand1",
        }

        response = self.client.get("/api/demand/123")

        self.assertEqual(response.status_code, 200)
        data = response.json
        self.assertEqual(data["_id"], "123")
        mock_get_demand.assert_called_once_with(
            "123", self.mock_token, self.mock_breadcrumb
        )

    @patch("src.routes.demand_routes.create_flask_token")
    @patch("src.routes.demand_routes.create_flask_breadcrumb")
    @patch("src.routes.demand_routes.DemandService.get_demand")
    def test_get_demand_not_found(
        self,
        mock_get_demand,
        mock_create_breadcrumb,
        mock_create_token,
    ):
        """Test GET /api/demand/<id> when document is not found."""
        from api_utils.flask_utils.exceptions import HTTPNotFound

        mock_create_token.return_value = self.mock_token
        mock_create_breadcrumb.return_value = self.mock_breadcrumb

        mock_get_demand.side_effect = HTTPNotFound(
            "Demand 999 not found"
        )

        response = self.client.get("/api/demand/999")

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json["error"], "Demand 999 not found")

    @patch("src.routes.demand_routes.create_flask_token")
    def test_create_demand_unauthorized(self, mock_create_token):
        """Test POST /api/demand when token is invalid."""
        from api_utils.flask_utils.exceptions import HTTPUnauthorized

        mock_create_token.side_effect = HTTPUnauthorized("Invalid token")

        response = self.client.post(
            "/api/demand",
            json={"name": "test"},
        )

        self.assertEqual(response.status_code, 401)
        self.assertIn("error", response.json)


if __name__ == "__main__":
    unittest.main()
