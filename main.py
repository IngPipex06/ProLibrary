import json
import os
from backend.services.avl_tree import AVLTree

# Clase que maneja la base de datos usando un arbol AVL
class DatabaseManager:
    def __init__(self, filename="database.json"):
        self.filename = filename
        self.tree = AVLTree()  # Arbol para indexar por ID
        self.load_data()

    # Carga los datos del archivo al arbol
    def load_data(self):
        if os.path.exists(self.filename):
            with open(self.filename, 'r', encoding='utf-8') as f:
                data = json.load(f)
                for obj in data:
                    self.tree.insert(obj['id'], obj)

    def next_id(self) -> int:
        all_objs = self.tree.get_all()
        if not all_objs:
            return 1
        try:
            max_id = max(int(obj['id']) for obj in all_objs)
        except Exception:
            # en caso de datos corruptos, fallback a 1
            max_id = 0
        return max_id + 1

    # Guarda el arbol en el archivo
    def save_data(self):
        data = self.tree.get_all()
        with open(self.filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4, ensure_ascii=False)

    # Inserta un objeto en el arbol y guarda
    def insert(self, obj):
        if 'id' in obj:
            # cliente intentó setear id: permitir solo si no existe (pero preferimos que cliente NO envíe id)
            if self.tree.search(obj['id']):
                raise ValueError("El id ya existe. Para modificar un registro usa la operación de actualización.")
            assigned_id = int(obj['id'])
            obj['id'] = assigned_id
        else:
            assigned_id = self.next_id()
            obj['id'] = assigned_id


        self.tree.insert(assigned_id, obj)
        self.save_data()
        return obj

    # Busca por ID usando el arbol (rapido)
    def search_by_id(self, id):
        return self.tree.search(id)

    # Actualiza un objeto solo si existe previamente
    def update(self, id, new_obj):
        if 'id' not in new_obj or new_obj['id'] != id:
            raise ValueError("El id del nuevo objeto debe coincidir.")
        existing = self.tree.search(id)
        if not existing:
            raise ValueError(f"No existe un objeto con id {id}.")
        # insert ahora reemplaza el valor si la clave existe
        self.tree.insert(id, new_obj)
        self.save_data()


    # Elimina un objeto (lanza ValueError si no existe)
    def delete(self, id):
        existing = self.tree.search(id)
        if not existing:
            raise ValueError(f"No existe un objeto con id {id}.")
        self.tree.delete(id)
        self.save_data()


    # Aqui hago busqueda lineal porque no esta indexado por otros campos
    def query_by_criteria(self, key, value):
        results = []
        if os.path.exists(self.filename):
            with open(self.filename, 'r', encoding='utf-8') as f:
                data = json.load(f)
                for obj in data:
                    if key in obj and obj[key] == value:
                        results.append(obj)
        return results

    # Obtiene todos los objetos ordenados
    def get_all(self):
        return self.tree.get_all()


# Manager para usuarios, idéntico en comportamiento pero usando otro archivo
class UserManager:
    def __init__(self, filename="users.json"):
        self.filename = filename
        self.tree = AVLTree()
        self.load_data()

    def load_data(self):
        if os.path.exists(self.filename):
            with open(self.filename, 'r', encoding='utf-8') as f:
                data = json.load(f)
                for obj in data:
                    self.tree.insert(obj['id'], obj)

    def next_id(self) -> int:
        all_objs = self.tree.get_all()
        if not all_objs:
            return 1
        try:
            max_id = max(int(obj['id']) for obj in all_objs)
        except Exception:
            max_id = 0
        return max_id + 1

    def save_data(self):
        data = self.tree.get_all()
        with open(self.filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4, ensure_ascii=False)

    def insert(self, obj):
        if 'id' in obj:
            if self.tree.search(obj['id']):
                raise ValueError("El id ya existe.")
            assigned_id = int(obj['id'])
            obj['id'] = assigned_id
        else:
            assigned_id = self.next_id()
            obj['id'] = assigned_id

        # Ensure default fields
        if 'books_read' not in obj:
            obj['books_read'] = []

        self.tree.insert(assigned_id, obj)
        self.save_data()
        return obj

    def search_by_id(self, id):
        return self.tree.search(id)

    def update(self, id, new_obj):
        if 'id' not in new_obj or new_obj['id'] != id:
            raise ValueError("El id del nuevo objeto debe coincidir.")
        existing = self.tree.search(id)
        if not existing:
            raise ValueError(f"No existe un usuario con id {id}.")
        self.tree.insert(id, new_obj)
        self.save_data()

    def delete(self, id):
        existing = self.tree.search(id)
        if not existing:
            raise ValueError(f"No existe un usuario con id {id}.")
        self.tree.delete(id)
        self.save_data()

    def query_by_criteria(self, key, value):
        results = []
        if os.path.exists(self.filename):
            with open(self.filename, 'r', encoding='utf-8') as f:
                data = json.load(f)
                for obj in data:
                    if key in obj and obj[key] == value:
                        results.append(obj)
        return results

    def get_all(self):
        return self.tree.get_all()

# Funcion principal que maneja el menu
def main():
    db = DatabaseManager()  # Crea el gestor

    while True:  # Bucle del menu
        print("\nGestor de Bases de Datos No Relacional")
        print("1. Insertar objeto")
        print("2. Buscar por ID")
        print("3. Consultar por criterios")
        print("4. Actualizar objeto")
        print("5. Eliminar objeto")
        print("6. Mostrar todos los objetos")
        print("7. Salir")
        opcion = input("Elige una opción: ")

        if opcion == '1':  # Insertar nuevo libro
            id = int(input("Ingresa el ID único: "))
            titulo = input("Ingresa el título: ")
            autor = input("Ingresa el autor: ")
            obj = {"id": id, "titulo": titulo, "autor": autor}
            try:
                db.insert(obj)
                print("Objeto insertado.")
            except ValueError as e:
                print(e)

        elif opcion == '2':  # Buscar rapido por ID
            id = int(input("Ingresa el ID a buscar: "))
            resultado = db.search_by_id(id)
            if resultado:
                print(f"Encontrado: {resultado}")
            else:
                print("Objeto no encontrado.")

        elif opcion == '3':  # Buscar por otros campos (lento)
            key = input("Ingresa el atributo (ej. autor): ")
            value = input("Ingresa el valor: ")
            resultados = db.query_by_criteria(key, value)
            if resultados:
                for res in resultados:
                    print(res)
            else:
                print("No se encontraron objetos.")

        elif opcion == '4':  # Actualizar un libro
            id = int(input("Ingresa el ID a actualizar: "))
            titulo = input("Ingresa el nuevo título: ")
            autor = input("Ingresa el nuevo autor: ")
            new_obj = {"id": id, "titulo": titulo, "autor": autor}
            try:
                db.update(id, new_obj)
                print("Objeto actualizado.")
            except ValueError as e:
                print(e)

        elif opcion == '5':  # Eliminar
            id = int(input("Ingresa el ID a eliminar: "))
            db.delete(id)
            print("Objeto eliminado si existía.")

        elif opcion == '6':  # Mostrar todos ordenados
            objetos = db.get_all()
            if objetos:
                for obj in objetos:
                    print(obj)
            else:
                print("No hay objetos.")

        elif opcion == '7':  # Salir
            break
        else:
            print("Opción inválida.")

if __name__ == "__main__":
    main()
