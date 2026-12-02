from odoo import api, models
from odoo.osv import expression


class ProductProduct(models.Model):
    _inherit = 'product.product'

    @api.model
    def name_search(self, name='', domain=None, operator='ilike', limit=100):
        # 1. Ejecutar la búsqueda estándar de Odoo 19 primero
        results = super().name_search(name=name, domain=domain, operator=operator, limit=limit)

        # 2. Si hay texto escrito y aún no llegamos al límite, buscar por código de proveedor
        if name and operator in ('ilike', 'like', '=ilike', '=like', '=') and len(results) < limit:
            existing_ids = {res[0] for res in results}
            supplier_domain = [
                '|',
                ('seller_ids.product_code', operator, name),
                ('product_tmpl_id.seller_ids.product_code', operator, name),
            ]
            if domain:
                supplier_domain = expression.AND([domain, supplier_domain])
            if existing_ids:
                supplier_domain = expression.AND([supplier_domain, [('id', 'not in', list(existing_ids))]])

            extra_products = self.search_fetch(
                supplier_domain,
                ['display_name'],
                limit=limit - len(results),
            )
            results.extend((prod.id, prod.display_name) for prod in extra_products)

        return results