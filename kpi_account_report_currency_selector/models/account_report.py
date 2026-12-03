from odoo import models, fields


class AccountReport(models.Model):
    _inherit = 'account.report'

    def _inject_currency_options(self, options, previous_options=None):
        company = self.env.company
        currencies = self.env['res.currency'].search([('active', '=', True)])

        selected_currency_id = company.currency_id.id
        if previous_options and previous_options.get('selected_currency_id'):
            prev_id = previous_options['selected_currency_id']
            if prev_id in currencies.ids:
                selected_currency_id = prev_id

        selected_currency = self.env['res.currency'].browse(selected_currency_id)

        options['selected_currency_id'] = selected_currency.id
        options['selected_currency_name'] = selected_currency.name
        options['selected_currency_symbol'] = selected_currency.symbol
        options['available_currencies'] = [
            {
                'id': c.id,
                'name': c.name,
                'symbol': c.symbol,
                'selected': c.id == selected_currency.id,
            }
            for c in currencies
        ]
        return options

    def _get_options(self, previous_options=None):
        options = super()._get_options(previous_options=previous_options)
        return self._inject_currency_options(options, previous_options=previous_options)

    def get_options(self, previous_options=None):
        options = super().get_options(previous_options=previous_options)
        return self._inject_currency_options(options, previous_options=previous_options)

    def _get_lines(self, options, all_column_groups_expression_totals=None, warnings=None):
        lines = super()._get_lines(
            options,
            all_column_groups_expression_totals=all_column_groups_expression_totals,
            warnings=warnings,
        )

        company_currency = self.env.company.currency_id
        target_currency_id = options.get('selected_currency_id')

        if not target_currency_id or target_currency_id == company_currency.id:
            return lines

        target_currency = self.env['res.currency'].browse(target_currency_id)
        conversion_date = (
            fields.Date.from_string(options['date']['date_to'])
            if options.get('date', {}).get('date_to')
            else fields.Date.context_today(self)
        )

        for line in lines:
            for column in line.get('columns', []):
                if column.get('figure_type') == 'monetary' and column.get('no_format') is not None:
                    converted_val = company_currency._convert(
                        column['no_format'],
                        target_currency,
                        self.env.company,
                        conversion_date,
                    )
                    column['no_format'] = converted_val
                    column['name'] = self.format_value(
                        options,
                        converted_val,
                        currency=target_currency,
                        figure_type='monetary',
                        blank_if_zero=column.get('blank_if_zero', False),
                    )

        return lines