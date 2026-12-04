# -*- coding: utf-8 -*-
{
    'name': 'KPI+ MRP Shop Floor Tags & Full View',
    'version': '19.0.1.6.0',
    'category': 'Manufacturing/Manufacturing',
    'summary': 'Etiquetas de MO, paginación completa y filtro últimos 3 días en Shop Floor',
    'depends': ['mrp', 'mrp_workorder'],
    'data': [],
    'assets': {
        'web.assets_backend': [
            'kpi_mrp_shopfloor_tags/static/src/js/mrp_display_patch.js',
            'kpi_mrp_shopfloor_tags/static/src/scss/mrp_workorder_tags.scss',
            'kpi_mrp_shopfloor_tags/static/src/xml/mrp_workorder_tags.xml',
        ],
    },
    'installable': True,
    'application': False,
    'license': 'OPL-1',
}