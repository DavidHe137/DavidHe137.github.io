// Paper posters (SPEC §6) + the felt letterboard. Fully data-driven from content/*.json:
// adding a paper = one JSON entry + one image. Papers fill socket_poster_<n> in order, then overflow
// to socket_fridge_overflow_<n> as magnet-held prints.
//
// Socket convention: an empty whose local +Z points out of the wall; its scale (x, y) is the poster's
// outer size in metres (fallback 0.32 × 0.42). extras.w / extras.h override the scale.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
import { loadImage } from "../engine/assets.js";
import { lensFor } from "../engine/camera.js";

const FONTS = ["700 80px 'Playfair Display'", "italic 400 60px 'Playfair Display'", "400 60px 'EB Garamond'", "italic 400 60px 'EB Garamond'", "600 60px 'EB Garamond'", "700 60px 'Inter'", "500 60px 'Inter'"];
async function fontsReady() {
	try { await Promise.race([Promise.all(FONTS.map((f) => document.fonts.load(f))), new Promise((r) => setTimeout(r, 2500))]); } catch {}
}

function socketSize(s) {
	const ex = s.userData || {};
	const sc = new THREE.Vector3();
	s.matrixWorld.decompose(new THREE.Vector3(), new THREE.Quaternion(), sc);
	let w = ex.w ?? sc.x, h = ex.h ?? sc.y;
	if (!(w > 0.05 && w < 2) || Math.abs(w - 1) < 1e-3) w = 0.32;
	if (!(h > 0.05 && h < 2) || Math.abs(h - 1) < 1e-3) h = 0.42;
	return { w, h };
}

function wrap(ctx, text, maxW) {
	const words = text.split(/\s+/), lines = [];
	let line = "";
	for (const w of words) {
		const t = line ? line + " " + w : w;
		if (ctx.measureText(t).width > maxW && line) { lines.push(line); line = w; } else line = t;
	}
	if (line) lines.push(line);
	return lines;
}

// Authors as rich runs with `me` in bold; returns laid-out lines.
function layoutAuthors(ctx, authors, me, maxW, size) {
	const runs = authors.map((a, i) => ({ text: a + (i < authors.length - 1 ? "," : ""), bold: a === me }));
	const lines = [[]];
	let x = 0;
	for (const r of runs) {
		ctx.font = `${r.bold ? "700" : "400"} ${size}px 'EB Garamond', Georgia, serif`;
		const w = ctx.measureText(r.text + " ").width;
		if (x + w > maxW && lines[lines.length - 1].length) { lines.push([]); x = 0; }
		lines[lines.length - 1].push({ ...r, x, w });
		x += w;
	}
	return lines;
}

