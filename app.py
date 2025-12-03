from flask import Flask, render_template, request, jsonify
from main import DatabaseManager

app = Flask(__name__)
db = DatabaseManager()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/books', methods=['GET'])
def get_books():
    books = db.get_all()
    return jsonify(books)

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

if __name__ == '__main__':
    app.run(debug=True)