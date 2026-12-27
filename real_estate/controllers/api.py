import odoo
from odoo import http, fields
from odoo.http import request
import json
import hmac
from functools import wraps
from datetime import datetime
import pytz
class RealEstateAPI(http.Controller):

    @http.route('/api/properties/<int:property_id>', type='http', auth='user', methods=['GET'], csrf=False)
# @validate_token
    def get_property(self, property_id):
        """
        GET http://localhost:8017/api/properties/23
        """
        try:
            today = datetime.now(pytz.timezone('Africa/Cairo'))
            if today.weekday() != 2:  # Monday=0, Wednesday=2
                return request.make_response(
                    json.dumps({'status': 'error', 'message': 'Service is available only on Wednesday'}),
                    headers=[('Content-Type', 'application/json')],
                    status=403,
                )
            prop = request.env['real_estate.property'].sudo().browse(property_id)
            
            if not prop.exists():
                return request.make_response(
                    json.dumps({'status': 'error', 'message': 'Property not found'}),
                    headers={'Content-Type': 'application/json'}
                )
            data = {
                'status': 'success',
                'data': {
                    'id': prop.id,
                    'name': prop.name,
                    'description': prop.description,
                    'price': prop.price,
                    'state': prop.state if hasattr(prop, 'state') else ('available' if prop.available else 'rented')
                }
            }
            return request.make_response(
                json.dumps(data),
                headers={'Content-Type': 'application/json'}
            )
        except Exception as e:
            return request.make_response(
                json.dumps({'status': 'error', 'message': str(e)}),
                headers={'Content-Type': 'application/json'}
            )

    @http.route('/api/tenants/<int:tenant_id>', type='http', auth='none', methods=['GET'], csrf=False)