// A printed poster: cream stock, figure, venue, title, authors, links. px is the canvas height.
export function drawPoster(paper, img, aspect, { px = 1400, magnet = false } = {}) {
	const H = px, W = Math.round(px * aspect);
	const c = document.createElement("canvas");
	c.width = W; c.height = H;
	const ctx = c.getContext("2d");
	const u = H / 1000; // layout unit
	// paper stock with a subtle tooth
	const grd = ctx.createLinearGradient(0, 0, W, H);
	grd.addColorStop(0, "#f6efe1"); grd.addColorStop(1, "#efe5d2");
	ctx.fillStyle = grd; ctx.fillRect(0, 0, W, H);
	let seed = 1;
	const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
	for (let i = 0; i < 9000; i++) { ctx.fillStyle = `rgba(${rnd() < 0.5 ? "90,70,40" : "255,255,255"},${0.025 + rnd() * 0.03})`; ctx.fillRect(rnd() * W, rnd() * H, 1.5, 1.5); }
	const m = 58 * u;
	// figure, "cover" fit into the top block with a hairline
	const figH = H * 0.47;
	if (img) {
		// "contain" fit: figures must never be cropped; letterbox on white plate
		ctx.fillStyle = "#fbf8f1"; ctx.fillRect(m, m, W - 2 * m, figH);
		const pad = 16 * u, bw = W - 2 * m - 2 * pad, bh = figH - 2 * pad;
		const sc = Math.min(bw / img.width, bh / img.height);
		const dw = img.width * sc, dh = img.height * sc;
		ctx.drawImage(img, m + pad + (bw - dw) / 2, m + pad + (bh - dh) / 2, dw, dh);
		// ink sits into the paper: multiply a little warmth over the figure
		ctx.globalCompositeOperation = "multiply";
		ctx.fillStyle = "rgba(246,236,214,0.12)"; ctx.fillRect(m, m, W - 2 * m, figH);
		ctx.globalCompositeOperation = "source-over";
	} else {
		ctx.fillStyle = "#2c3e50"; ctx.fillRect(m, m, W - 2 * m, figH);
	}
	ctx.strokeStyle = "rgba(40,30,20,0.6)"; ctx.lineWidth = 1.5 * u; ctx.strokeRect(m, m, W - 2 * m, figH);
	const maxW = W - 2 * m;
	const footerTop = H - m - 70 * u;
	const venue = (paper.venue || "").toUpperCase();
	// fit: shrink title/authors together until the block clears the footer
	let fit = 1, lines, al, ts, as;
	for (let iter = 0; iter < 14; iter++) {
		ts = 54 * u * fit; as = 30 * u * fit;
		ctx.font = `700 ${ts}px 'Playfair Display', Georgia, serif`;
		lines = wrap(ctx, paper.title, maxW);
		al = layoutAuthors(ctx, paper.authors || [], paper.me, maxW, as);
		const end = m + figH + 56 * u + 80 * u + lines.length * ts * 1.14 + 18 * u + al.length * as * 1.3;
		if (end < footerTop && lines.length <= 4) break;
		fit *= 0.93;
	}
	let y = m + figH + 56 * u;
	// venue (small caps, wine red)
	ctx.fillStyle = "#8c2a2a";
	ctx.font = `600 ${26 * u}px 'Inter', 'Helvetica Neue', sans-serif`;
	ctx.textBaseline = "alphabetic";
	ctx.save(); if ("letterSpacing" in ctx) ctx.letterSpacing = `${4 * u}px`;
	ctx.fillText(venue, m, y);
	ctx.restore();
	y += 22 * u;
	ctx.fillStyle = "#8c2a2a"; ctx.fillRect(m, y, 70 * u, 3 * u);
	y += 58 * u;
	ctx.fillStyle = "#1f1712";
	ctx.font = `700 ${ts}px 'Playfair Display', Georgia, serif`;
	for (const l of lines) { ctx.fillText(l, m, y); y += ts * 1.14; }
	y += 18 * u;
	for (const line of al) {
		for (const r of line) { ctx.font = `${r.bold ? "700" : "400"} ${as}px 'EB Garamond', Georgia, serif`; ctx.fillStyle = r.bold ? "#1f1712" : "#4a3a2e"; ctx.fillText(r.text, m + r.x, y); }
		y += as * 1.3;
	}
	// footer: links + year
	const fy = H - m;
	ctx.fillStyle = "rgba(40,30,20,0.55)"; ctx.fillRect(m, fy - 46 * u, maxW, 1.2 * u);
	ctx.font = `500 ${22 * u}px 'Inter', 'Helvetica Neue', sans-serif`;
	ctx.fillStyle = "#4a3a2e";
	ctx.fillText((paper.links || []).map((l) => l.label).join("   ·   "), m, fy - 8 * u);
	ctx.textAlign = "right";
	ctx.fillText(String(paper.year || ""), W - m, fy - 8 * u);
	ctx.textAlign = "left";
	if (magnet) { ctx.fillStyle = "rgba(0,0,0,0.08)"; ctx.fillRect(0, 0, W, 6 * u); }
	const t = new THREE.CanvasTexture(c);
	t.colorSpace = THREE.SRGBColorSpace;
	t.anisotropy = 16;
	t.generateMipmaps = true;
	t.minFilter = THREE.LinearMipmapLinearFilter;
	return t;
}

