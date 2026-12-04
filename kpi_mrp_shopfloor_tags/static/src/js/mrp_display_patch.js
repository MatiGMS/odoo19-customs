/** @odoo-module **/

import { patch } from "@web/core/utils/patch";
import { onWillStart, onMounted } from "@odoo/owl";
import { makeActiveField } from "@web/model/relational_model/utils";
import { MrpDisplay } from "@mrp_workorder/mrp_display/mrp_display";

patch(MrpDisplay.prototype, {
    setup() {
        super.setup(...arguments);
        this.state.limit = 5000;

        const setupDefault3DaysFilter = () => {
            const searchModel = this.env.searchModel;
            if (!searchModel) {
                return;
            }

            // 1. Limpiar facetas precargadas por defecto (ej: Orden de fabricación lista)
            if (searchModel.facets?.length) {
                const groupIds = [
                    ...new Set(searchModel.facets.map((f) => f.groupId)),
                ];
                for (const groupId of groupIds) {
                    searchModel.deactivateGroup(groupId);
                }
            }

            // 2. Verificar si ya creamos el filtro dinámico para no duplicarlo
            const existing = Object.values(searchModel.searchItems || {}).find(
                (item) => item.description === "Últimos 3 días"
            );
            if (existing) {
                if (!existing.isActive) {
                    searchModel.toggleSearchItem(existing.id);
                }
                return;
            }

            // 3. Calcular fecha límite (Hoy - 3 días en formato YYYY-MM-DD HH:MM:SS)
            const dateLimit = new Date();
            dateLimit.setDate(dateLimit.getDate() - 3);
            const yyyy = dateLimit.getFullYear();
            const mm = String(dateLimit.getMonth() + 1).padStart(2, "0");
            const dd = String(dateLimit.getDate()).padStart(2, "0");
            const formattedDate = `${yyyy}-${mm}-${dd} 00:00:00`;

            // 4. Inyectar y activar el filtro nativo en la barra de búsqueda
            if (typeof searchModel.createNewFilters === "function") {
                searchModel.createNewFilters([
                    {
                        description: "Últimos 3 días",
                        domain: [["create_date", ">=", formattedDate]],
                    },
                ]);
            }
        };

        onWillStart(() => {
            setupDefault3DaysFilter();
        });

        onMounted(() => {
            const hasFilter = Object.values(this.env.searchModel?.searchItems || {}).some(
                (item) => item.description === "Últimos 3 días" && item.isActive
            );
            if (!hasFilter) {
                setupDefault3DaysFilter();
            }
        });
    },

    _makeModelParams() {
        const params = super._makeModelParams(...arguments);

        if (params.config) {
            params.config.limit = 5000;

            const tagFieldDef = {
                name: "shopfloor_tags_data",
                type: "json",
                string: "Datos Etiquetas Taller",
            };

            if (params.config.fields && params.config.activeFields) {
                params.config.fields.shopfloor_tags_data = tagFieldDef;
                params.config.activeFields.shopfloor_tags_data = makeActiveField();
            }

            const woRelated = params.config.activeFields?.workorder_ids?.related;
            if (woRelated && woRelated.fields && woRelated.activeFields) {
                woRelated.fields.shopfloor_tags_data = tagFieldDef;
                woRelated.activeFields.shopfloor_tags_data = makeActiveField();
            }
        }

        return params;
    },
});