# -*- coding: utf-8 -*-
from odoo import models, fields, api


class MrpProduction(models.Model):
    _inherit = 'mrp.production'

    shopfloor_tags_data = fields.Json(
        string='Datos Etiquetas Taller',
        compute='_compute_shopfloor_tags_data',
    )

    @api.depends('tag_ids', 'tag_ids.name', 'tag_ids.color')
    def _compute_shopfloor_tags_data(self):
        for mo in self:
            mo.shopfloor_tags_data = [
                {
                    'id': tag.id,
                    'name': tag.name,
                    'color': tag.color or 0,
                }
                for tag in mo.tag_ids
            ] if mo.tag_ids else []


class MrpWorkorder(models.Model):
    _inherit = 'mrp.workorder'

    shopfloor_tags_data = fields.Json(
        string='Datos Etiquetas Taller',
        related='production_id.shopfloor_tags_data',
        readonly=True,
    )