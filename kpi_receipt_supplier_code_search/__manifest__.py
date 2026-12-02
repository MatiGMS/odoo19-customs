{
    'name': 'Búsqueda por Código de Proveedor en Recepciones',
    'version': '19.0.1.0.0',
    'category': 'Inventory/Inventory',
    'summary': 'Permite buscar productos por su código de proveedor en las líneas de transferencias de inventario.',
    'author': 'Tu Empresa',
    'depends': ['stock', 'purchase'],
    'data': [
        'views/stock_picking_views.xml',
    ],
    'installable': True,
    'application': False,
    'license': 'LGPL-3',
}