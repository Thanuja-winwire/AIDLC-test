// @vitest-environment jsdom
import { describe, it, expect } from 'vitest';
import fs from 'node:fs';
import path from 'node:path';

const staticDir = path.resolve(__dirname, '../../app/static');
const css = fs.readFileSync(path.join(staticDir, 'styles.css'), 'utf8');
const html = fs.readFileSync(path.join(staticDir, 'index.html'), 'utf8');

function rule(selector) {
  const escaped = selector.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  const m = css.match(new RegExp('(?:^|\\n)' + escaped + '\\s*\\{([^}]*)\\}'));
  return m ? m[1] : '';
}

describe('styling', () => {
  it('US4-AC4: layout is responsive at 375px with no horizontal scrolling', () => {
    expect(html).toContain('name="viewport"');
    expect(css).toMatch(/@media \(max-width: 600px\)/);
    const mobile = css.slice(css.indexOf('@media (max-width: 600px)'));
    expect(mobile).toContain('grid-template-columns: 1fr');
    expect(rule('body')).toContain('overflow-x: hidden');
    expect(rule('.container')).toContain('max-width');
    expect(rule('*, *::before, *::after')).toContain('box-sizing: border-box');
  });

  it('US4-AC5: primary button is filled and delete is styled as destructive', () => {
    const primary = rule('.btn-primary');
    expect(primary).toMatch(/background:\s*var\(--primary\)/);
    expect(primary).toContain('color: #fff');
    const danger = rule('.btn-danger');
    expect(danger).toContain('var(--danger)');
    expect(css).toContain('.btn-danger:hover');
    // secondary is outlined, so the hierarchy differs from the filled primary
    expect(rule('.btn-secondary')).toContain('border-color: var(--border)');
  });

  it('US4-AC5: the page markup uses the primary class for Add Book', () => {
    document.body.innerHTML = html.match(/<body>([\s\S]*)<\/body>/)[1].replace(/<script[\s\S]*?<\/script>/g, '');
    expect(document.querySelector('[data-testid="add-book-btn"]').classList.contains('btn-primary')).toBe(true);
    expect(document.querySelector('[data-testid="book-cancel"]').classList.contains('btn-secondary')).toBe(true);
  });
});
