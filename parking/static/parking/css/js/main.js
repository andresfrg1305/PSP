// Función para actualizar los vehículos cuando se selecciona un residente
document.addEventListener('DOMContentLoaded', function() {
    const residenteSelect = document.getElementById('id_residente');
    const vehiculoSelect = document.getElementById('id_vehiculo');
    
    if (residenteSelect && vehiculoSelect) {
        residenteSelect.addEventListener('change', function() {
            const residenteId = this.value;
            
            if (residenteId) {
                fetch(`/api/residentes/${residenteId}/vehiculos/`)
                    .then(response => response.json())
                    .then(data => {
                        vehiculoSelect.innerHTML = '<option value="">No especificar vehículo</option>';
                        
                        data.forEach(vehiculo => {
                            const option = document.createElement('option');
                            option.value = vehiculo.id;
                            option.textContent = `${vehiculo.placa} - ${vehiculo.marca} ${vehiculo.modelo}`;
                            vehiculoSelect.appendChild(option);
                        });
                    })
                    .catch(error => console.error('Error:', error));
            } else {
                vehiculoSelect.innerHTML = '<option value="">No especificar vehículo</option>';
            }
        });
    }
    
    // Activar tooltips
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
    
    // Auto-ocultar mensajes después de 5 segundos
    const alertMessages = document.querySelectorAll('.alert');
    alertMessages.forEach(alert => {
        setTimeout(() => {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }, 5000);
    });
});