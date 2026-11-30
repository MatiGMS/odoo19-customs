from odoo import api, fields, models


class PurchaseOrder(models.Model):
    _inherit = "purchase.order"

    tasa_conversion = fields.Monetary(
        string="Tasa de conversión",
        currency_field="currency_id",
        default=0.0,
        help="Tasa de conversión para multiplicar los precios de lista de proveedor en USD (ID 1) o USD mayorista (ID 173).",
    )

    @api.onchange("tasa_conversion")
    def _onchange_tasa_conversion(self):
        for order in self:
            for line in order.order_line:
                seller = line._get_supplierinfo_for_line()
                if seller:
                    line.supplier_currency_id = seller.currency_id
                    is_usd = line._is_supplier_currency_usd(seller)
                    line.is_supplier_usd = is_usd

                    if is_usd and line._has_lista_proveedor():
                        base_price = line["x_studio_lista_proveedor"]
                        if order.tasa_conversion:
                            line.price_unit = base_price * order.tasa_conversion
                        else:
                            line.price_unit = base_price