# @validate_token
    def get_tenant(self, tenant_id):
        authorization_token = request.httprequest.headers.get('Authorization', '')
        print(authorization_token)
        TOKEN ='0f0329411cfb56029b0489c4d444b9acd5c3565b'
        if authorization_token != f'Bearer {TOKEN}':
            return request.make_json_response({'status': 'error', 'message': 'Unauthorized'}, status=401)
        try:
            tenant = request.env['real_estate.tenant'].sudo().browse(tenant_id)
            
            if not tenant.exists():
                return request.make_response(
                    json.dumps({'status': 'error', 'message': 'Tenant not found'}),
                    headers={'Content-Type': 'application/json'}
                )
            data = {
                'status': 'success',
                'data': {
                    'id': tenant.id,
                    'name': tenant.name,
                    'email': tenant.email,
                    'date_joined': tenant.date_joined.isoformat(),
                    'state': tenant.state if hasattr(tenant, 'state') else ('active' if tenant.active else 'rented')
                }
            }
            return request.make_response(
                json.dumps(data),
                headers={'Content-Type': 'application/json'}
            )
        except Exception as e:
            return request.make_response(
                json.dumps({'status': 'error', 'message': str(e)}),
                headers={'Content-Type': 'application/json'}
            )

    @http.route('/api/leases/<int:lease_id>', type='http', auth='none', methods=['GET'], csrf=False)
    # @validate_token
    def get_lease(self, lease_id):
        authorization_token = request.httprequest.headers.get('Authorization', '')
        print(authorization_token)
        TOKEN ='0f0329411cfb56029b0489c4d444b9acd5c3565b'
        if authorization_token != f'Bearer {TOKEN}':
            return request.make_json_response({'status': 'error', 'message': 'Unauthorized'}, status=401)
        try:
            lease = request.env['real_estate.lease'].sudo().browse(lease_id)
            
            if not lease.exists():
                return request.make_response(
                    json.dumps({'status': 'error', 'message': 'Lease not found'}),
                    headers={'Content-Type': 'application/json'}
                )
            data = {
                'status': 'success',
                'data': {
                    'id': lease.id,
                    'Tenant Name': lease.tenant_id.name,
                    'property Name': lease.property_id.name,
                    'start_date': lease.start_date.isoformat(),
                    'end_date': lease.end_date.isoformat(),
                    'state': lease.state,
                    'payments' : [{
                            'name' : payment.name
                    }for payment in lease.payment_ids],
                    'maintenance_requests' : [{
                        'name' : request.name
                    }for request in lease.maintenance_ids],
                    
                }
            }
            return request.make_response(
                json.dumps(data),
                headers={'Content-Type': 'application/json'}
            )
        except Exception as e:
            return request.make_response(
                json.dumps({'status': 'error', 'message': str(e)}),
                headers={'Content-Type': 'application/json'}
            )

    @http.route('/api/payments/<int:payment_id>', type='http', auth='none', methods=['GET'], csrf=False)
    # @validate_token
    def get_payments(self, payment_id):
        authorization_token = request.httprequest.headers.get('Authorization', '')
        print(authorization_token)
        TOKEN ='0f0329411cfb56029b0489c4d444b9acd5c3565b'
        if authorization_token != f'Bearer {TOKEN}':
            return request.make_json_response({'status': 'error', 'message': 'Unauthorized'}, status=401)
        try:
            payment = request.env['lease.payment'].sudo().browse(payment_id)
            
            if not payment.exists():
                return request.make_response(
                    json.dumps({'status': 'error', 'message': 'Payment not found'}),
                    headers={'Content-Type': 'application/json'}
                )
            data = {
                'status': 'success',
                'data': {
                    'id': payment.id,
                    'Tenant Name': payment.lease_id.tenant_id.name,
                    'property Name': payment.lease_id.property_id.name,
                    'due_date': payment.due_date.isoformat(),
                    'amount': payment.amount
                }
            }
            return request.make_response(
                json.dumps(data),
                headers={'Content-Type': 'application/json'}
            )
        except Exception as e:
            return request.make_response(
                json.dumps({'status': 'error', 'message': str(e)}),
                headers={'Content-Type': 'application/json'}
            )

    @http.route('/api/contacts/', type='http', auth='none', methods=['GET'], csrf=False)
        # @validate_token
    def get_res_partner(self):
        authorization_token = request.httprequest.headers.get('Authorization', '')
        print(authorization_token)
        TOKEN ='0f0329411cfb56029b0489c4d444b9acd5c3565b'
        if authorization_token != f'Bearer {TOKEN}':
            return request.make_json_response({'status': 'error', 'message': 'Unauthorized'}, status=401)
        try:
            contacts = request.env['res.partner'].sudo().search([('is_tenant', '=', True)])
            
            if not contacts.exists():
                return request.make_response(
                    json.dumps({'status': 'error', 'message': 'Contacts not found'}),
                    headers={'Content-Type': 'application/json'}
                )
            data = {
                'status': 'success',
                'data': [{
                        'id': contact.id,
                        'tenant_name': contact.name,
                        } for contact in contacts],
                }
            return request.make_response(
                json.dumps(data),
                headers={'Content-Type': 'application/json'}
            )
        except Exception as e:
            return request.make_response(
                json.dumps({'status': 'error', 'message': str(e)}),
                headers={'Content-Type': 'application/json'}
            )
    @http.route('/api/properties/create', type='json', auth='none', methods=['POST'], csrf=False)
    def create_property(self, **kwargs):
        authorization_token = request.httprequest.headers.get('Authorization', '')
        print(authorization_token)
        TOKEN ='0f0329411cfb56029b0489c4d444b9acd5c3565b'
        if authorization_token != f'Bearer {TOKEN}':
            return request.make_json_response({'status': 'error', 'message': 'Unauthorized'}, status=401)
        try:
            params = kwargs.get('params', kwargs)
            if not params.get('name') or not params.get('price') or not params.get('external_id'):
                return {
                    'status': 'error',
                    'message': 'Name, price and External ID are required'
                }
           

            property_obj = request.env['real_estate.property'].sudo().create({
                'name': params.get('name'),
                'price': params.get('price'),
                'bedrooms': params.get('bedrooms', 0),
                'property_type': params.get('property_type', 'house'),
                'external_id': params.get('external_id'),
            })
            return {
                'status': 'success',
                'message': 'Property created successfully',
                'data': {
                    'property_id': property_obj.id,
                    'name': property_obj.name,
                    'external_id': property_obj.external_id,
                    'created_from_api': True
                }
            }
        except Exception as e:
            return {
                'status': 'error',
                'message': str(e)
            }


    @http.route('/api/tenants/create', type='json', auth='none', methods=['POST'], csrf=False)
    def create_tenant(self, **kwargs):
        authorization_token = request.httprequest.headers.get('Authorization', '')
        print(authorization_token)
        TOKEN ='0f0329411cfb56029b0489c4d444b9acd5c3565b'
        if authorization_token != f'Bearer {TOKEN}':
            return request.make_json_response({'status': 'error', 'message': 'Unauthorized'}, status=401)
        try:
            params = kwargs.get('params', kwargs)
            if not params.get('name') or not params.get('email') or not params.get('external_id'):
                return {
                    'status': 'error',
                    'message': 'Name, Email and External ID are required'
                }
            tenant_obj = request.env['real_estate.tenant'].sudo().create({
                'name': params.get('name'),
                'email': params.get('email'),
                'external_id': params.get('external_id'),
            })

            return {
                'status': 'success',
                'message': 'Tenant created successfully',
                'data': {
                    'property_id': tenant_obj.id,
                    'name': tenant_obj.name,
                    'external_id': tenant_obj.external_id,
                    'created_from_api': True

                }
            }
        except Exception as e:
            return {
                'status': 'error',
                'message': str(e)
            }


    @http.route('/api/properties/available/<int:property_id>', type='http', auth='none', methods=['POST'], csrf=False)
