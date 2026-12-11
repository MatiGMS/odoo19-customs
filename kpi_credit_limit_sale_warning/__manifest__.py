{
    'name': 'Advertencia de Límite de Crédito en Ventas y Entregas',
    'version': '19.0.1.1.0',
    'category': 'Sales',
    'summary': 'Muestra advertencia de límite de crédito (solo deuda facturada) en órdenes de venta creadas y órdenes de entrega.',
    'depends': ['sale_management', 'account', 'stock'],
    'data': [
        'views/sale_order_views.xml',
        'views/stock_picking_views.xml',
    ],
    'installable': True,
    'application': False,
    'license': 'LGPL-3',
}