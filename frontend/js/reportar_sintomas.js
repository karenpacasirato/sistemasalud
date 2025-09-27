document.addEventListener('DOMContentLoaded', () => {
    const selectDepartamento = document.getElementById('departamentoSelect');
    const selectMunicipio = document.getElementById('municipioSelect');
    const form = document.getElementById('symptomsForm');

    // Traer rol guardado en login
    const rolUsuario = localStorage.getItem("rol"); // "admin" o "usuario"

    // 🔹 Cargar departamentos desde la API
    fetch('/api/departamentos')
        .then(res => res.json())
        .then(data => {
            if (data.success) {
                data.departamentos.forEach(depto => {
                    const option = document.createElement('option');
                    option.value = depto; // guarda el nombre
                    option.textContent = depto;
                    selectDepartamento.appendChild(option);
                });
            }
        })
        .catch(err => console.error('Error cargando departamentos:', err));

    // 🔹 Cuando cambie el departamento, traer municipios
    selectDepartamento.addEventListener('change', () => {
        const departamento = selectDepartamento.value;

        // Reset municipios
        selectMunicipio.innerHTML = '<option value="">Seleccione un municipio</option>';
        selectMunicipio.disabled = true;

        if (departamento) {
            fetch(`/api/municipios/${departamento}`)
                .then(res => res.json())
                .then(data => {
                    if (data.success) {
                        data.municipios.forEach(muni => {
                            const option = document.createElement('option');
                            option.value = muni;
                            option.textContent = muni;
                            selectMunicipio.appendChild(option);
                        });
                        selectMunicipio.disabled = false;
                    }
                })
                .catch(err => console.error('Error cargando municipios:', err));
        }
    });

    // 🔹 Toggle de síntomas
    window.toggleSymptom = function(card) {
        const checkbox = card.querySelector('input[type="checkbox"]');
        checkbox.checked = !checkbox.checked;
        card.classList.toggle('selected', checkbox.checked);

        if (checkbox.value === 'otro') {
            document.getElementById('otroSintomaGrupo').style.display = checkbox.checked ? 'block' : 'none';
        }
    };

    // 🔹 Enviar formulario
    form.addEventListener('submit', (e) => {
        e.preventDefault();

        const formData = new FormData(form);
        const sintomas = formData.getAll('sintomas');

        if (sintomas.includes('otro')) {
            const otro = formData.get('otro_sintoma');
            if (otro) {
                sintomas.push(otro);
            }
        }

        const reportData = {
            usuario: formData.get('usuario'),
            departamento: formData.get('departamento'),
            municipio: formData.get('municipio'),
            edad: parseInt(formData.get('edad')),
            sintomas: sintomas,
            frecuencia: formData.get('frecuencia'),
            comentarios: formData.get('comentarios')
        };

        fetch('/api/reporte_sintomas', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(reportData)
        })
        .then(res => res.json())
        .then(data => {
            if (data.success) {
                alert('✅ Reporte enviado correctamente');
                form.reset();
                selectMunicipio.innerHTML = '<option value="">Primero selecciona departamento</option>';
                selectMunicipio.disabled = true;
                document.getElementById('otroSintomaGrupo').style.display = 'none';
            } else {
                alert('❌ Error al enviar el reporte');
            }
        })
        .catch(err => {
            console.error(err);
            alert('❌ Error de conexión con el servidor');
        });
    });

    // 🔹 Mostrar gráfico (SOLO si es admin)
    window.mostrarGrafico = async function () {
        if (rolUsuario !== "admin") {
            alert("⚠️ No tienes permisos para ver gráficos");
            return;
        }

        try {
            const resp = await fetch("http://localhost:5000/api/estadisticas-sintomas");
            const data = await resp.json();

            if (!data || !data.sintomas_mas_comunes) {
                console.error("No hay datos de síntomas");
                return;
            }

            const labels = data.sintomas_mas_comunes.map(item => item.nombre);
            const valores = data.sintomas_mas_comunes.map(item => item.cantidad);

            if (window.graficoSintomasInstance) {
                window.graficoSintomasInstance.destroy();
            }

            const ctx = document.getElementById("graficoSintomas").getContext("2d");
            window.graficoSintomasInstance = new Chart(ctx, {
                type: "bar",
                data: {
                    labels: labels,
                    datasets: [{
                        label: "Síntomas más comunes",
                        data: valores,
                        backgroundColor: "rgba(75, 192, 192, 0.6)",
                        borderColor: "rgba(75, 192, 192, 1)",
                        borderWidth: 1
                    }]
                },
                options: {
                    responsive: true,
                    scales: {
                        y: {
                            beginAtZero: true,
                            title: {
                                display: true,
                                text: "Cantidad de reportes"
                            }
                        },
                        x: {
                            title: {
                                display: true,
                                text: "Síntomas"
                            }
                        }
                    }
                }
            });

        } catch (error) {
            console.error("Error generando gráfico:", error);
        }
    };

    // 🔹 Además, ocultar botones/controles si es usuario
    if (rolUsuario === "usuario") {
        const btnGrafico = document.querySelector(".show-chart-btn");
        const graficoContainer = document.getElementById("graficoContainer");
        const graficoSintomas = document.getElementById("grafico-container");

        if (btnGrafico) btnGrafico.style.display = "none";
        if (graficoContainer) graficoContainer.style.display = "none";
        if (graficoSintomas) graficoSintomas.style.display = "none";
    }
});
