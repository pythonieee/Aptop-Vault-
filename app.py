"""
Flask REST API for Decentralized Warranty Vault
Main application entry point with all API endpoints
"""

from flask import Flask, request, jsonify, render_template
from flask_restful import Api, Resource
import os
import json
from datetime import datetime
import traceback

from config import Config
from auth import auth_required, generate_token
from warranty_service import WarrantyService
from blockchain_service import BlockchainService
from cache_manager import CacheManager
from utils import validate_warranty_data, format_response

app = Flask(__name__)
app.config.from_object(Config)
api = Api(app)

# Add CORS headers
@app.after_request
def after_request(response):
    response.headers.add('Access-Control-Allow-Origin', '*')
    response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
    response.headers.add('Access-Control-Allow-Methods', 'GET,PUT,POST,DELETE,OPTIONS')
    return response

# Initialize services
cache_manager = CacheManager()
blockchain_service = BlockchainService()
warranty_service = WarrantyService(blockchain_service, cache_manager)

class HealthCheck(Resource):
    def get(self):
        """Health check endpoint"""
        try:
            # Check blockchain connection
            blockchain_status = blockchain_service.check_connection()
            
            return format_response(
                success=True,
                data={
                    "status": "healthy",
                    "timestamp": datetime.utcnow().isoformat(),
                    "blockchain_connected": blockchain_status,
                    "version": "1.0.0"
                }
            )
        except Exception as e:
            app.logger.error(f"Health check failed: {str(e)}")
            return format_response(
                success=False,
                error="Service unhealthy",
                details=str(e)
            ), 500

class AuthResource(Resource):
    def post(self):
        """Generate authentication token"""
        try:
            data = request.get_json()
            if not data or 'account_address' not in data:
                return format_response(
                    success=False,
                    error="Account address is required"
                ), 400
            
            account_address = data['account_address']
            # In a real implementation, you would verify the account ownership
            # For now, we'll generate a token for any valid address format
            
            if len(account_address) != 66 or not account_address.startswith('0x'):
                return format_response(
                    success=False,
                    error="Invalid account address format"
                ), 400
            
            token = generate_token(account_address)
            
            return format_response(
                success=True,
                data={
                    "token": token,
                    "account_address": account_address,
                    "expires_in": 3600  # 1 hour
                }
            )
            
        except Exception as e:
            app.logger.error(f"Authentication failed: {str(e)}")
            return format_response(
                success=False,
                error="Authentication failed",
                details=str(e)
            ), 500

class WarrantyResource(Resource):
    @auth_required
    def post(self, account_address, authenticated_address=None):
        """Create a new warranty"""
        try:
            data = request.get_json()
            
            # Validate input data
            validation_result = validate_warranty_data(data)
            if not validation_result['valid']:
                return format_response(
                    success=False,
                    error="Invalid warranty data",
                    details=validation_result['errors']
                ), 400
            
            # Create warranty
            result = warranty_service.create_warranty(account_address, data)
            
            if result['success']:
                return format_response(
                    success=True,
                    data=result['data'],
                    message="Warranty created successfully"
                ), 201
            else:
                return format_response(
                    success=False,
                    error="Failed to create warranty",
                    details=result['error']
                ), 500
                
        except Exception as e:
            app.logger.error(f"Error creating warranty: {str(e)}")
            app.logger.error(traceback.format_exc())
            return format_response(
                success=False,
                error="Internal server error",
                details=str(e)
            ), 500
    
    @auth_required
    def get(self, account_address, warranty_id=None, authenticated_address=None):
        """Get warranty(ies) for an account"""
        try:
            if warranty_id:
                # Get specific warranty
                result = warranty_service.get_warranty(account_address, warranty_id)
            else:
                # Get all warranties for account
                result = warranty_service.get_warranties(account_address)
            
            if result['success']:
                return format_response(
                    success=True,
                    data=result['data']
                )
            else:
                return format_response(
                    success=False,
                    error="Failed to retrieve warranty",
                    details=result['error']
                ), 404
                
        except Exception as e:
            app.logger.error(f"Error retrieving warranty: {str(e)}")
            return format_response(
                success=False,
                error="Internal server error",
                details=str(e)
            ), 500

    @auth_required
    def delete(self, account_address, warranty_id=None, authenticated_address=None):
        """Delete a warranty"""
        try:
            if not warranty_id:
                return format_response(
                    success=False,
                    error="Warranty ID is required for deletion"
                ), 400

            # Delete warranty
            result = warranty_service.delete_warranty(account_address, warranty_id)
            
            if result['success']:
                return format_response(
                    success=True,
                    data=result['data'],
                    message="Warranty deleted successfully"
                )
            else:
                return format_response(
                    success=False,
                    error="Failed to delete warranty",
                    details=result['error']
                ), 404
                
        except Exception as e:
            app.logger.error(f"Error deleting warranty: {str(e)}")
            return format_response(
                success=False,
                error="Internal server error",
                details=str(e)
            ), 500

