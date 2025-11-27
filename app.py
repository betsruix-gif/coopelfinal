from flask import Flask, render_template, request, redirect, url_for, flash, session
from pymongo import MongoClient
from bson.objectid import ObjectId
import os
import hashlib

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET", "dev-secret")

MONGO_URI = os.environ.get("MONGO_URI", "mongodb+srv://Admin:admin123@cluster0.3wpkqiz.mongodb.net/coopel")

try:
    client = MongoClient(
        MONGO_URI,
        tls=True,
        tlsAllowInvalidCertificates=False,
        serverSelectionTimeoutMS=10000
    )
    db = client.get_default_database()
    print("Conexión segura establecida con MongoDB Atlas")
except Exception as e:
    print("Conexión segura falló, intentando modo escolar...")
    try:
        client = MongoClient(
            MONGO_URI,
            tls=True,
            tlsAllowInvalidCertificates=True,
            serverSelectionTimeoutMS=10000
        )
        db = client.get_default_database()
        print(" Conexión establecida con MongoDB Atlas (modo escolar sin SSL)")
    except Exception as e:
        db = None
        print(" No se pudo conectar con MongoDB Atlas:", e)

# Datos de ejemplo para productos (ampliados a 6 productos por categoría)
productos_ejemplo = [
    # Juguetes (6 productos)
    {
        "_id": ObjectId(),
        "nombre": "Lego Classic",
        "descripcion": "Set de construcción creativa con 1500 piezas",
        "precio": 899.99,
        "categoria": "juguetes",
        "imagen": "img/productos/lego.jpg",
        "destacado": True
    },
    {
        "_id": ObjectId(),
        "nombre": "Muñeca Barbie",
        "descripcion": "Muñeca Barbie Fashionista con 2 vestidos",
        "precio": 499.50,
        "categoria": "juguetes",
        "imagen": "img/productos/barbie.jpg",
        "destacado": True
    },
    {
        "_id": ObjectId(),
        "nombre": "Set Play-Doh",
        "descripcion": "10 botes de plastilina Play-Doh de colores",
        "precio": 299.00,
        "categoria": "juguetes",
        "imagen": "img/productos/playdoh.jpg"
    },
    {
        "_id": ObjectId(),
        "nombre": "Hot Wheels",
        "descripcion": "Pack de 5 coches Hot Wheels coleccionables",
        "precio": 349.99,
        "categoria": "juguetes",
        "imagen": "img/productos/hotwheels.jpg"
    },
    {
        "_id": ObjectId(),
        "nombre": "Puzzle 1000 Piezas",
        "descripcion": "Puzzle educativo con diseño de paisaje natural",
        "precio": 199.50,
        "categoria": "juguetes",
        "imagen": "img/productos/puzzle.jpg"
    },
    {
        "_id": ObjectId(),
        "nombre": "Kit de Magia",
        "descripcion": "Set completo para aprender trucos de magia",
        "precio": 599.00,
        "categoria": "juguetes",
        "imagen": "img/productos/magia.jpg"
    },
    
    # Alimentos (6 productos)
    {
        "_id": ObjectId(),
        "nombre": "Arroz Integral",
        "descripcion": "Arroz integral orgánico 1kg",
        "precio": 45.00,
        "categoria": "alimentos",
        "imagen": "img/productos/arroz.jpg",
        "destacado": True
    },
    {
        "_id": ObjectId(),
        "nombre": "Aceite de Oliva",
        "descripcion": "Aceite de oliva extra virgen 500ml",
        "precio": 120.00,
        "categoria": "alimentos",
        "imagen": "img/productos/aceite.jpg",
        "destacado": True
    },
    {
        "_id": ObjectId(),
        "nombre": "Miel Natural",
        "descripcion": "Miel pura de abeja 500g",
        "precio": 85.00,
        "categoria": "alimentos",
        "imagen": "img/productos/miel.jpg"
    },
    {
        "_id": ObjectId(),
        "nombre": "Café Molido",
        "descripcion": "Café premium tostado medio 500g",
        "precio": 150.00,
        "categoria": "alimentos",
        "imagen": "img/productos/cafe.jpg"
    },
    {
        "_id": ObjectId(),
        "nombre": "Pasta Integral",
        "descripcion": "Pasta de trigo integral 400g",
        "precio": 35.50,
        "categoria": "alimentos",
        "imagen": "img/productos/pasta.jpg"
    },
    {
        "_id": ObjectId(),
        "nombre": "Galletas Avena",
        "descripcion": "Galletas de avena y miel sin azúcar",
        "precio": 42.00,
        "categoria": "alimentos",
        "imagen": "img/productos/galletas.jpg"
    },
    
    # Electrónicos (6 productos)
    {
        "_id": ObjectId(),
        "nombre": "Smartphone Samsung",
        "descripcion": "Samsung Galaxy A54 128GB 6GB RAM",
        "precio": 6499.00,
        "categoria": "electronicos",
        "imagen": "img/productos/samsung.jpg",
        "destacado": True
    },
    {
        "_id": ObjectId(),
        "nombre": "Audífonos Sony",
        "descripcion": "Audífonos inalámbricos Sony WH-CH720N",
        "precio": 2499.00,
        "categoria": "electronicos",
        "imagen": "img/productos/sony.jpg",
        "destacado": True
    },
    {
        "_id": ObjectId(),
        "nombre": "Tablet Lenovo",
        "descripcion": "Tablet Lenovo Tab M10 64GB 10.1 pulgadas",
        "precio": 3899.00,
        "categoria": "electronicos",
        "imagen": "img/productos/tablet.jpg"
    },
    {
        "_id": ObjectId(),
        "nombre": "Smartwatch Xiaomi",
        "descripcion": "Reloj inteligente con monitor de actividad",
        "precio": 1299.00,
        "categoria": "electronicos",
        "imagen": "img/productos/smartwatch.jpg"
    },
    {
        "_id": ObjectId(),
        "nombre": "Bocina Bluetooth",
        "descripcion": "Bocina portátil JBL con 10h de batería",
        "precio": 899.00,
        "categoria": "electronicos",
        "imagen": "img/productos/bocina.jpg"
    },
    {
        "_id": ObjectId(),
        "nombre": "Teclado Mecánico",
        "descripcion": "Teclado gaming mecánico RGB",
        "precio": 750.00,
        "categoria": "electronicos",
        "imagen": "img/productos/teclado.jpg"
    }
]

