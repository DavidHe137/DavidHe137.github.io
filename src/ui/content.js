// Accessible / SEO version of all content, generated from content/*.json (SPEC §6).
const esc = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);

export function renderContent(el, site, papers) {
	const authors = (p) => p.authors.map((a) => (a === p.me ? `<strong>${esc(a)}</strong>` : esc(a))).join(", ");
	el.innerHTML = `
		<header><h1>${esc(site.name)}</h1><p>${esc(site.tagline)}</p></header>
		<section aria-labelledby="about-h"><h2 id="about-h">About</h2><p>${esc(site.bio)}</p>
			<p>${(site.links || []).map((l) => `<a href="${esc(l.url)}">${esc(l.label)}</a>`).join(" · ")}${site.email ? ` · ${esc(site.email)}` : ""}</p></section>
		<section aria-labelledby="papers-h"><h2 id="papers-h">Papers</h2>
			${papers.map((p) => `<article id="paper-${esc(p.id)}"><h3><a href="${esc(p.links?.[0]?.url || "#")}">${esc(p.title)}</a></h3>
				<p>${authors(p)}</p><p><em>${esc(p.venue)}</em> · ${(p.links || []).map((l) => `<a href="${esc(l.url)}">${esc(l.label)}</a>`).join(" · ")}</p></article>`).join("")}
		</section>`;
	// structured data
	const ld = document.createElement("script");
	ld.type = "application/ld+json";
	ld.textContent = JSON.stringify({
		"@context": "https://schema.org", "@type": "Person", name: site.name, description: site.bio, sameAs: (site.links || []).map((l) => l.url),
		subjectOf: papers.map((p) => ({ "@type": "ScholarlyArticle", headline: p.title, author: p.authors.map((a) => ({ "@type": "Person", name: a.replace(/\*$/, "") })), datePublished: String(p.year), url: p.links?.[0]?.url })),
	});
	document.head.appendChild(ld);
}
