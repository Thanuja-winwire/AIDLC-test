// @vitest-environment jsdom
import { describe, it, expect, beforeEach, vi } from 'vitest';
import fs from 'node:fs';
import path from 'node:path';

const staticDir = path.resolve(__dirname, '../../app/static');
const html = fs.readFileSync(path.join(staticDir, 'index.html'), 'utf8');
const bodyHtml = html.match(/<body>([\s\S]*)<\/body>/)[1].replace(/<script[\s\S]*?<\/script>/g, '');

function jsonResponse(body, status = 200) {
  return { ok: status >= 200 && status < 300, status, json: async () => body };
}

async function loadPage(fetchImpl) {
  document.body.innerHTML = bodyHtml;
  globalThis.fetch = vi.fn(fetchImpl);
  vi.resetModules();
  await import('../../app/static/app.js');
  await new Promise((r) => setTimeout(r, 0));
  await new Promise((r) => setTimeout(r, 0));
}

const sample = {
  id: 1, title: 'Dune', author: 'Frank Herbert', genre: 'SciFi',
  publication_date: '1965-08-01', borrowed: false, availability: 'Available',
  borrower_name: null, due_date: null
};

describe('web interface', () => {
  beforeEach(() => {
    document.body.innerHTML = '';
  });

  it('US4-AC1: root page shows the book list, search box and Add Book button', async () => {
    await loadPage(async () => jsonResponse([sample]));
    expect(document.querySelector('[data-testid="search-input"]')).not.toBeNull();
    expect(document.querySelector('[data-testid="add-book-btn"]').textContent).toContain('Add Book');
    const cards = document.querySelectorAll('[data-testid="book-card"]');
    expect(cards.length).toBe(1);
    expect(cards[0].textContent).toContain('Dune');
    expect(globalThis.fetch).toHaveBeenCalledWith('/api/books', undefined);
  });

  it('US4-AC2: with no books the empty state prompts "Add your first book"', async () => {
    await loadPage(async () => jsonResponse([]));
    const empty = document.querySelector('[data-testid="empty-state"]');
    expect(empty.hidden).toBe(false);
    expect(document.querySelector('[data-testid="empty-add-btn"]').textContent).toBe('Add your first book');
    expect(document.querySelectorAll('[data-testid="book-card"]').length).toBe(0);
  });

  it('US4-AC3: a failed API call shows a visible error message', async () => {
    await loadPage(async () => jsonResponse({ detail: 'Database unavailable' }, 500));
    const banner = document.querySelector('[data-testid="error-banner"]');
    expect(banner.hidden).toBe(false);
    expect(banner.textContent).toContain('Database unavailable');
  });

  it('US4-AC3: a network failure shows a visible error message', async () => {
    await loadPage(async () => { throw new TypeError('network'); });
    const banner = document.querySelector('[data-testid="error-banner"]');
    expect(banner.hidden).toBe(false);
    expect(banner.textContent).toContain('Could not reach the server');
  });
});