class WarrantyVerificationResource(Resource):
    def post(self):
        """Verify warranty authenticity"""
        try:
            data = request.get_json()
            
            if not data or 'warranty_id' not in data or 'account_address' not in data:
                return format_response(
                    success=False,
                    error="Warranty ID and account address are required"
                ), 400
            
            result = warranty_service.verify_warranty(
                data['account_address'], 
                data['warranty_id']
            )
            
            if result['success']:
                return format_response(
                    success=True,
                    data=result['data'],
                    message="Warranty verification completed"
                )
            else:
                return format_response(
                    success=False,
                    error="Warranty verification failed",
                    details=result['error']
                ), 404
                
        except Exception as e:
            app.logger.error(f"Error verifying warranty: {str(e)}")
            return format_response(
                success=False,
                error="Internal server error",
                details=str(e)
            ), 500

class WarrantyStatsResource(Resource):
    def get(self):
        """Get warranty statistics"""
        try:
            stats = warranty_service.get_statistics()
            
            return format_response(
                success=True,
                data=stats
            )
            
        except Exception as e:
            app.logger.error(f"Error getting statistics: {str(e)}")
            return format_response(
                success=False,
                error="Internal server error",
                details=str(e)
            ), 500

# Add frontend route
@app.route('/')
def index():
    return render_template('index.html')

# Add API info endpoint
@app.route('/api')
def api_info():
    return format_response(
        success=True,
        data={
            "message": "Aptos Warranty Vault API",
            "version": "1.0.0",
            "endpoints": [
                "GET /health - Health check",
                "POST /auth - Generate authentication token",
                "POST /warranty/<account_address> - Create warranty",
                "GET /warranty/<account_address> - Get all warranties",
                "GET /warranty/<account_address>/<warranty_id> - Get specific warranty",
                "POST /warranty/verify - Verify warranty",
                "GET /stats - Get statistics"
            ]
        }
    )

# Register API endpoints
api.add_resource(HealthCheck, '/health')
api.add_resource(AuthResource, '/auth')
api.add_resource(WarrantyResource, 
                '/warranty/<string:account_address>',
                '/warranty/<string:account_address>/<string:warranty_id>')
api.add_resource(WarrantyVerificationResource, '/warranty/verify')
api.add_resource(WarrantyStatsResource, '/stats')

@app.errorhandler(404)
def not_found(error):
    return format_response(
        success=False,
        error="Endpoint not found"
    ), 404

@app.errorhandler(500)
def internal_error(error):
    return format_response(
        success=False,
        error="Internal server error"
    ), 500

@app.before_request
def log_request_info():
    app.logger.info(f'{request.method} {request.url} - {request.remote_addr}')

if __name__ == '__main__':
    # Initialize blockchain connection
    try:
        blockchain_service.initialize()
        app.logger.info("Blockchain service initialized successfully")
    except Exception as e:
        app.logger.error(f"Failed to initialize blockchain service: {str(e)}")
    
    # Run Flask app
    app.run(
        host='0.0.0.0',
        port=8000,
        debug=Config.DEBUG
    )
