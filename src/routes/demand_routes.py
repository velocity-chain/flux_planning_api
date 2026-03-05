"""
Demand routes for Flask API.

Provides endpoints for Demand domain:
- POST /api/demand - Create a new demand document
- GET /api/demand - Get all demand documents (with optional ?name= query parameter)
- GET /api/demand/<id> - Get a specific demand document by ID
- PATCH /api/demand/<id> - Update a demand document
"""
from flask import Blueprint, jsonify, request
from api_utils.flask_utils.token import create_flask_token
from api_utils.flask_utils.breadcrumb import create_flask_breadcrumb
from api_utils.flask_utils.route_wrapper import handle_route_exceptions
from src.services.demand_service import DemandService

import logging
logger = logging.getLogger(__name__)


def create_demand_routes():
    """
    Create a Flask Blueprint exposing demand endpoints.
    
    Returns:
        Blueprint: Flask Blueprint with demand routes
    """
    demand_routes = Blueprint('demand_routes', __name__)
    
    @demand_routes.route('', methods=['POST'])
    @handle_route_exceptions
    def create_demand():
        """
        POST /api/demand - Create a new demand document.
        
        Request body (JSON):
        {
            "name": "value",
            "description": "value",
            "status": "active",
            ...
        }
        
        Returns:
            JSON response with the created demand document including _id
        """
        token = create_flask_token()
        breadcrumb = create_flask_breadcrumb(token)
        
        data = request.get_json() or {}
        demand_id = DemandService.create_demand(data, token, breadcrumb)
        demand = DemandService.get_demand(demand_id, token, breadcrumb)
        
        logger.info(f"create_demand Success {str(breadcrumb['at_time'])}, {breadcrumb['correlation_id']}")
        return jsonify(demand), 201
    
    @demand_routes.route('', methods=['GET'])
    @handle_route_exceptions
    def get_demands():
        """
        GET /api/demand - Retrieve infinite scroll batch of sorted, filtered demand documents.
        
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
        result = DemandService.get_demands(
            token, 
            breadcrumb, 
            name=name,
            after_id=after_id,
            limit=limit,
            sort_by=sort_by,
            order=order
        )
        
        logger.info(f"get_demands Success {str(breadcrumb['at_time'])}, {breadcrumb['correlation_id']}")
        return jsonify(result), 200
    
    @demand_routes.route('/<demand_id>', methods=['GET'])
    @handle_route_exceptions
    def get_demand(demand_id):
        """
        GET /api/demand/<id> - Retrieve a specific demand document by ID.
        
        Args:
            demand_id: The demand ID to retrieve
            
        Returns:
            JSON response with the demand document
        """
        token = create_flask_token()
        breadcrumb = create_flask_breadcrumb(token)
        
        demand = DemandService.get_demand(demand_id, token, breadcrumb)
        logger.info(f"get_demand Success {str(breadcrumb['at_time'])}, {breadcrumb['correlation_id']}")
        return jsonify(demand), 200
    
    @demand_routes.route('/<demand_id>', methods=['PATCH'])
    @handle_route_exceptions
    def update_demand(demand_id):
        """
        PATCH /api/demand/<id> - Update a demand document.
        
        Args:
            demand_id: The demand ID to update
            
        Request body (JSON):
        {
            "name": "new_value",
            "description": "new_value",
            "status": "archived",
            ...
        }
        
        Returns:
            JSON response with the updated demand document
        """
        token = create_flask_token()
        breadcrumb = create_flask_breadcrumb(token)
        
        data = request.get_json() or {}
        demand = DemandService.update_demand(demand_id, data, token, breadcrumb)
        
        logger.info(f"update_demand Success {str(breadcrumb['at_time'])}, {breadcrumb['correlation_id']}")
        return jsonify(demand), 200
    
    logger.info("Demand Flask Routes Registered")
    return demand_routes