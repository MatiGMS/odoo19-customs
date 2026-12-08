/** @odoo-module **/

import { patch } from "@web/core/utils/patch";
import { onWillStart, onMounted } from "@odoo/owl";
import { makeActiveField } from "@web/model/relational_model/utils";
import { MrpDisplay } from "@mrp_workorder/mrp_display/mrp_display";

patch(MrpDisplay.prototype, {
    setup() {
        super.setup(...arguments);

        // 1. Definir paginación de 70 tarjetas por página (en lugar de 40)
        this.state.limit = 70;

        const setupDefault3DaysFilter = () => {
            const searchModel = this.env.searchModel;
            if (!searchModel) {
                return;
            }

            // 2. Limpiar facetas precargadas por defecto (ej: Orden de fabricación lista)
            if (searchModel.facets?.length) {
                const groupIds = [
                    ...new Set(searchModel.facets.map((f) => f.groupId)),
                ];
                for (const groupId of groupIds) {
                    searchModel.deactivateGroup(groupId);
                }
            }

            // 3. Evitar duplicación si el filtro dinámico ya existe
            const existing = Object.values(searchModel.searchItems || {}).find(
                (item) => item.description === "Últimos 3 días"
            );
            if (existing) {
                if (!existing.isActive) {
                    searchModel.toggleSearchItem(existing.id);
                }
                return;
            }

            // 4. Calcular fecha límite (Hoy - 3 días)
            const dateLimit = new Date();
            dateLimit.setDate(dateLimit.getDate() - 3);
            const yyyy = dateLimit.getFullYear();
            const mm = String(dateLimit.getMonth() + 1).padStart(2, "0");
            const dd = String(dateLimit.getDate()).padStart(2, "0");
            const formattedDate = `${yyyy}-${mm}-${dd} 00:00:00`;

            // 5. Activar filtro por defecto en la barra de búsqueda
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
            // 6. Sincronizar límite inicial de RelationalModel a 70 registros
            params.config.limit = 100;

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