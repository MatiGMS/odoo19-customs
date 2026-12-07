from odoo import http
from odoo.http import request


class WebsiteCartNoteController(http.Controller):

    def _get_current_cart(self):
        order = getattr(request, 'cart', False)
        if not order:
            order_id = request.session.get('sale_order_id')
            if order_id:
                order = request.env['sale.order'].sudo().browse(order_id).exists()
        return order

    def _reset_session_cart(self):
        if hasattr(request.website, 'sale_reset'):
            request.website.sale_reset()
        else:
            request.session.pop('sale_order_id', None)
            request.session['website_sale_cart_quantity'] = 0

    @http.route('/shop/cart/update_ws_info', type='json', auth='user', website=True)
    def update_ws_info(self, field_name=None, field_value=None, **kwargs):
        order = self._get_current_cart()
        if not order:
            return {'status': 'error', 'message': 'No hay un carrito activo.'}

        order_sudo = order.sudo()
        if field_name == 'ws_indications':
            order_sudo.write({'ws_indications': field_value or ''})
            return {'status': 'success', 'reload': False}

        if field_name == 'ws_partner_id' and field_value:
            partner = request.env['res.partner'].sudo().browse(int(field_value)).exists()
            if partner:
                addresses = partner.address_get(['invoice', 'delivery'])
                fpos = request.env['account.fiscal.position'].with_company(
                    order_sudo.company_id
                )._get_fiscal_position(partner)
                order_sudo.write({
                    'partner_id': partner.id,
                    'partner_invoice_id': addresses['invoice'],
                    'partner_shipping_id': addresses['delivery'],
                    'pricelist_id': partner.property_product_pricelist.id,
                    'fiscal_position_id': fpos.id,
                    'user_id': request.env.user.id,
                })
                order_sudo._recompute_prices()
                return {'status': 'success', 'reload': True}

        return {'status': 'ignored'}

    @http.route('/shop/cart/create_quotation', type='json', auth='user', website=True)
    def create_quotation(self, partner_id=None, ws_indications='', **kwargs):
        try:
            order = self._get_current_cart()
            if not order or not order.order_line:
                return {'status': 'error', 'message': 'El carrito está vacío o no existe.'}

            if not partner_id:
                return {'status': 'error', 'message': 'Debes seleccionar un cliente existente.'}

            partner = request.env['res.partner'].sudo().browse(int(partner_id)).exists()
            if not partner:
                return {'status': 'error', 'message': 'El cliente seleccionado no es válido.'}

            order_sudo = order.sudo()
            addresses = partner.address_get(['invoice', 'delivery'])
            fpos = request.env['account.fiscal.position'].with_company(
                order_sudo.company_id
            )._get_fiscal_position(partner)

            order_sudo.write({
                'partner_id': partner.id,
                'partner_invoice_id': addresses['invoice'],
                'partner_shipping_id': addresses['delivery'],
                'pricelist_id': partner.property_product_pricelist.id,
                'fiscal_position_id': fpos.id,
                'user_id': request.env.user.id,
                'ws_indications': ws_indications or '',
            })
            order_sudo._recompute_prices()

            order_id = order_sudo.id
            order_name = order_sudo.name

            # Desvincula la orden de la sesión web para que quede como Cotización en Ventas
            self._reset_session_cart()

            return {
                'status': 'success',
                'order_id': order_id,
                'order_name': order_name,
                'backend_url': f'/web#id={order_id}&model=sale.order&view_type=form',
            }
        except Exception as e:
            return {'status': 'error', 'message': str(e)}