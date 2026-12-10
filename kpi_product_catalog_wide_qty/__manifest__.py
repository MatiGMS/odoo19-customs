{
    'name': 'Product Catalog - Wide Quantity Input',
    'version': '19.0.1.0.0',
    'category': 'Sales',
    'summary': 'Aumenta el ancho del campo de cantidad en el catálogo de productos',
    'depends': ['product'],
    'assets': {
        'web.assets_backend': [
            'product_catalog_wide_qty/static/src/scss/catalog_qty.scss',
        ],
    },
    'installable': True,
    'application': False,
    'license': 'LGPL-3',
}