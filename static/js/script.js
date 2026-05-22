document.addEventListener('DOMContentLoaded', () => {
    const rolSelect = document.getElementById('rol');
    const datosFisicos = document.getElementById('datosFisicos');
    const edadInput = document.getElementById('edad');
    const categoryHint = document.getElementById('categoryHint');
    const pesoInput = document.getElementById('peso');
    const estaturaInput = document.getElementById('estatura');

    // Manejo dinámico de la sección de Datos Físicos
    if (rolSelect) {
        rolSelect.addEventListener('change', (e) => {
            if (e.target.value === 'Deportista' || e.target.value === 'Acompañante') {
                datosFisicos.classList.remove('hidden');
                // Hacemos requeridos los campos
                pesoInput.required = true;
                estaturaInput.required = true;
                
                // Animación de entrada suave
                datosFisicos.style.opacity = 0;
                datosFisicos.style.transform = 'translateY(-15px)';
                setTimeout(() => {
                    datosFisicos.style.transition = 'all 0.4s cubic-bezier(0.16, 1, 0.3, 1)';
                    datosFisicos.style.opacity = 1;
                    datosFisicos.style.transform = 'translateY(0)';
                }, 50);
            } else {
                datosFisicos.classList.add('hidden');
                // Quitamos el required y limpiamos los valores si es acompañante
                pesoInput.required = false;
                estaturaInput.required = false;
                pesoInput.value = '';
                estaturaInput.value = '';
            }
        });
    }

    // Cálculo dinámico de categoría por edad para el Judo / Deportes
    // Se adapta a las edades estándar, pero puedes modificar los rangos
    if (edadInput) {
        edadInput.addEventListener('input', (e) => {
            const edad = parseInt(e.target.value);
            if (isNaN(edad) || edad < 1) {
                categoryHint.textContent = '';
                return;
            }
            
            let categoria = '';
            // Rangos sugeridos para interclubes
            if (edad <= 12) {
                categoria = 'Sugerencia de Categoría: Infantil 🧒';
            } else if (edad >= 13 && edad <= 17) {
                categoria = 'Sugerencia de Categoría: Juvenil 🧑';
            } else if (edad >= 18 && edad <= 29) {
                categoria = 'Sugerencia de Categoría: Mayores / Senior 🥇';
            } else {
                categoria = 'Sugerencia de Categoría: Veterano 🏆';
            }
            
            categoryHint.style.opacity = 0;
            setTimeout(() => {
                categoryHint.textContent = categoria;
                categoryHint.style.transition = 'opacity 0.3s ease';
                categoryHint.style.opacity = 1;
            }, 100);
        });
    }

    // Desaparecer los flash messages automáticamente después de 5 segundos
    const flashes = document.querySelectorAll('.flash');
    if (flashes.length > 0) {
        setTimeout(() => {
            flashes.forEach(flash => {
                flash.style.transition = 'opacity 0.5s ease';
                flash.style.opacity = 0;
                setTimeout(() => flash.remove(), 500);
            });
        }, 5000);
    }
});
