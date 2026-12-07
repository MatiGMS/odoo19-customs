from odoo import models, fields


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    ws_indications = fields.Text(string="Indicaciones (Web)", copy=False)