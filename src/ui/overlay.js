// Poster detail overlay: title, authors (me in bold), venue, real link buttons. Esc / click outside closes.
const esc = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);

export class Overlay {
	constructor(onClose) {
		this.onClose = onClose;
		this.el = document.createElement("aside");
		this.el.className = "paper-card";
		this.el.setAttribute("role", "dialog");
		this.el.setAttribute("aria-modal", "false");
		this.el.setAttribute("aria-hidden", "true");
		this.el.tabIndex = -1;
		document.body.appendChild(this.el);
		this.open = false;
		addEventListener("keydown", (e) => { if (e.key === "Escape" && this.open) this.close(); });
		this.el.addEventListener("pointerdown", (e) => e.stopPropagation());
	}
	show(paper) {
		const authors = paper.authors.map((a) => (a === paper.me ? `<strong>${esc(a)}</strong>` : esc(a))).join(", ");
		this.el.innerHTML = `
			<button class="close" aria-label="Close">×</button>
			<p class="venue">${esc(paper.venue)}</p>
			<h2>${esc(paper.title)}</h2>
			<p class="authors">${authors}</p>
			<p class="links">${(paper.links || []).map((l) => `<a class="btn" href="${esc(l.url)}" target="_blank" rel="noopener">${esc(l.label)} <span aria-hidden="true">↗</span></a>`).join("")}</p>
			<p class="hint">${matchMedia("(hover: none)").matches ? "tap the kitchen" : "esc"} to step back</p>`;
		this.el.querySelector(".close").onclick = () => this.close();
		this.el.setAttribute("aria-hidden", "false");
		this.el.setAttribute("aria-label", paper.title);
		requestAnimationFrame(() => this.el.classList.add("open"));
		this.open = true;
		setTimeout(() => this.el.querySelector(".btn")?.focus({ preventScroll: true }), 400);
	}
	close() {
		if (!this.open) return;
		this.open = false;
		this.el.classList.remove("open");
		this.el.setAttribute("aria-hidden", "true");
		this.onClose?.();
	}
}