@app.route("/")
def index():
    # Redirigir al login si no hay usuario en sesión
    if "usuario" not in session:
        return redirect(url_for("login"))
    
    if db is None:
        flash("Error al obtener datos: la base de datos no está conectada.", "danger")
        return render_template("index.html", productos_destacados=[])
    
    # Insertar productos de ejemplo si no existen
    if db.productos.count_documents({}) == 0:
        db.productos.insert_many(productos_ejemplo)
    
    try:
        # Obtener productos destacados (los que tienen el campo destacado: True)
        productos_destacados = list(db.productos.find({"destacado": True}).limit(4))
        # Si no hay productos destacados, tomar los primeros 4
        if not productos_destacados:
            productos_destacados = list(db.productos.find().limit(4))
    except Exception as e:
        flash(f"Error al obtener productos: {e}", "danger")
        productos_destacados = []
    
    return render_template("index.html", productos_destacados=productos_destacados)

@app.route("/categoria/<cat>")
def categoria(cat):
    if "usuario" not in session:
        return redirect(url_for("login"))
        
    if db is None:
        flash("Error al obtener datos: la base de datos no está conectada.", "danger")
        return render_template("categoria.html", productos=[], categoria=cat, categoria_nombre=cat.capitalize())
    
    try:
        orden = request.args.get('orden', 'nombre')
        
        if orden == 'precio_asc':
            productos = list(db.productos.find({"categoria": cat}).sort("precio", 1))
        elif orden == 'precio_desc':
            productos = list(db.productos.find({"categoria": cat}).sort("precio", -1))
        else:
            productos = list(db.productos.find({"categoria": cat}).sort("nombre", 1))
    except Exception as e:
        flash(f"Error al obtener productos: {e}", "danger")
        productos = []
    
    categoria_nombre = cat.capitalize()
    return render_template("categoria.html", productos=productos, categoria=cat, categoria_nombre=categoria_nombre)

@app.route("/login", methods=["GET", "POST"])
def login():
    # Si ya está logueado, redirigir al inicio
    if "usuario" in session:
        return redirect(url_for("index"))
        
    if request.method == "POST":
        usuario = request.form.get("usuario", "").strip()
        password = request.form.get("password", "").strip()
        
        if not usuario or not password:
            flash("Completa todos los campos.", "danger")
            return redirect(url_for("login"))
        
        # En una aplicación real, verificaríamos contra la base de datos
        # Por ahora, usaremos un usuario de ejemplo
        if usuario == "demo" and password == "demo123":
            session["usuario"] = usuario
            session["carrito"] = []
            flash(f"¡Bienvenido, {usuario}!", "success")
            return redirect(url_for("index"))
        else:
            flash("Usuario o contraseña incorrectos.", "danger")
    
    return render_template("login.html")

