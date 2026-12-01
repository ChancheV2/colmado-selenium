"""
Colmado Don Gabo - Inventario
App web (Flask + SQLite) con login y CRUD de productos.
"""
import os
import sqlite3
from functools import wraps

from flask import (Flask, abort, flash, g, redirect, render_template,
                   request, session, url_for)
from werkzeug.security import check_password_hash, generate_password_hash

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

CATEGORIAS = ["Bebidas", "Víveres", "Lácteos", "Limpieza", "Snacks", "Otros"]

# Reglas de validación (son las mismas que se prueban en los casos de límites)
NOMBRE_MIN, NOMBRE_MAX = 3, 50
PRECIO_MIN, PRECIO_MAX = 1.00, 50000.00
CANTIDAD_MIN, CANTIDAD_MAX = 0, 9999
USUARIO_MIN, USUARIO_MAX = 4, 20
CLAVE_MIN, CLAVE_MAX = 6, 20
BUSQUEDA_MAX = 50

PRODUCTOS_INICIALES = [
    ("Refresco Rojo 2L", "Bebidas", 95.00, 24),
    ("Arroz Selecto 5 lb", "Víveres", 210.00, 40),
    ("Salami Induveca 1 lb", "Víveres", 185.00, 15),
    ("Leche Rica 1L", "Lácteos", 80.00, 30),
    ("Cloro 1 galón", "Limpieza", 120.00, 12),
]


