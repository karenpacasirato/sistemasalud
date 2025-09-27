// ======================
// LOGIN
// ======================
document.getElementById("loginForm").addEventListener("submit", async function (e) {
    e.preventDefault();

    const usuario = e.target.usuario.value;
    const contraseña = e.target.contraseña.value;

    try {
        const res = await fetch("/api/login", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ usuario, contraseña })
        });

        const result = await res.json();

        if (result.success) {
            // Guardar usuario y rol en localStorage
            localStorage.setItem("usuario", result.usuario);
            localStorage.setItem("rol", result.rol);

            // Redirigir al dashboard
            window.location.href = "/dashboard";
        } else {
            alert(result.message || "❌ Usuario o contraseña incorrectos");
        }
    } catch (err) {
        console.error("Error en login:", err);
        alert("⚠️ Ocurrió un error al iniciar sesión");
    }
});

// ======================
// FUNCIONES AUXILIARES
// ======================
function getUsuarioActual() {
    return localStorage.getItem("usuario"); // devuelve string o null
}

function getRolActual() {
    return localStorage.getItem("rol"); // "admin" o "usuario"
}

// ======================
// PROTECCIÓN DE RUTAS
// ======================
// Llamar esta función en páginas restringidas
function protegerPaginaAdmin() {
    const rol = getRolActual();
    if (rol !== "admin") {
        alert("⛔ No tienes permiso para acceder a esta sección");
        window.location.href = "/dashboard";
    }
}

// ======================
// MENÚ SEGÚN ROL
// ======================
// Llamar en el dashboard o navbar
function ajustarMenuPorRol() {
    const rol = getRolActual();
    const linkProyecciones = document.getElementById("proyecciones-link");

    if (rol !== "admin" && linkProyecciones) {
        linkProyecciones.style.display = "none"; // oculta link solo para usuarios normales
    }
}