function frameGeometry(w, h, depth, bar) {
	// one-piece moulding: rectangle with a rectangular hole, extruded with a rounded bevel
	const bv = Math.min(0.0035, bar * 0.25);
	const W = w / 2 - bv, H = h / 2 - bv, iw = w / 2 - bar + bv, ih = h / 2 - bar + bv;
	const shape = new THREE.Shape([new THREE.Vector2(-W, -H), new THREE.Vector2(W, -H), new THREE.Vector2(W, H), new THREE.Vector2(-W, H)]);
	shape.holes.push(new THREE.Path([new THREE.Vector2(-iw, -ih), new THREE.Vector2(-iw, ih), new THREE.Vector2(iw, ih), new THREE.Vector2(iw, -ih)]));
	const g = new THREE.ExtrudeGeometry(shape, { depth: depth - 2 * bv, bevelEnabled: true, bevelThickness: bv, bevelSize: bv, bevelSegments: 4, curveSegments: 1 });
	g.translate(0, 0, bv);
	// planar UVs so wood/lacquer maps would run along the bars
	return g;
}

const FRAME_STYLES = [
	{ color: "#141110", rough: 0.45, metal: 0.0, clearcoat: 0.6 }, // black lacquer
	{ color: "#5a3a22", rough: 0.5, metal: 0.0, clearcoat: 0.3 }, // walnut
	{ color: "#b08a4a", rough: 0.32, metal: 1.0, clearcoat: 0.0 }, // brass
	{ color: "#ece6da", rough: 0.6, metal: 0.0, clearcoat: 0.2 }, // white wood
];

function framedPoster(paper, tex, w, h, style) {
	const g = new THREE.Group();
	const bar = 0.018, depth = 0.022, matW = 0.028;
	const fm = new THREE.MeshPhysicalMaterial({ color: style.color, roughness: style.rough, metalness: style.metal, clearcoat: style.clearcoat, clearcoatRoughness: 0.2 });
	const frame = new THREE.Mesh(frameGeometry(w, h, depth, bar), fm);
	frame.castShadow = frame.receiveShadow = true;
	g.add(frame);
	// backing / mat board
	const matBoard = new THREE.Mesh(new THREE.BoxGeometry(w - 2 * bar, h - 2 * bar, 0.004).translate(0, 0, 0.004), new THREE.MeshStandardMaterial({ color: "#f3eee4", roughness: 0.9 }));
	matBoard.receiveShadow = true;
	g.add(matBoard);
	// print
	const pw = w - 2 * bar - 2 * matW, ph = h - 2 * bar - 2 * matW;
	const print = new THREE.Mesh(new THREE.PlaneGeometry(pw, ph), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.88, color: new THREE.Color(0.8, 0.8, 0.8) }));
	print.position.z = 0.0065;
	print.receiveShadow = true;
	g.add(print);
	// mat bevel shadow line
	const bevel = new THREE.Mesh(new THREE.PlaneGeometry(pw + 0.004, ph + 0.004), new THREE.MeshBasicMaterial({ color: "#000", transparent: true, opacity: 0.18, depthWrite: false }));
	bevel.position.z = 0.0062;
	g.add(bevel);
	// glass: thin, reflective, almost invisible
	const glass = new THREE.Mesh(new THREE.PlaneGeometry(w - 2 * bar, h - 2 * bar), new THREE.MeshPhysicalMaterial({ name: "GLASS_poster", color: "#000000", roughness: 0.04, metalness: 0, specularIntensity: 1, envMapIntensity: 1.2, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false }));
	glass.position.z = depth - 0.003;
	glass.renderOrder = 10;
	g.add(glass);
	g.userData.hit = [frame, print, glass, matBoard];
	return g;
}

function magnetPrint(paper, tex, w, h, i) {
	const g = new THREE.Group();
	const print = new THREE.Mesh(new THREE.PlaneGeometry(w, h, 8, 8), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.85, side: THREE.DoubleSide }));
	// slight paper curl
	const p = print.geometry.attributes.position;
	for (let k = 0; k < p.count; k++) { const y = p.getY(k) / h + 0.5; p.setZ(k, 0.002 + 0.006 * (1 - y) ** 2); }
	print.geometry.computeVertexNormals();
	print.position.z = 0.001;
	print.castShadow = print.receiveShadow = true;
	g.add(print);
	const colors = ["#d2352b", "#2b6cd2", "#e5b62c", "#2e9d5c"];
	const magnet = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.013, 0.008, 32).rotateX(Math.PI / 2), new THREE.MeshPhysicalMaterial({ color: colors[i % 4], roughness: 0.3, clearcoat: 1 }));
	magnet.position.set(0, h / 2 - 0.018, 0.006);
	magnet.castShadow = true;
	g.add(magnet);
	g.userData.hit = [print, magnet];
	return g;
}