def create_app(db_path=None):
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "colmado-dev-key")
    app.config["DATABASE"] = db_path or os.environ.get(
        "COLMADO_DB", os.path.join(BASE_DIR, "colmado.db"))

    # ---------------- Base de datos ----------------
    def get_db():
        if "db" not in g:
            g.db = sqlite3.connect(app.config["DATABASE"])
            g.db.row_factory = sqlite3.Row
        return g.db

    @app.teardown_appcontext
    def close_db(_exc):
        db = g.pop("db", None)
        if db is not None:
            db.close()

    def init_db():
        """Crea las tablas y deja la data inicial (se usa también para resetear en las pruebas)."""
        con = sqlite3.connect(app.config["DATABASE"])
        con.executescript("""
            DROP TABLE IF EXISTS productos;
            DROP TABLE IF EXISTS usuarios;
            CREATE TABLE usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                usuario TEXT UNIQUE NOT NULL,
                clave TEXT NOT NULL,
                nombre TEXT NOT NULL
            );
            CREATE TABLE productos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                categoria TEXT NOT NULL,
                precio REAL NOT NULL,
                cantidad INTEGER NOT NULL
            );
        """)
        con.execute("INSERT INTO usuarios (usuario, clave, nombre) VALUES (?, ?, ?)",
                    ("gabriel", generate_password_hash("Colmado2026"), "Gabriel Sánchez"))
        con.executemany(
            "INSERT INTO productos (nombre, categoria, precio, cantidad) VALUES (?, ?, ?, ?)",
            PRODUCTOS_INICIALES)
        con.commit()
        con.close()

    app.init_db = init_db
    if not os.path.exists(app.config["DATABASE"]):
        init_db()

    # ---------------- Helpers ----------------
    def login_requerido(vista):
        @wraps(vista)
        def envoltura(*args, **kwargs):
            if "usuario" not in session:
                flash("Debes iniciar sesión para entrar.", "error")
                return redirect(url_for("login"))
            return vista(*args, **kwargs)
        return envoltura

    def validar_producto(form):
        """Devuelve (datos, errores). Los mensajes son los que verifican las pruebas."""
        errores = []
        nombre = form.get("nombre", "").strip()
        categoria = form.get("categoria", "")
        precio_txt = form.get("precio", "").strip()
        cantidad_txt = form.get("cantidad", "").strip()

        if not nombre:
            errores.append("El nombre es obligatorio.")
        elif len(nombre) < NOMBRE_MIN or len(nombre) > NOMBRE_MAX:
            errores.append(f"El nombre debe tener entre {NOMBRE_MIN} y {NOMBRE_MAX} caracteres.")

        if categoria not in CATEGORIAS:
            errores.append("Selecciona una categoría válida.")

        precio = None
        if not precio_txt:
            errores.append("El precio es obligatorio.")
        else:
            try:
                precio = round(float(precio_txt), 2)
                if precio < PRECIO_MIN or precio > PRECIO_MAX:
                    errores.append(
                        f"El precio debe estar entre RD$ {PRECIO_MIN:,.2f} y RD$ {PRECIO_MAX:,.2f}.")
            except ValueError:
                errores.append("El precio debe ser un número.")

        cantidad = None
        if not cantidad_txt:
            errores.append("La cantidad es obligatoria.")
        else:
            try:
                cantidad = int(cantidad_txt)
                if cantidad < CANTIDAD_MIN or cantidad > CANTIDAD_MAX:
                    errores.append(
                        f"La cantidad debe estar entre {CANTIDAD_MIN} y {CANTIDAD_MAX}.")
            except ValueError:
                errores.append("La cantidad debe ser un número entero.")

        datos = {"nombre": nombre, "categoria": categoria,
                 "precio": precio_txt, "cantidad": cantidad_txt}
        return datos, errores, precio, cantidad

    # ---------------- Rutas: sesión ----------------
    @app.route("/")
    def inicio():
        return redirect(url_for("productos" if "usuario" in session else "login"))

    @app.route("/login", methods=["GET", "POST"])
    def login():
        usuario = ""
        if request.method == "POST":
            usuario = request.form.get("usuario", "").strip()
            clave = request.form.get("clave", "")
            error = None
            if not usuario or not clave:
                error = "Usuario y contraseña son obligatorios."
            elif not (USUARIO_MIN <= len(usuario) <= USUARIO_MAX):
                error = f"El usuario debe tener entre {USUARIO_MIN} y {USUARIO_MAX} caracteres."
            elif not (CLAVE_MIN <= len(clave) <= CLAVE_MAX):
                error = f"La contraseña debe tener entre {CLAVE_MIN} y {CLAVE_MAX} caracteres."
            else:
                fila = get_db().execute(
                    "SELECT * FROM usuarios WHERE usuario = ?", (usuario,)).fetchone()
                if fila is None or not check_password_hash(fila["clave"], clave):
                    error = "Usuario o contraseña incorrectos."
                else:
                    session.clear()
                    session["usuario"] = fila["usuario"]
                    session["nombre"] = fila["nombre"]
                    flash(f"Bienvenido, {fila['nombre']}.", "ok")
                    return redirect(url_for("productos"))
            flash(error, "error")
        return render_template("login.html", usuario=usuario)

    @app.route("/logout")
    def logout():
        session.clear()
        flash("Sesión cerrada correctamente.", "ok")
        return redirect(url_for("login"))

    # ---------------- Rutas: CRUD productos ----------------
    @app.route("/productos")
    @login_requerido
    def productos():
        q = request.args.get("q", "").strip()
        db = get_db()
        if len(q) > BUSQUEDA_MAX:
            flash(f"La búsqueda no puede tener más de {BUSQUEDA_MAX} caracteres.", "error")
            filas = db.execute("SELECT * FROM productos ORDER BY id").fetchall()
            q = ""
        elif q:
            filas = db.execute(
                "SELECT * FROM productos WHERE nombre LIKE ? OR categoria LIKE ? ORDER BY id",
                (f"%{q}%", f"%{q}%")).fetchall()
        else:
            filas = db.execute("SELECT * FROM productos ORDER BY id").fetchall()
        return render_template("productos.html", productos=filas, q=q)

    @app.route("/productos/nuevo", methods=["GET", "POST"])
    @login_requerido
    def producto_nuevo():
        datos = {"nombre": "", "categoria": "", "precio": "", "cantidad": ""}
        if request.method == "POST":
            datos, errores, precio, cantidad = validar_producto(request.form)
            if not errores:
                db = get_db()
                db.execute(
                    "INSERT INTO productos (nombre, categoria, precio, cantidad) VALUES (?, ?, ?, ?)",
                    (datos["nombre"], datos["categoria"], precio, cantidad))
                db.commit()
                flash(f"Producto \"{datos['nombre']}\" registrado correctamente.", "ok")
                return redirect(url_for("productos"))
            for e in errores:
                flash(e, "error")
        return render_template("producto_form.html", datos=datos, categorias=CATEGORIAS,
                               titulo="Nuevo producto", boton="Guardar")

    @app.route("/productos/<int:pid>/editar", methods=["GET", "POST"])
    @login_requerido
    def producto_editar(pid):
        db = get_db()
        fila = db.execute("SELECT * FROM productos WHERE id = ?", (pid,)).fetchone()
        if fila is None:
            abort(404)
        datos = {"nombre": fila["nombre"], "categoria": fila["categoria"],
                 "precio": f"{fila['precio']:.2f}", "cantidad": str(fila["cantidad"])}
        if request.method == "POST":
            datos, errores, precio, cantidad = validar_producto(request.form)
            if not errores:
                db.execute(
                    "UPDATE productos SET nombre = ?, categoria = ?, precio = ?, cantidad = ? WHERE id = ?",
                    (datos["nombre"], datos["categoria"], precio, cantidad, pid))
                db.commit()
                flash(f"Producto \"{datos['nombre']}\" actualizado correctamente.", "ok")
                return redirect(url_for("productos"))
            for e in errores:
                flash(e, "error")
        return render_template("producto_form.html", datos=datos, categorias=CATEGORIAS,
                               titulo="Editar producto", boton="Actualizar")

    @app.route("/productos/<int:pid>/eliminar", methods=["GET", "POST"])
    @login_requerido
    def producto_eliminar(pid):
        db = get_db()
        fila = db.execute("SELECT * FROM productos WHERE id = ?", (pid,)).fetchone()
        if fila is None:
            abort(404)
        if request.method == "POST":
            db.execute("DELETE FROM productos WHERE id = ?", (pid,))
            db.commit()
            flash(f"Producto \"{fila['nombre']}\" eliminado.", "ok")
            return redirect(url_for("productos"))
        return render_template("confirmar_eliminar.html", producto=fila)

    @app.errorhandler(404)
    def no_encontrado(_e):
        return render_template("404.html"), 404

    return app


if __name__ == "__main__":
    create_app().run(debug=True, port=5000)
