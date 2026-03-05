"""
Product routes for Flask API.

Provides endpoints for Product domain:
- GET /api/product - Get all product documents
- GET /api/product/<id> - Get a specific product document by ID
"""
from flask import Blueprint, jsonify, request
from api_utils.flask_utils.token import create_flask_token
from api_utils.flask_utils.breadcrumb import create_flask_breadcrumb
from api_utils.flask_utils.route_wrapper import handle_route_exceptions
from src.services.product_service import ProductService

import logging
logger = logging.getLogger(__name__)


def create_product_routes():
    """
    Create a Flask Blueprint exposing product endpoints.
    
    Returns:
        Blueprint: Flask Blueprint with product routes
    """
    product_routes = Blueprint('product_routes', __name__)
    
    @product_routes.route('', methods=['GET'])
    @handle_route_exceptions
    def get_products():
        """
        GET /api/product - Retrieve infinite scroll batch of sorted, filtered product documents.
        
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
        result = ProductService.get_products(
            token, 
            breadcrumb, 
            name=name,
            after_id=after_id,
            limit=limit,
            sort_by=sort_by,
            order=order
        )
        
        logger.info(f"get_products Success {str(breadcrumb['at_time'])}, {breadcrumb['correlation_id']}")
        return jsonify(result), 200
    
    @product_routes.route('/<product_id>', methods=['GET'])
    @handle_route_exceptions
    def get_product(product_id):
        """
        GET /api/product/<id> - Retrieve a specific product document by ID.
        
        Args:
            product_id: The product ID to retrieve
            
        Returns:
            JSON response with the product document
        """
        token = create_flask_token()
        breadcrumb = create_flask_breadcrumb(token)
        
        product = ProductService.get_product(product_id, token, breadcrumb)
        logger.info(f"get_product Success {str(breadcrumb['at_time'])}, {breadcrumb['correlation_id']}")
        return jsonify(product), 200
    
    logger.info("Product Flask Routes Registered")
    return product_routes