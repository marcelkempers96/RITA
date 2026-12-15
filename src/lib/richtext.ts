// Minimal renderer for article bodies stored as plain text (Policy Insights, RITA blogs).
// Blank line = new block. A block of "- " lines = bullet list. "## " = heading, "### " = subheading. "> " = quote. "!! " = "In short" takeaway box. **bold**.
// [text](url) = link. A block "![alt](src) Caption" = figure with caption.
// URLs become links, and mentions like "Policy Insights N43-2026" link to that issue on the site.
const esc = (s: string) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

function inline(text: string, issueHref?: (n: number) => string | undefined) {
  const links: string[] = [];
  let s = esc(text).replace(/\[([^\]]+)\]\(([^)\s]+)\)/g, (_m, t, u) => {
    const ext = /^https?:/.test(u);
    links.push(`<a href="${u}"${ext ? ' target="_blank" rel="noopener"' : ''}>${t}</a>`);
    return `\u0000${links.length - 1}\u0000`;
  });
  s = s.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');
  s = s.replace(/(https?:\/\/[^\s<)]+[^\s<).,;:])/g, (u) => `<a href="${u}" target="_blank" rel="noopener">${u.replace(/^https?:\/\//, '')}</a>`);
  s = s.replace(/\u0000(\d+)\u0000/g, (_m, i) => links[Number(i)]);
  if (issueHref) {
    s = s.replace(/(&quot;)?Policy\s?Insights\s*\(?N(\d{1,2})[-–]2026\)?(&quot;)?/g, (m, _q1, n) => {
      const href = issueHref(Number(n));
      return href ? `<a href="${href}">Policy Insights No. ${n}</a>` : m;
    });
  }
  return s;
}

export function renderBody(body: string, issueHref?: (n: number) => string | undefined): string {
  return body.split(/\n\s*\n/).map((b) => b.trim()).filter(Boolean).map((block) => {
    const lines = block.split('\n').map((l) => l.trim()).filter(Boolean);
    if (lines.every((l) => l.startsWith('- '))) return `<ul>${lines.map((l) => `<li>${inline(l.slice(2), issueHref)}</li>`).join('')}</ul>`;
    const fig = block.match(/^!\[([^\]]*)\]\(([^)\s]+)\)\s*([\s\S]*)$/);
    if (fig) return `<figure><img src="${esc(fig[2])}" alt="${esc(fig[1])}" loading="lazy" decoding="async" />${fig[3].trim() ? `<figcaption>${inline(fig[3].trim().replace(/\s+/g, ' '), issueHref)}</figcaption>` : ''}</figure>`;
    if (lines.every((l) => l.startsWith('> '))) return `<blockquote>${inline(lines.map((l) => l.slice(2)).join(' '), issueHref)}</blockquote>`;
    if (block.startsWith('!! ')) return `<aside class="takeaway"><p class="takeaway-k">In short</p><p>${inline(lines.join(' ').slice(3), issueHref)}</p></aside>`;
    if (block.startsWith('### ')) return `<h3>${inline(block.slice(4), issueHref)}</h3>`;
    if (block.startsWith('## ')) return `<h2>${inline(block.slice(3), issueHref)}</h2>`;
    return `<p>${inline(lines.join(' '), issueHref)}</p>`;
  }).join('\n');
}

export const wordsIn = (body: string) => body.replace(/^!\[.*$/gm, '').replace(/\*\*|^- |^> /gm, '').split(/\s+/).filter(Boolean).length;
