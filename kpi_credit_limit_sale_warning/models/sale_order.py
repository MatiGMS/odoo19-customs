from odoo import api, fields, models


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    show_credit_limit_warning = fields.Boolean(
        string='Mostrar advertencia de límite de crédito',
        compute='_compute_credit_limit_warning',
    )
    credit_limit_excess_amount = fields.Monetary(
        string='Monto excedido de crédito',
        compute='_compute_credit_limit_warning',
        currency_field='currency_id',
    )
    partner_credit_limit = fields.Monetary(
        string='Límite de crédito del cliente',
        compute='_compute_credit_limit_warning',
        currency_field='currency_id',
    )
    partner_current_credit = fields.Monetary(
        string='Deuda facturada actual',
        compute='_compute_credit_limit_warning',
        currency_field='currency_id',
    )

    @api.depends(
        'partner_id',
        'partner_invoice_id',
        'amount_total',
        'currency_id',
        'company_id',
        'state',
    )
    def _compute_credit_limit_warning(self):
        for order in self:
            order.show_credit_limit_warning = False
            order.credit_limit_excess_amount = 0.0
            order.partner_credit_limit = 0.0
            order.partner_current_credit = 0.0

            # Punto 2: Solo mostrar una vez creada (guardada en BD) y no cancelada.
            # NOTA: Si por "una vez creada" se refieren a confirmada (estado 'Orden de venta'),
            # cambia la línea de abajo por: if not order.id or order.state not in ('sale', 'done'):
            if not order.id or order.state == 'cancel':
                continue

            partner = order.partner_invoice_id or order.partner_id
            if not partner:
                continue

            partner_company = partner.with_company(order.company_id)

            if partner_company.use_partner_credit_limit and partner_company.credit_limit > 0:
                company_currency = order.company_id.currency_id
                date_ref = order.date_order or fields.Date.today()

                credit_limit = company_currency._convert(
                    partner_company.credit_limit,
                    order.currency_id,
                    order.company_id,
                    date_ref,
                )
                # Punto 1: Solo deuda facturada (partner.credit), ignorando otras órdenes sin facturar
                invoiced_due = company_currency._convert(
                    partner_company.credit,
                    order.currency_id,
                    order.company_id,
                    date_ref,
                )

                available_credit = credit_limit - invoiced_due

                if order.amount_total > available_credit:
                    order.show_credit_limit_warning = True
                    order.credit_limit_excess_amount = order.amount_total - available_credit
                    order.partner_credit_limit = credit_limit
                    order.partner_current_credit = invoiced_due