// the frames on the ledge stood 4 mm above it and leant on nothing: the back one now touches the wall, the front one the back one
const SIT = { socket_poster_0: [0, -0.0024, -0.0233], socket_poster_1: [0, -0.0048, -0.0152] };

export async function buildPosters(papers, sockets) {
	await fontsReady();
	const wall = Object.keys(sockets).filter((n) => /^socket_poster_\d+$/.test(n)).sort((a, b) => Number(a.split("_").pop()) - Number(b.split("_").pop()));
	const fridge = Object.keys(sockets).filter((n) => /^socket_fridge_overflow_\d+$/.test(n)).sort((a, b) => Number(a.split("_").pop()) - Number(b.split("_").pop()));
	const slots = [...wall.map((n) => ({ n, kind: "wall" })), ...fridge.map((n) => ({ n, kind: "fridge" }))];
	const imgs = await Promise.all(papers.map((p) => (p.image ? loadImage(p.image) : null)));
	const group = new THREE.Group();
	group.name = "posters";
	const items = [];
	papers.forEach((paper, i) => {
		const slot = slots[i];
		if (!slot) { console.warn(`[posters] no socket left for "${paper.id}"`); return; }
		const s = sockets[slot.n];
		const { w, h } = socketSize(s);
		const pos = new THREE.Vector3(), quat = new THREE.Quaternion();
		s.matrixWorld.decompose(pos, quat, new THREE.Vector3());
		const anchor = new THREE.Group();
		anchor.position.copy(pos); anchor.quaternion.copy(quat); if (SIT[slot.n]) anchor.position.add(new THREE.Vector3(...SIT[slot.n]));
		anchor.name = `poster_${paper.id}`;
		let obj;
		if (slot.kind === "wall") {
			const bar = 0.018, matW = 0.028;
			const tex = drawPoster(paper, imgs[i], (w - 2 * bar - 2 * matW) / (h - 2 * bar - 2 * matW));
			obj = framedPoster(paper, tex, w, h, FRAME_STYLES[i % FRAME_STYLES.length]);
		} else {
			const tex = drawPoster(paper, imgs[i], w / h, { px: 900, magnet: true });
			obj = magnetPrint(paper, tex, w, h, i);
		}
		anchor.add(obj);
		group.add(anchor);
		const item = { paper, anchor, obj, w, h, kind: slot.kind, hover: 0, hoverTarget: 0 };
		obj.userData.hit.forEach((m) => (m.userData.poster = item));
		items.push(item);
	});
	return { group, items };
}

// Hover lift: frame lifts off the wall and tilts a touch toward the camera.
export function updatePosters(items, dt) {
	for (const it of items) {
		const k = 1 - Math.exp(-dt * 10);
		it.hover += (it.hoverTarget - it.hover) * k;
		const e = it.hover;
		it.obj.position.z = e * (it.kind === "wall" ? 0.018 : 0.008);
		it.obj.rotation.x = -e * 0.03;
		it.obj.scale.setScalar(1 + e * 0.012);
	}
}

