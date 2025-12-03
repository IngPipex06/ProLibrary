from flask import Flask, render_template, request, jsonify
from main import DatabaseManager, UserManager

app = Flask(__name__)
db = DatabaseManager()
user_db = UserManager()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/books', methods=['GET'])
def get_books():
    books = db.get_all()
    return jsonify(books)


@app.route('/api/books', methods=['DELETE'])
def delete_books_by_criteria():
    # Permite eliminar por key/value usando query params: ?key=autor&value=Garcia
    key = request.args.get('key')
    value = request.args.get('value')
    if not key or not value:
        return jsonify({"error": "Parámetros key y value requeridos"}), 400

    if key == 'id':
        try:
            book_id = int(value)
        except ValueError:
            return jsonify({"error": "ID inválido"}), 400
        try:
            db.delete(book_id)
            return jsonify({"message": "Libro eliminado", "deleted": [book_id]}), 200
        except ValueError as e:
            return jsonify({"error": str(e)}), 404

    # Para otras keys, buscar coincidencias y eliminar todos los encontrados
    results = db.query_by_criteria(key, value)
    if not results:
        return jsonify({"error": "No se encontraron libros para eliminar"}), 404

    deleted = []
    errors = []
    for obj in results:
        try:
            db.delete(obj['id'])
            deleted.append(obj['id'])
        except Exception as e:
            errors.append(str(e))

    return jsonify({"message": f"{len(deleted)} eliminados", "deleted": deleted, "errors": errors}), 200

@app.route('/api/books', methods=['POST'])
def add_book():
    data = request.json or {}
    try:
        new_obj = db.insert(data)
        return jsonify({"message": "Libro agregado", "book": new_obj}), 201
    except ValueError as e:
        return jsonify({"error": str(e)}), 400


@app.route('/api/books/<int:book_id>', methods=['GET'])
def get_book(book_id):
    book = db.search_by_id(book_id)
    if book:
        return jsonify(book)
    return jsonify({"error": "Libro no encontrado"}), 404


@app.route('/api/books/<int:book_id>/read', methods=['POST'])
def mark_book_read(book_id):
    data = request.json or {}
    user_id = data.get('user_id')
    fecha = data.get('fecha')
    calificacion = data.get('calificacion')

    if not user_id:
        return jsonify({"error": "user_id requerido"}), 400

    # verificar existencia
    book = db.search_by_id(book_id)
    if not book:
        return jsonify({"error": "Libro no encontrado"}), 404
    user = user_db.search_by_id(user_id)
    if not user:
        return jsonify({"error": "Usuario no encontrado"}), 404

    # añadir registro al libro
    if 'readers' not in book:
        book['readers'] = []
    reader_record = {"user_id": user_id, "fecha": fecha or None, "calificacion": calificacion}
    book['readers'].append(reader_record)
    db.update(book_id, book)

    # añadir referencia en el usuario
    if 'books_read' not in user:
        user['books_read'] = []
    if book_id not in user['books_read']:
        user['books_read'].append(book_id)
        user_db.update(user_id, user)

    return jsonify({"message": "Registro de lectura añadido", "book": book, "user": user}), 200

@app.route('/api/books/<int:book_id>', methods=['PUT'])
def update_book(book_id):
    data = request.json
    try:
        db.update(book_id, data)
        return jsonify({"message": "Libro actualizado"})
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

@app.route('/api/books/<int:book_id>', methods=['DELETE'])
def delete_book(book_id):
    try:
        db.delete(book_id)
        return jsonify({"message": "Libro eliminado"}), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 404
    except Exception as e:
        return jsonify({"error": "Error interno al eliminar."}), 500


@app.route('/api/books/search', methods=['GET'])
def search_books():
    key = request.args.get('key')
    value = request.args.get('value')
    if not key or not value:
        return jsonify({"error": "Parámetros key y value requeridos"}), 400
    results = db.query_by_criteria(key, value)
    return jsonify(results)


### Endpoints para usuarios
@app.route('/api/users', methods=['GET'])
def get_users():
    users = user_db.get_all()
    return jsonify(users)


@app.route('/api/users', methods=['POST'])
def add_user():
    data = request.json or {}
    try:
        new_user = user_db.insert(data)
        return jsonify({"message": "Usuario agregado", "user": new_user}), 201
    except ValueError as e:
        return jsonify({"error": str(e)}), 400


@app.route('/api/users/<int:user_id>', methods=['GET'])
def get_user(user_id):
    user = user_db.search_by_id(user_id)
    if user:
        return jsonify(user)
    return jsonify({"error": "Usuario no encontrado"}), 404


@app.route('/api/users/<int:user_id>', methods=['PUT'])
def update_user(user_id):
    data = request.json
    try:
        user_db.update(user_id, data)
        return jsonify({"message": "Usuario actualizado"})
    except ValueError as e:
        return jsonify({"error": str(e)}), 400


@app.route('/api/users/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    try:
        user_db.delete(user_id)
        return jsonify({"message": "Usuario eliminado"}), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 404
    except Exception as e:
        return jsonify({"error": "Error interno al eliminar usuario."}), 500

if __name__ == '__main__':
    app.run(debug=True)