/** @odoo-module **/

document.addEventListener('change', function (e) {
    if (!e.target.classList.contains('ws_info_input')) return;
    fetch('/shop/cart/update_ws_info', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            jsonrpc: '2.0',
            method: 'call',
            params: { field_name: e.target.name, field_value: e.target.value },
        }),
    })
    .then(r => r.json())
    .then(d => { if (d.result?.status === 'success' && d.result?.reload) window.location.reload(); });
});

document.addEventListener('click', function (e) {
    const btn = e.target.closest('#btn_create_quotation');
    if (!btn) return;

    const feedback = document.getElementById('ws_quotation_feedback');
    const partnerId = document.getElementById('ws_partner_id')?.value || '';
    const indications = document.getElementById('ws_indications')?.value || '';

    if (!partnerId) {
        if (feedback) feedback.innerHTML = '<div class="alert alert-warning mb-0">Debes seleccionar un <strong>Cliente Existente</strong>.</div>';
        return;
    }

    btn.disabled = true;
    btn.innerHTML = '<i class="fa fa-spinner fa-spin me-2"/> Generando cotización...';

    fetch('/shop/cart/create_quotation', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            jsonrpc: '2.0',
            method: 'call',
            params: { partner_id: partnerId, ws_indications: indications },
        }),
    })
    .then(r => r.json())
    .then(d => {
        if (d.result?.status === 'success') {
            if (feedback) {
                feedback.innerHTML = `
                    <div class="alert alert-success mb-0">
                        Cotización <strong>${d.result.order_name}</strong> creada.
                        <div class="mt-2 d-flex gap-2">
                            <a href="${d.result.backend_url}" target="_blank" class="btn btn-sm btn-success">Abrir en Ventas</a>
                            <a href="/shop" class="btn btn-sm btn-outline-secondary">Seguir armando pedidos</a>
                        </div>
                    </div>`;
            }
            btn.innerHTML = '<i class="fa fa-check me-2"/> Cotización creada';
        } else {
            const msg = d.result?.message || d.error?.data?.message || 'Error al crear la cotización.';
            if (feedback) feedback.innerHTML = `<div class="alert alert-danger mb-0">${msg}</div>`;
            btn.disabled = false;
            btn.innerHTML = '<i class="fa fa-file-text-o me-2"/> Crear Cotización (Sin pago web)';
        }
    })
    .catch(() => {
        if (feedback) feedback.innerHTML = '<div class="alert alert-danger mb-0">Error de conexión.</div>';
        btn.disabled = false;
        btn.innerHTML = '<i class="fa fa-file-text-o me-2"/> Crear Cotización (Sin pago web)';
    });
});