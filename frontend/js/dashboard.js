document.getElementById("campañaForm").addEventListener("submit", async function (e) {
    e.preventDefault();
    const rol = localStorage.getItem("rol");
    if (rol !== "admin") {
        alert("Solo los administradores pueden registrar campañas.");
        return;
    }

    const nombre = e.target.nombre.value;
    const fecha = e.target.fecha.value;
    const descripcion = e.target.descripcion.value;

    const res = await fetch("/api/campañas", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ nombre, fecha, descripcion })
    });

    const result = await res.json();
    if (result.success) {
        alert("Campaña registrada correctamente.");
        e.target.reset();
    } else {
        alert("Hubo un error al registrar la campaña.");
    }
});
