from odoo import fields, models


class PurchaseOrderLine(models.Model):
    _inherit = "purchase.order.line"

    is_supplier_usd = fields.Boolean(
        string="Lista proveedor en USD",
        default=False,
    )
    supplier_currency_id = fields.Many2one(
        comodel_name="res.currency",
        string="Moneda proveedor",
        readonly=True,
    )

    def _has_lista_proveedor(self):
        self.ensure_one()
        return (
            "x_studio_lista_proveedor" in self._fields
            and bool(self["x_studio_lista_proveedor"])
        )

    def _is_supplier_currency_usd(self, seller):
        """Devuelve True solo si la moneda en product.supplierinfo es USD (1) o USD mayorista (173)."""
        self.ensure_one()
        if not seller or not seller.currency_id:
            return False
        return seller.currency_id.id in (1, 173)

    def _get_supplierinfo_for_line(self):
        self.ensure_one()
        if not self.product_id or not self.order_id.partner_id:
            return self.env["product.supplierinfo"]
        uom = getattr(self, "product_uom_id", False) or getattr(self, "product_uom", False)
        date_order = (
            self.order_id.date_order.date()
            if self.order_id.date_order
            else fields.Date.context_today(self)
        )
        return self.product_id._select_seller(
            partner_id=self.order_id.partner_id,
            quantity=self.product_qty,
            date=date_order,
            uom_id=uom,
            params={"order_id": self.order_id},
        )

    def _compute_price_unit_and_date_planned_and_name(self):
        super()._compute_price_unit_and_date_planned_and_name()
        for line in self:
            seller = line._get_supplierinfo_for_line()
            if seller:
                line.supplier_currency_id = seller.currency_id
                is_usd = line._is_supplier_currency_usd(seller)
                line.is_supplier_usd = is_usd

                if (
                    "x_studio_lista_proveedor" in seller._fields
                    and "x_studio_lista_proveedor" in line._fields
                ):
                    lista_price = seller["x_studio_lista_proveedor"] or 0.0
                    line["x_studio_lista_proveedor"] = lista_price

                    if is_usd and line.order_id.tasa_conversion:
                        line.price_unit = lista_price * line.order_id.tasa_conversion
                    elif lista_price:
                        line.price_unit = lista_price
            else:
                line.supplier_currency_id = False
                line.is_supplier_usd = False

            # Inicializar siempre los 3 descuentos en 0
            line.discount = 0.0
            line.discount2 = 0.0
            line.discount3 = 0.0