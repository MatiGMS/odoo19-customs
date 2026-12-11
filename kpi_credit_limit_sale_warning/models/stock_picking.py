from odoo import api, fields, models


class StockPicking(models.Model):
    _inherit = 'stock.picking'

    show_credit_limit_warning = fields.Boolean(
        string='Mostrar advertencia de límite de crédito',
        compute='_compute_credit_limit_warning',
    )
    credit_limit_currency_id = fields.Many2one(
        'res.currency',
        compute='_compute_credit_limit_warning',
    )
    credit_limit_excess_amount = fields.Monetary(
        string='Monto excedido de crédito',
        compute='_compute_credit_limit_warning',
        currency_field='credit_limit_currency_id',
    )
    partner_credit_limit = fields.Monetary(
        string='Límite de crédito del cliente',
        compute='_compute_credit_limit_warning',
        currency_field='credit_limit_currency_id',
    )
    partner_current_credit = fields.Monetary(
        string='Deuda facturada actual',
        compute='_compute_credit_limit_warning',
        currency_field='credit_limit_currency_id',
    )
    credit_warning_partner_id = fields.Many2one(
        'res.partner',
        string='Cliente facturación',
        compute='_compute_credit_limit_warning',
    )

    @api.depends(
        'partner_id',
        'sale_id',
        'sale_id.amount_total',
        'sale_id.invoice_status',
        'picking_type_code',
        'company_id',
        'state',
    )
    def _compute_credit_limit_warning(self):
        for picking in self:
            picking.show_credit_limit_warning = False
            picking.credit_limit_currency_id = picking.company_id.currency_id
            picking.credit_limit_excess_amount = 0.0
            picking.partner_credit_limit = 0.0
            picking.partner_current_credit = 0.0
            picking.credit_warning_partner_id = False

            # Solo aplica a entregas de salida ('outgoing') no canceladas
            if not picking.id or picking.picking_type_code != 'outgoing' or picking.state == 'cancel':
                continue

            sale = picking.sale_id
            partner = (sale.partner_invoice_id or sale.partner_id) if sale else picking.partner_id
            if not partner:
                continue

            partner_company = partner.with_company(picking.company_id)

            if partner_company.use_partner_credit_limit and partner_company.credit_limit > 0:
                company_currency = picking.company_id.currency_id
                credit_limit = partner_company.credit_limit
                invoiced_due = partner_company.credit  # Solo facturado adeudado

                # Si la orden de venta vinculada aún no está facturada, sumamos su importe
                # para evaluar si al entregarla/facturarla excede el límite.
                # Si ya está facturada ('invoiced'), su monto ya está dentro de 'invoiced_due'.
                pending_sale_amount = 0.0
                if sale and sale.invoice_status != 'invoiced':
                    pending_sale_amount = sale.currency_id._convert(
                        sale.amount_total,
                        company_currency,
                        picking.company_id,
                        sale.date_order or fields.Date.today(),
                    )

                available_credit = credit_limit - invoiced_due

                if pending_sale_amount > available_credit or invoiced_due > credit_limit:
                    excess = (invoiced_due + pending_sale_amount) - credit_limit
                    picking.show_credit_limit_warning = True
                    picking.credit_warning_partner_id = partner
                    picking.credit_limit_excess_amount = max(excess, 0.0)
                    picking.partner_credit_limit = credit_limit
                    picking.partner_current_credit = invoiced_due