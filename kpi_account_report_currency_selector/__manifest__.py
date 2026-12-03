{
    'name': 'KPI Account Reports Currency Selector',
    'version': '18.0.1.0.0',
    'category': 'Accounting/Accounting',
    'summary': 'Permite seleccionar la moneda de visualización en los reportes contables y estados de cuenta.',
    'depends': ['account_reports'],
    'data': [],
    'assets': {
        'web.assets_backend': [
            'kpi_account_report_currency_selector/static/src/components/account_report/filters/filters.js',
            'kpi_account_report_currency_selector/static/src/components/account_report/filters/filters.xml',
        ],
    },
    'installable': True,
    'license': 'OEEL-1',
}