// Camera pose that frames a poster (used for the click dolly). side>0 shifts the poster left of centre.
export function posterPose(item, fov, aspect, side = 0) {
	const n = new THREE.Vector3(0, 0, 1).applyQuaternion(item.anchor.quaternion);
	const right = new THREE.Vector3(1, 0, 0).applyQuaternion(item.anchor.quaternion);
	const c = item.anchor.position.clone().addScaledVector(n, 0.015);
	if (aspect < 1) { // the card lies over the bottom of the screen: the poster fills the space above it
		const lens = lensFor(fov, aspect), card = Math.min(0.52, 290 / innerHeight), free = 1 - card;
		const tv = Math.tan(THREE.MathUtils.degToRad(lens.fov) / 2);
		const d = Math.max(item.h / (free * 0.8) / 2 / tv, item.w / 0.72 / 2 / (tv * aspect));
		const target = c.clone(); target.y -= (0.5 + lens.shift - free / 2) * 2 * d * tv;
		return { pos: target.clone().addScaledVector(n, d), target, fov, focus: d, fStop: 2.8 };
	}
	const vfov = THREE.MathUtils.degToRad(fov);
	const fill = 0.78;
	let d = (item.h / fill / 2) / Math.tan(vfov / 2);
	const hfov = 2 * Math.atan(Math.tan(vfov / 2) * aspect);
	d = Math.max(d, (item.w / 0.45 / 2) / Math.tan(hfov / 2));
	const target = c.clone().addScaledVector(right, side * Math.tan(hfov / 2) * d * 0.42);
	const pos = target.clone().addScaledVector(n, d);
	pos.y += 0.0;
	return { pos, target, fov, focus: d, fStop: 2.8 };
}

// ---------------------------------------------------------------- letterboard (SPEC §6)
export function buildLetterboard(text, socket) {
	const W = 0.32, H = 0.22;
	const c = document.createElement("canvas");
	c.width = 1280; c.height = 880;
	const ctx = c.getContext("2d");
	ctx.fillStyle = "#151313"; ctx.fillRect(0, 0, c.width, c.height);
	let seed = 5; const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
	for (let i = 0; i < 26000; i++) { const v = 25 + rnd() * 30; ctx.fillStyle = `rgba(${v},${v},${v},0.5)`; ctx.fillRect(rnd() * c.width, rnd() * c.height, 2, 2); }
	const rows = 11, rh = c.height / rows;
	for (let i = 1; i < rows; i++) { ctx.fillStyle = "rgba(0,0,0,0.8)"; ctx.fillRect(0, i * rh - 3, c.width, 4); ctx.fillStyle = "rgba(255,255,255,0.04)"; ctx.fillRect(0, i * rh + 1, c.width, 2); }
	const words = text.toUpperCase().split(/\s+/);
	ctx.font = `700 ${rh * 1.7}px 'Inter', 'Helvetica Neue', Arial, sans-serif`;
	ctx.textAlign = "left";
	const startRow = Math.floor((rows - words.length * 2) / 2) + 2;
	words.forEach((wd, i) => {
		const tw = ctx.measureText(wd).width + (wd.length - 1) * rh * 0.25;
		let x = (c.width - tw) / 2;
		const y = (startRow + i * 2.2) * rh;
		for (let k = 0; k < wd.length; k++) {
			const ch = wd[k];
			const jitter = (rnd() - 0.5) * 0.03;
			ctx.save(); ctx.translate(x, y); ctx.rotate(jitter);
			ctx.fillStyle = "rgba(0,0,0,0.6)"; ctx.fillText(ch, 3, 4);
			ctx.fillStyle = "#f4f1ea"; ctx.fillText(ch, 0, 0);
			ctx.restore();
			x += ctx.measureText(ch).width + rh * 0.25;
		}
	});
	const tex = new THREE.CanvasTexture(c);
	tex.colorSpace = THREE.SRGBColorSpace;
	tex.anisotropy = 16;
	const g = new THREE.Group();
	g.name = "letterboard";
	const frame = new THREE.Mesh(new RoundedBoxGeometry(W, H, 0.02, 3, 0.004), new THREE.MeshStandardMaterial({ color: "#b48a5a", roughness: 0.55 }));
	frame.position.set(0, H / 2, 0.0);
	const felt = new THREE.Mesh(new THREE.PlaneGeometry(W - 0.024, H - 0.024), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.95, roughnessMap: null }));
	felt.position.set(0, H / 2, 0.0105);
	frame.castShadow = frame.receiveShadow = felt.receiveShadow = true;
	g.add(frame, felt);
	if (socket) {
		socket.updateMatrixWorld(true);
		const p = new THREE.Vector3(), q = new THREE.Quaternion();
		socket.matrixWorld.decompose(p, q, new THREE.Vector3());
		g.position.copy(p); g.quaternion.copy(q);
	}
	return g;
}
