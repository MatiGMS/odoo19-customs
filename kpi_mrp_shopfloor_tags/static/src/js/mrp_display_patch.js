/** @odoo-module **/

import { patch } from "@web/core/utils/patch";
import { onWillStart } from "@odoo/owl";
import { makeActiveField } from "@web/model/relational_model/utils";
import { MrpDisplay } from "@mrp_workorder/mrp_display/mrp_display";

patch(MrpDisplay.prototype, {
    setup() {
        super.setup(...arguments);

        // 1. Anular límite de 40 registros por página
        this.state.limit = 5000;

        // 2. Vaciar filtros por defecto en el SearchModel al inicializar
        onWillStart(() => {
            if (this.env.searchModel && this.env.searchModel.facets?.length) {
                const groupIds = [
                    ...new Set(this.env.searchModel.facets.map((f) => f.groupId)),
                ];
                for (const groupId of groupIds) {
                    this.env.searchModel.deactivateGroup(groupId);
                }
            }
        });
    },

    _makeModelParams() {
        const params = super._makeModelParams(...arguments);

        if (params.config) {
            // Eliminar paginación de 40 registros
            params.config.limit = 5000;

            const tagFieldDef = {
                name: "shopfloor_tags_data",
                type: "json",
                string: "Datos Etiquetas Taller",
            };

            // Registrar definición en 'fields' y 'activeFields' del modelo raíz
            if (params.config.fields && params.config.activeFields) {
                params.config.fields.shopfloor_tags_data = tagFieldDef;
                params.config.activeFields.shopfloor_tags_data = makeActiveField();
            }

            // Registrar definición en el submodelo 'workorder_ids' (pestaña Información general)
            const woRelated = params.config.activeFields?.workorder_ids?.related;
            if (woRelated && woRelated.fields && woRelated.activeFields) {
                woRelated.fields.shopfloor_tags_data = tagFieldDef;
                woRelated.activeFields.shopfloor_tags_data = makeActiveField();
            }
        }

        return params;
    },
});