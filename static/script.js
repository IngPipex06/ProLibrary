// Añadir: cargar libros al inicio
document.addEventListener('DOMContentLoaded', () => {
    loadBooks();
});

// Insertar nuevo libro (el diálogo en HTML no incluye input "id" — el servidor lo asigna)
const addForm = document.getElementById('add-form');
if (addForm) {
    addForm.addEventListener('submit', function (e) {
        e.preventDefault();
        const tituloEl = document.getElementById('titulo');
        const autorEl = document.getElementById('autor');
        const titulo = tituloEl ? tituloEl.value.trim() : '';
        const autor = autorEl ? autorEl.value.trim() : '';

        if (!titulo || !autor) {
            alert('Título y autor son requeridos.');
            return;
        }

        fetch('/api/books', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ titulo, autor }),
        })
        .then(response => response.json().then(body => ({ ok: response.ok, body })))
        .then(({ ok, body }) => {
            if (!ok) throw new Error(body.error || 'Error al agregar libro');
            alert(body.message || 'Libro agregado');
            addForm.reset();
            const dlg = document.getElementById('agregarLibro_Dialogo');
            if (dlg && typeof dlg.close === 'function') dlg.close();
            loadBooks();
        })
        .catch(err => {
            console.error(err);
            alert(err.message || 'Error en la solicitud');
        });
    });
}

// Función unificada para consultas: si key === 'id' usa endpoint por id, si no usa search
function queryBooks() {
    const key = document.getElementById('query-key').value;
    const value = document.getElementById('query-value').value.trim();
    const resultsDiv = document.getElementById('query-results');

    if (!value) {
        resultsDiv.innerHTML = '<p>Ingresa un valor a buscar.</p>';
        return;
    }

    if (key === 'id') {
        // Búsqueda por id (endpoint /api/books/:id)
        fetch(`/api/books/${value}`)
        .then(response => response.json())
        .then(data => {
            if (data.error) {
                resultsDiv.innerHTML = `<p>${data.error}</p>`;
            } else {
                resultsDiv.innerHTML = `
                    <div class="book">
                        <h3>${data.titulo}</h3>
                        <p>Autor: ${data.autor}</p>
                        <p>ID: ${data.id}</p>
                    </div>
                `;
            }
        });
    } else {
        // Búsqueda por otros campos -> endpoint /api/books/search?key=...&value=...
        fetch(`/api/books/search?key=${encodeURIComponent(key)}&value=${encodeURIComponent(value)}`)
        .then(response => response.json())
        .then(data => {
            if (data.error) {
                resultsDiv.innerHTML = `<p>${data.error}</p>`;
            } else if (data.length === 0) {
                resultsDiv.innerHTML = '<p>No se encontraron resultados.</p>';
            } else {
                resultsDiv.innerHTML = data.map(book => `
                    <div class="book">
                        <h3>${book.titulo}</h3>
                        <p>Autor: ${book.autor}</p>
                        <p>ID: ${book.id}</p>
                    </div>
                `).join('');
            }
        });
    }
}

// Nota: la definición más completa de `loadBooks` (con botones eliminar) aparece más abajo.

// --- Funciones para actualizar libro desde el diálogo "buscarLibro_Dialogo" ---
// Cargar datos del libro al formulario de actualización
function loadForUpdate() {
    const id = document.getElementById('update-id').value;
    const statusDiv = document.getElementById('update-status');
    statusDiv.innerText = '';
    if (!id) {
        statusDiv.innerText = 'Ingresa un ID.';
        return;
    }
    fetch(`/api/books/${id}`)
    .then(response => response.json())
    .then(data => {
        if (data.error) {
            statusDiv.innerText = data.error;
            document.getElementById('update-titulo').value = '';
            document.getElementById('update-autor').value = '';
        } else {
            document.getElementById('update-titulo').value = data.titulo || '';
            document.getElementById('update-autor').value = data.autor || '';
            statusDiv.innerText = 'Datos cargados. Edita y presiona Actualizar.';
        }
    });
}

// Enviar update via PUT
function updateBook() {
    const id = document.getElementById('update-id').value;
    const titulo = document.getElementById('update-titulo').value;
    const autor = document.getElementById('update-autor').value;
    const statusDiv = document.getElementById('update-status');
    statusDiv.innerText = '';

    if (!id || !titulo || !autor) {
        statusDiv.innerText = 'Todos los campos son requeridos.';
        return;
    }

    fetch(`/api/books/${id}`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ id: parseInt(id), titulo, autor }),
    })
    .then(response => response.json())
    .then(data => {
        if (data.error) {
            statusDiv.innerText = data.error;
        } else {
            statusDiv.innerText = data.message || 'Libro actualizado.';
            loadBooks();
        }
    });
}

// Eliminar desde el diálogo (usa el id que el usuario ingresa)
function deleteBook() {
    const id = document.getElementById('delete-id').value;
    const statusDiv = document.getElementById('delete-status');
    statusDiv.innerText = '';

    if (!id) {
        statusDiv.innerText = 'Ingresa un ID.';
        return;
    }

    if (!confirm(`¿Eliminar el libro con id ${id}? Esta acción no se puede deshacer.`)) {
        return;
    }

    fetch(`/api/books/${id}`, { method: 'DELETE' })
    .then(response => response.json().then(data => ({ status: response.status, body: data })))
    .then(({ status, body }) => {
        if (status === 200) {
            statusDiv.style.color = 'green';
            statusDiv.innerText = body.message || 'Libro eliminado.';
            // refrescar lista y limpiar
            loadBooks();
            document.getElementById('delete-id').value = '';
            // opcional: cerrar diálogo después de un momento
            setTimeout(() => {
                try { eliminarLibro_Dialogo.close(); } catch(e){}
            }, 800);
        } else {
            statusDiv.style.color = 'crimson';
            statusDiv.innerText = body.error || 'No se pudo eliminar.';
        }
    })
    .catch(err => {
        console.error(err);
        statusDiv.style.color = 'crimson';
        statusDiv.innerText = 'Error al conectar con el servidor.';
    });
}

// Eliminar rápido desde la lista (botón por libro)
function deleteBookById(id) {
    if (!confirm(`¿Eliminar el libro con id ${id}?`)) return;

    fetch(`/api/books/${id}`, { method: 'DELETE' })
    .then(response => response.json().then(data => ({ status: response.status, body: data })))
    .then(({ status, body }) => {
        if (status === 200) {
            alert(body.message || 'Libro eliminado.');
            loadBooks();
        } else {
            alert(body.error || 'No se pudo eliminar.');
        }
    })
    .catch(err => {
        console.error(err);
        alert('Error al conectar con el servidor.');
    });
}

// Actualiza loadBooks para incluir botón eliminar en cada libro
function loadBooks() {
    fetch('/api/books')
    .then(response => response.json())
    .then(data => {
        const booksDiv = document.getElementById('books-list');
        if (!Array.isArray(data) || data.length === 0) {
            booksDiv.innerHTML = '<p>No hay libros.</p>';
            return;
        }
        booksDiv.innerHTML = data.map(book => `
            <div class="book" style="border:1px solid rgba(59,47,47,0.06);padding:8px;margin:6px 0;">
                <h3>${book.titulo}</h3>
                <p>Autor: ${book.autor}</p>
                <p>ID: ${book.id}</p>
            </div>
        `).join('');
    });
}



// Cargar libros al inicio
loadBooks();