@app.route("/registro", methods=["GET", "POST"])
def registro():
    # Si ya está logueado, redirigir al inicio
    if "usuario" in session:
        return redirect(url_for("index"))
        
    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()
        email = request.form.get("email", "").strip()
        usuario = request.form.get("usuario", "").strip()
        password = request.form.get("password", "").strip()
        confirmar_password = request.form.get("confirmar_password", "").strip()
        
        if not all([nombre, email, usuario, password, confirmar_password]):
            flash("Completa todos los campos.", "danger")
            return redirect(url_for("registro"))
        
        if password != confirmar_password:
            flash("Las contraseñas no coinciden.", "danger")
            return redirect(url_for("registro"))
        
        # En una aplicación real, guardaríamos el usuario en la base de datos
        # Por ahora, solo redirigimos al login
        flash("Registro exitoso. Ahora puedes iniciar sesión.", "success")
        return redirect(url_for("login"))
    
    return render_template("registro.html")

@app.route("/logout")
def logout():
    session.clear()
    flash("Sesión cerrada correctamente.", "info")
    return redirect(url_for("login"))

@app.route("/perfil")
def perfil():
    if "usuario" not in session:
        flash("Debes iniciar sesión para ver tu perfil.", "warning")
        return redirect(url_for("login"))
    
    return render_template("perfil.html")

@app.route("/agregar_carrito/<id>", methods=["POST"])
def agregar_carrito(id):
    if "usuario" not in session:
        flash("Debes iniciar sesión para agregar productos al carrito.", "warning")
        return redirect(url_for("login"))
    
    if db is None:
        flash("Error: Base de datos no conectada.", "danger")
        return redirect(url_for("index"))
    
    try:
        producto = db.productos.find_one({"_id": ObjectId(id)})
        if not producto:
            flash("Producto no encontrado.", "warning")
            return redirect(url_for("index"))
        
        # Inicializar carrito si no existe
        if "carrito" not in session:
            session["carrito"] = []
        
        # Verificar si el producto ya está en el carrito
        carrito = session["carrito"]
        producto_en_carrito = next((item for item in carrito if item["producto_id"] == id), None)
        
        if producto_en_carrito:
            producto_en_carrito["cantidad"] += 1
        else:
            carrito.append({
                "producto_id": id,
                "cantidad": 1
            })
        
        session["carrito"] = carrito
        session.modified = True
        
        flash(f"{producto['nombre']} agregado al carrito.", "success")
    except Exception as e:
        flash(f"Error al agregar producto al carrito: {e}", "danger")
    
    return redirect(request.referrer or url_for("index"))

@app.route("/carrito")
def carrito():
    if "usuario" not in session:
        flash("Debes iniciar sesión para ver el carrito.", "warning")
        return redirect(url_for("login"))
    
    productos_carrito = []
    total = 0
    
    if "carrito" in session and db is not None:
        for item in session["carrito"]:
            try:
                producto = db.productos.find_one({"_id": ObjectId(item["producto_id"])})
                if producto:
                    productos_carrito.append({
                        "producto": producto,
                        "cantidad": item["cantidad"]
                    })
                    total += producto["precio"] * item["cantidad"]
            except Exception as e:
                print(f"Error al obtener producto: {e}")
    
    envio = 50 if total > 0 else 0  # Costo de envío fijo
    
    return render_template("carrito.html", productos_carrito=productos_carrito, total=total, envio=envio)

@app.route("/eliminar_carrito/<id>", methods=["POST"])
def eliminar_carrito(id):
    if "usuario" not in session:
        flash("Debes iniciar sesión para modificar el carrito.", "warning")
        return redirect(url_for("login"))
    
    if "carrito" in session:
        carrito = session["carrito"]
        session["carrito"] = [item for item in carrito if item["producto_id"] != id]
        session.modified = True
        flash("Producto eliminado del carrito.", "info")
    
    return redirect(url_for("carrito"))

@app.route("/pago")
def pago():
    if "usuario" not in session:
        flash("Debes iniciar sesión para realizar una compra.", "warning")
        return redirect(url_for("login"))
    
    productos_carrito = []
    total = 0
    
    if "carrito" in session and db is not None:
        for item in session["carrito"]:
            try:
                producto = db.productos.find_one({"_id": ObjectId(item["producto_id"])})
                if producto:
                    productos_carrito.append({
                        "producto": producto,
                        "cantidad": item["cantidad"]
                    })
                    total += producto["precio"] * item["cantidad"]
            except Exception as e:
                print(f"Error al obtener producto: {e}")
    
    envio = 50 if total > 0 else 0  # Costo de envío fijo
    
    return render_template("pago.html", productos_carrito=productos_carrito, total=total, envio=envio)

if __name__ == "__main__":
    app.run(debug=True)