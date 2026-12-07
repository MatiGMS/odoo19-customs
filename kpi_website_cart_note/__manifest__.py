{
    'name': 'KPI+ Website Cart Info',
    'author': 'KPI+',
    'version': '19.0.1.0.0',
    'category': 'Website/Website',
    'depends': ['website_sale', 'sale'],
    'data': [
        'views/sale_order_views.xml',
        'views/website_sale_templates.xml',
    ],
    'assets': {
        'web.assets_frontend': [
            'kpi_website_cart_note/static/src/js/cart_salesperson_info.js',
        ],
    },
    'installable': True,
    'license': 'LGPL-3',
}