# @validate_token
    def post_property_as_available(self, property_id):
        """
        GET http://localhost:8017/api/properties/available/38
        """
        authorization_token = request.httprequest.headers.get('Authorization', '')
        print(authorization_token)
        TOKEN ='0f0329411cfb56029b0489c4d444b9acd5c3565b'
        if authorization_token != f'Bearer {TOKEN}':
            return request.make_json_response({'status': 'error', 'message': 'Unauthorized'}, status=401)
        try:
            prop = request.env['real_estate.property'].sudo().browse(property_id)
            
            if not prop.exists():
                return request.make_response(
                    json.dumps({'status': 'error', 'message': 'Property not found'}),
                    headers={'Content-Type': 'application/json'}
                )
            prop.mark_as_available()
            return request.make_json_response({
                'status': 'success',
                'message': 'Property marked as available',
                })
        except Exception as e:
            return request.make_response(
                json.dumps({'status': 'error', 'message': str(e)}),
                headers={'Content-Type': 'application/json'}
            )

    @http.route('/api/leases/risk/<int:lease_id>', type='http', auth='none', methods=['POST'], csrf=False)
# @validate_token
    def post_lease_at_risk(self, lease_id):
        authorization_token = request.httprequest.headers.get('Authorization', '')
        print(authorization_token)
        TOKEN ='0f0329411cfb56029b0489c4d444b9acd5c3565b'
        if authorization_token != f'Bearer {TOKEN}':
            return request.make_json_response({'status': 'error', 'message': 'Unauthorized'}, status=401)
        try:
            lease = request.env['real_estate.lease'].sudo().browse(lease_id)
            
            if not lease.exists():
                return request.make_response(
                    json.dumps({'status': 'error', 'message': 'Lease not found'}),
                    headers={'Content-Type': 'application/json'}
                )
            lease.mark_as_at_risk()
            return request.make_json_response({
                'status': 'success',
                'message': 'Lease marked as at risk ',
                })
        except Exception as e:
            return request.make_response(
                json.dumps({'status': 'error', 'message': str(e)}),
                headers={'Content-Type': 'application/json'}
            )

    @http.route('/api/payments/create', type='json', auth='none', methods=['POST'], csrf=False)
    def create_payments(self, **kwargs):
        authorization_token = request.httprequest.headers.get('Authorization', '')
        print(authorization_token)
        TOKEN ='0f0329411cfb56029b0489c4d444b9acd5c3565b'
        if authorization_token != f'Bearer {TOKEN}':
            return request.make_json_response({'status': 'error', 'message': 'Unauthorized'}, status=401)
        try:
            params = kwargs.get('params', kwargs)
            if not params.get('name') or not params.get('lease_id') or not params.get('due_date') or not params.get('amount'):
                return {
                    'status': 'error',
                    'message': 'Name, lease_id, amount and due_date are required'
                }
            payment_obj = request.env['lease.payment'].create({
                'name': params.get('name'),
                'lease_id': params.get('lease_id'),
                'due_date': params.get('due_date'),
                'amount': params.get('amount'),
            })
            return {
                'status': 'success',
                'message': 'Payment created successfully',
                'data': {
                        'name' : payment_obj.name,
                    'lease_id': payment_obj.lease_id,
                    'due_date': payment_obj.due_date,
                    'amount': payment_obj.amount
                }
            }
        except Exception as e:
            return {
                'status': 'error',
                'message': str(e)
            }

    @http.route('/api/properties/list', type='json', auth='none', methods=['POST'], csrf=False)
    def list_properties(self, **kwargs):
        authorization_token = request.httprequest.headers.get('Authorization', '')
        print(authorization_token)
        TOKEN ='0f0329411cfb56029b0489c4d444b9acd5c3565b'
        if authorization_token != f'Bearer {TOKEN}':
            return request.make_json_response({'status': 'error', 'message': 'Unauthorized'}, status=401)
        try:
            params = kwargs
            domain = []
            if params.get('min_price'):
                domain.append(('price', '>=', params['min_price']))
            if params.get('max_price'):
                domain.append(('price', '<=', params['max_price']))
            if params.get('property_type'):
                domain.append(('property_type', '=', params['property_type']))
            
            properties = request.env['real_estate.property'].sudo().search(
                domain, 
            )
            data = []
            for prop in properties:
                data.append({
                    'id': prop.id,
                    'name': prop.name,
                    'price': prop.price,
                    'bedrooms': prop.bedrooms,
                    'property_type': prop.property_type,
                    'available': prop.available,
                })
            
            return {
                'status': 'success',
                'count': len(data),
                'data': data
            }
            
        except Exception as e:
            return {
                'status': 'error',
                'message': str(e)
            }
    @http.route('/api/tenants/list', type='json', auth='none', methods=['POST'], csrf=False)
    def list_tenants(self, **kwargs):
        authorization_token = request.httprequest.headers.get('Authorization', '')
        print(authorization_token)
        TOKEN ='0f0329411cfb56029b0489c4d444b9acd5c3565b'
        if authorization_token != f'Bearer {TOKEN}':
            return request.make_json_response({'status': 'error', 'message': 'Unauthorized'}, status=401)
        try:
            params = kwargs
            if not params.get('phone') :
                            return {
                                'status': 'error',
                                'message': 'Phone is required'
                            }
            domain = []
            if params.get('phone'):
                domain.append(('phone', 'ilike', params['phone']))
            
            properties = request.env['real_estate.tenant'].sudo().search(
                domain, 
            )
            data = []
            for prop in properties:
                data.append({
                    
                    'phone': prop.phone,
                })
            
            return {
                'status': 'success',
                'count': len(data),
                'data': data
            }
            
        except Exception as e:
            return {
                'status': 'error',
                'message': str(e)
            }

    @http.route('/api/login', type='json', auth='public', methods=['POST'], csrf=False)
    def login(self, **kwargs):
        try:
            params = kwargs.get('params', kwargs) if kwargs else {}
            db = params.get('db') or request.db
            login = params.get('login')
            password = params.get('password')

            if not db or not login or password is None:
                return {
                    'status': 'error',
                    'message': 'db, login and password are required'
                }

            request.session.authenticate(db, login, password)
            if request.session.uid is None:
                return {
                    'status': 'error',
                    'message': 'Authentication failed'
                }
            print("request.session.uid:", request.session.uid)
            request.session.db = db
            registry = odoo.modules.registry.Registry(db)
            with registry.cursor() as cr:
                return {
                    'status': 'success',
                    'session_id': request.session.sid
                }

        except Exception as e:
            return {
                'status': 'error',
                'message': str(e)
            }

    @http.route('/api/tenants/<int:tenant_id>/leases', type='http', auth='none', methods=['GET'], csrf=False)
    def list_tenant_leases(self, tenant_id):
        authorization_token = request.httprequest.headers.get('Authorization', '')
        print(authorization_token)
        TOKEN ='0f0329411cfb56029b0489c4d444b9acd5c3565b'
        if authorization_token != f'Bearer {TOKEN}':
            return request.make_json_response({'status': 'error', 'message': 'Unauthorized'}, status=401)

        tenant = request.env['real_estate.tenant'].sudo().browse(tenant_id).exists()
        if not tenant:
            return request.make_json_response({
                'status': 'error', 
                'message': 'Tenant not found'}, 
                status=404)

        leases = request.env['real_estate.lease'].sudo().search([('tenant_id', '=', tenant_id)])
        return request.make_json_response({
            'status': 'success',
            'data': [{
                'id': lease.id,
                'name': lease.name,
                'property': lease.property_id.name,
                'start_date': fields.Date.to_string(lease.start_date),
                'end_date': fields.Date.to_string(lease.end_date),
                'monthly_rent': lease.monthly_rent,
                'state': lease.state,
            } for lease in leases],
        })


    @http.route('/api/leases/list', type='json', auth='none', methods=['POST'], csrf=False)
    def list_leases(self, **kwargs):
        authorization_token = request.httprequest.headers.get('Authorization', '')
        print(authorization_token)
        TOKEN ='0f0329411cfb56029b0489c4d444b9acd5c3565b'
        if authorization_token != f'Bearer {TOKEN}':
            return request.make_json_response({'status': 'error', 'message': 'Unauthorized'}, status=401)
        try:
            params = kwargs
            if not params.get('start_date') :
                return {
                    'status': 'error',
                    'message': 'Start Date is required'
                }
            domain = []
            if params.get('start_date'):
                domain.append(('start_date', '=', params['start_date']))
            

            leases = request.env['real_estate.lease'].sudo().search(domain)
            data = [{
                'id': lease.id,
                'name': lease.name,
                'start_date': fields.Date.to_string(lease.start_date),
                'end_date': fields.Date.to_string(lease.end_date),
            } for lease in leases]

            return {'status': 'success', 'count': len(data), 'data': data}
        except Exception as e:
            return {
                'status': 'error',
                'message': str(e)
            }