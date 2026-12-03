/** @odoo-module **/

import { patch } from "@web/core/utils/patch";
import { AccountReportFilters } from "@account_reports/components/account_report/filters/filters";

patch(AccountReportFilters.prototype, {
    async selectCurrency(currencyId) {
        if (!this.controller || !this.controller.options) {
            return;
        }
        this.controller.options.selected_currency_id = currencyId;
        await this.controller.reload("selected_currency_id", this.controller.options);
    },
});