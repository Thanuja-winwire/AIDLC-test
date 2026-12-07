(function () {
  'use strict';

  var API = '/api/books';
  var $ = function (id) { return document.getElementById(id); };
  var searchTimer = null;
  var currentQuery = '';

  function show(el, visible) { el.hidden = !visible; }

  function showError(message) {
    $('error-message').textContent = message;
    show($('error-banner'), true);
  }

  function clearError() { show($('error-banner'), false); }

  async function request(url, options) {
    var res;
    try {
      res = await fetch(url, options);
    } catch (e) {
      throw new Error('Could not reach the server. Please try again.');
    }
    if (!res.ok) {
      var detail = 'Request failed (' + res.status + ').';
      try {
        var body = await res.json();
        if (body && body.detail) detail = typeof body.detail === 'string' ? body.detail : JSON.stringify(body.detail);
      } catch (e) { /* keep default */ }
      throw new Error(detail);
    }
    if (res.status === 204) return null;
    try { return await res.json(); } catch (e) { return null; }
  }

  function jsonOptions(method, payload) {
    return { method: method, headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) };
  }

  function el(tag, className, text) {
    var node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined) node.textContent = text;
    return node;
  }

  function actionButton(label, cls, testid, handler) {
    var b = el('button', 'btn btn-sm ' + cls, label);
    b.type = 'button';
    b.setAttribute('data-testid', testid);
    b.addEventListener('click', handler);
    return b;
  }

  function renderBook(book) {
    var li = el('li', 'book-card');
    li.setAttribute('data-testid', 'book-card');
    li.setAttribute('data-book-id', book.id);

    li.appendChild(el('h3', 'book-title', book.title));
    li.appendChild(el('p', 'book-author', 'by ' + book.author));
    var meta = [book.genre, book.publication_date].filter(Boolean).join(' · ');
    if (meta) li.appendChild(el('p', 'book-meta', meta));

    var borrowed = !!book.borrowed;
    var badge = el('span', 'badge ' + (borrowed ? 'badge-borrowed' : 'badge-available'), book.availability || (borrowed ? 'Borrowed' : 'Available'));
    badge.setAttribute('data-testid', 'availability-badge');
    li.appendChild(badge);

    if (borrowed) {
      var info = 'Borrowed by ' + (book.borrower_name || 'unknown') + (book.due_date ? ', due ' + book.due_date : '');
      li.appendChild(el('p', 'book-borrow-info', info));
    }

    var actions = el('div', 'book-actions');
    if (borrowed) {
      actions.appendChild(actionButton('Return', 'btn-primary', 'return-btn', function () { returnBook(book); }));
    } else {
      actions.appendChild(actionButton('Borrow', 'btn-primary', 'borrow-btn', function () { openBorrow(book); }));
    }
    actions.appendChild(actionButton('Edit', 'btn-secondary', 'edit-btn', function () { openBookDialog(book); }));
    actions.appendChild(actionButton('Delete', 'btn-danger', 'delete-btn', function () { deleteBook(book); }));
    li.appendChild(actions);
    return li;
  }

  function render(books) {
    var list = $('book-list');
    list.innerHTML = '';
    books.forEach(function (b) { list.appendChild(renderBook(b)); });

    var empty = books.length === 0;
    show($('empty-state'), empty);
    if (empty) {
      if (currentQuery) {
        $('empty-title').textContent = 'No matching books';
        $('empty-text').textContent = 'No books match "' + currentQuery + '". Try a different search.';
        show($('empty-add-btn'), false);
      } else {
        $('empty-title').textContent = 'No books yet';
        $('empty-text').textContent = 'Your catalogue is empty.';
        show($('empty-add-btn'), true);
      }
    }
  }

  async function loadBooks() {
    show($('loading'), true);
    show($('empty-state'), false);
    $('book-list').innerHTML = '';
    try {
      var url = currentQuery ? API + '?q=' + encodeURIComponent(currentQuery) : API;
      var books = await request(url);
      clearError();
      render(Array.isArray(books) ? books : []);
    } catch (e) {
      showError(e.message);
    } finally {
      show($('loading'), false);
    }
  }

  // Add / edit
  function openBookDialog(book) {
    var form = $('book-form');
    form.reset();
    show($('book-form-error'), false);
    $('book-id').value = book ? book.id : '';
    $('book-dialog-title').textContent = book ? 'Edit Book' : 'Add Book';
    if (book) {
      $('book-title').value = book.title || '';
      $('book-author').value = book.author || '';
      $('book-genre').value = book.genre || '';
      $('book-publication-date').value = book.publication_date || '';
    }
    $('book-dialog').showModal();
  }

  async function saveBook(event) {
    event.preventDefault();
    var id = $('book-id').value;
    var payload = {
      title: $('book-title').value.trim(),
      author: $('book-author').value.trim(),
      genre: $('book-genre').value.trim(),
      publication_date: $('book-publication-date').value
    };
    var errBox = $('book-form-error');
    if (!payload.title || !payload.author || !payload.genre || !payload.publication_date) {
      errBox.textContent = 'Title, author, genre and publication date are required.';
      show(errBox, true);
      return;
    }
    $('book-save').disabled = true;
    try {
      await request(id ? API + '/' + id : API, jsonOptions(id ? 'PUT' : 'POST', payload));
      $('book-dialog').close();
      await loadBooks();
    } catch (e) {
      errBox.textContent = e.message;
      show(errBox, true);
    } finally {
      $('book-save').disabled = false;
    }
  }

  async function deleteBook(book) {
    if (!window.confirm('Delete "' + book.title + '"?')) return;
    try {
      await request(API + '/' + book.id, { method: 'DELETE' });
      await loadBooks();
    } catch (e) {
      showError(e.message);
    }
  }

  // Borrow / return
  function openBorrow(book) {
    $('borrow-form').reset();
    show($('borrow-form-error'), false);
    $('borrow-book-id').value = book.id;
    $('borrow-dialog').showModal();
  }

  async function saveBorrow(event) {
    event.preventDefault();
    var id = $('borrow-book-id').value;
    var payload = { borrower_name: $('borrower-name').value.trim(), due_date: $('due-date').value };
    var errBox = $('borrow-form-error');
    if (!payload.borrower_name || !payload.due_date) {
      errBox.textContent = 'Borrower name and due date are required.';
      show(errBox, true);
      return;
    }
    $('borrow-save').disabled = true;
    try {
      await request(API + '/' + id + '/borrow', jsonOptions('POST', payload));
      $('borrow-dialog').close();
      await loadBooks();
    } catch (e) {
      errBox.textContent = e.message;
      show(errBox, true);
    } finally {
      $('borrow-save').disabled = false;
    }
  }

  async function returnBook(book) {
    try {
      await request(API + '/' + book.id + '/return', { method: 'POST' });
      await loadBooks();
    } catch (e) {
      showError(e.message);
    }
  }

  function init() {
    $('add-book-btn').addEventListener('click', function () { openBookDialog(null); });
    $('empty-add-btn').addEventListener('click', function () { openBookDialog(null); });
    $('book-form').addEventListener('submit', saveBook);
    $('book-cancel').addEventListener('click', function () { $('book-dialog').close(); });
    $('borrow-form').addEventListener('submit', saveBorrow);
    $('borrow-cancel').addEventListener('click', function () { $('borrow-dialog').close(); });
    $('error-dismiss').addEventListener('click', clearError);
    $('search-input').addEventListener('input', function (e) {
      clearTimeout(searchTimer);
      var value = e.target.value.trim();
      searchTimer = setTimeout(function () {
        currentQuery = value;
        loadBooks();
      }, 250);
    });
    loadBooks();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
