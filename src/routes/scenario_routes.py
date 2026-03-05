"""
Scenario routes for Flask API.

Provides endpoints for Scenario domain:
- POST /api/scenario - Create a new scenario document
- GET /api/scenario - Get all scenario documents (with optional ?name= query parameter)
- GET /api/scenario/<id> - Get a specific scenario document by ID
- PATCH /api/scenario/<id> - Update a scenario document
"""
from flask import Blueprint, jsonify, request
from api_utils.flask_utils.token import create_flask_token
from api_utils.flask_utils.breadcrumb import create_flask_breadcrumb
from api_utils.flask_utils.route_wrapper import handle_route_exceptions
from src.services.scenario_service import ScenarioService

import logging
logger = logging.getLogger(__name__)


def create_scenario_routes():
    """
    Create a Flask Blueprint exposing scenario endpoints.
    
    Returns:
        Blueprint: Flask Blueprint with scenario routes
    """
    scenario_routes = Blueprint('scenario_routes', __name__)
    
    @scenario_routes.route('', methods=['POST'])
    @handle_route_exceptions
    def create_scenario():
        """
        POST /api/scenario - Create a new scenario document.
        
        Request body (JSON):
        {
            "name": "value",
            "description": "value",
            "status": "active",
            ...
        }
        
        Returns:
            JSON response with the created scenario document including _id
        """
        token = create_flask_token()
        breadcrumb = create_flask_breadcrumb(token)
        
        data = request.get_json() or {}
        scenario_id = ScenarioService.create_scenario(data, token, breadcrumb)
        scenario = ScenarioService.get_scenario(scenario_id, token, breadcrumb)
        
        logger.info(f"create_scenario Success {str(breadcrumb['at_time'])}, {breadcrumb['correlation_id']}")
        return jsonify(scenario), 201
    
    @scenario_routes.route('', methods=['GET'])
    @handle_route_exceptions
    def get_scenarios():
        """
        GET /api/scenario - Retrieve infinite scroll batch of sorted, filtered scenario documents.
        
        Query Parameters:
            name: Optional name filter
            after_id: Cursor for infinite scroll (ID of last item from previous batch, omit for first request)
            limit: Items per batch (default: 10, max: 100)
            sort_by: Field to sort by (default: 'name')
            order: Sort order 'asc' or 'desc' (default: 'asc')
        
        Returns:
            JSON response with infinite scroll results: {
                'items': [...],
                'limit': int,
                'has_more': bool,
                'next_cursor': str|None
            }
        
        Raises:
            400 Bad Request: If invalid parameters provided
        """
        token = create_flask_token()
        breadcrumb = create_flask_breadcrumb(token)
        
        # Get query parameters
        name = request.args.get('name')
        after_id = request.args.get('after_id')
        limit = request.args.get('limit', 10, type=int)
        sort_by = request.args.get('sort_by', 'name')
        order = request.args.get('order', 'asc')
        
        # Service layer validates parameters and raises HTTPBadRequest if invalid
        # @handle_route_exceptions decorator will catch and format the exception
        result = ScenarioService.get_scenarios(
            token, 
            breadcrumb, 
            name=name,
            after_id=after_id,
            limit=limit,
            sort_by=sort_by,
            order=order
        )
        
        logger.info(f"get_scenarios Success {str(breadcrumb['at_time'])}, {breadcrumb['correlation_id']}")
        return jsonify(result), 200
    
    @scenario_routes.route('/<scenario_id>', methods=['GET'])
    @handle_route_exceptions
    def get_scenario(scenario_id):
        """
        GET /api/scenario/<id> - Retrieve a specific scenario document by ID.
        
        Args:
            scenario_id: The scenario ID to retrieve
            
        Returns:
            JSON response with the scenario document
        """
        token = create_flask_token()
        breadcrumb = create_flask_breadcrumb(token)
        
        scenario = ScenarioService.get_scenario(scenario_id, token, breadcrumb)
        logger.info(f"get_scenario Success {str(breadcrumb['at_time'])}, {breadcrumb['correlation_id']}")
        return jsonify(scenario), 200
    
    @scenario_routes.route('/<scenario_id>', methods=['PATCH'])
    @handle_route_exceptions
    def update_scenario(scenario_id):
        """
        PATCH /api/scenario/<id> - Update a scenario document.
        
        Args:
            scenario_id: The scenario ID to update
            
        Request body (JSON):
        {
            "name": "new_value",
            "description": "new_value",
            "status": "archived",
            ...
        }
        
        Returns:
            JSON response with the updated scenario document
        """
        token = create_flask_token()
        breadcrumb = create_flask_breadcrumb(token)
        
        data = request.get_json() or {}
        scenario = ScenarioService.update_scenario(scenario_id, data, token, breadcrumb)
        
        logger.info(f"update_scenario Success {str(breadcrumb['at_time'])}, {breadcrumb['correlation_id']}")
        return jsonify(scenario), 200
    
    logger.info("Scenario Flask Routes Registered")
    return scenario_routes