// Cambiar formularios de pago según el método seleccionado
document.addEventListener('DOMContentLoaded', function() {
    const metodoTarjeta = document.getElementById('tarjeta');
    const metodoTransferencia = document.getElementById('transferencia');
    const formTarjeta = document.getElementById('form-tarjeta');
    const formTransferencia = document.getElementById('form-transferencia');
    
    if (metodoTarjeta && metodoTransferencia) {
        metodoTarjeta.addEventListener('change', function() {
            if (this.checked) {
                formTarjeta.style.display = 'block';
                formTransferencia.style.display = 'none';
            }
        });
        
        metodoTransferencia.addEventListener('change', function() {
            if (this.checked) {
                formTarjeta.style.display = 'none';
                formTransferencia.style.display = 'block';
            }
        });
    }
});

// Actualizar cantidad en el carrito
function actualizarCantidad(productoId) {
    const cantidadInput = document.getElementById(`cantidad-${productoId}`);
    const nuevaCantidad = parseInt(cantidadInput.value);
    
    if (nuevaCantidad > 0) {
        // En una aplicación real, enviaríamos una solicitud al servidor
        // Por ahora, recargamos la página para simular la actualización
        window.location.href = `/actualizar_cantidad/${productoId}?cantidad=${nuevaCantidad}`;
    } else {
        alert('La cantidad debe ser mayor a 0');
    }
}

// Procesar pago
function procesarPago() {
    // Validar formulario
    const metodoPago = document.querySelector('input[name="metodo_pago"]:checked').value;
    let valido = true;
    
    if (metodoPago === 'tarjeta') {
        const numeroTarjeta = document.getElementById('numero_tarjeta').value;
        const nombreTarjeta = document.getElementById('nombre_tarjeta').value;
        const mesVencimiento = document.getElementById('mes_vencimiento').value;
        const anoVencimiento = document.getElementById('ano_vencimiento').value;
        const cvv = document.getElementById('cvv').value;
        
        if (!numeroTarjeta || !nombreTarjeta || !mesVencimiento || !anoVencimiento || !cvv) {
            valido = false;
            alert('Por favor, completa todos los campos de la tarjeta');
        }
    }
    
    const direccion = document.getElementById('direccion').value;
    const ciudad = document.getElementById('ciudad').value;
    const estado = document.getElementById('estado').value;
    const codigoPostal = document.getElementById('codigo_postal').value;
    
    if (!direccion || !ciudad || !estado || !codigoPostal) {
        valido = false;
        alert('Por favor, completa todos los campos de dirección');
    }
    
    if (valido) {
        // En una aplicación real, enviaríamos los datos al servidor
        alert('¡Pedido confirmado! Gracias por tu compra.');
        window.location.href = '/';
    }
}

// Formatear número de tarjeta
document.addEventListener('DOMContentLoaded', function() {
    const numeroTarjeta = document.getElementById('numero_tarjeta');
    if (numeroTarjeta) {
        numeroTarjeta.addEventListener('input', function() {
            let value = this.value.replace(/\s+/g, '').replace(/[^0-9]/gi, '');
            let formattedValue = '';
            
            for (let i = 0; i < value.length; i++) {
                if (i > 0 && i % 4 === 0) {
                    formattedValue += ' ';
                }
                formattedValue += value[i];
            }
            
            this.value = formattedValue;
        });
    }
});