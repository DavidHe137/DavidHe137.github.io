// Graceful stand-ins so the page always runs while other tracks' assets are missing.
// These are deliberately simple; each is replaced as soon as the real asset exists.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";

// ---------------------------------------------------------------- deterministic RNG
export function rng(seed = 1) {
	let s = seed >>> 0;
	return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
}

// ---------------------------------------------------------------- canvas textures
function canvasTex(w, h, draw, srgb = true, repeat = [1, 1]) {
	const c = document.createElement("canvas");
	c.width = w; c.height = h;
	draw(c.getContext("2d"), w, h);
	const t = new THREE.CanvasTexture(c);
	t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
	t.wrapS = t.wrapT = THREE.RepeatWrapping;
	t.repeat.set(...repeat);
	t.anisotropy = 8;
	return t;
}

function grain(ctx, x, y, w, h, base, r, lines = 40, dark = 0.25) {
	ctx.fillStyle = base;
	ctx.fillRect(x, y, w, h);
	for (let i = 0; i < lines; i++) {
		const yy = y + r() * h, amp = 1 + r() * 3, f = 0.004 + r() * 0.01, ph = r() * 9;
		ctx.strokeStyle = `rgba(40,20,8,${0.05 + r() * dark})`;
		ctx.lineWidth = 0.5 + r() * 1.6;
		ctx.beginPath();
		for (let xx = x; xx <= x + w; xx += 6) ctx.lineTo(xx, yy + Math.sin(xx * f + ph) * amp + Math.sin(xx * f * 3.1 + ph) * amp * 0.3);
		ctx.stroke();
	}
}

const TEX = {};
export function textures() {
	if (TEX.ready) return TEX;
	const r = rng(7);
	// butcher block: end-glued maple/walnut strips running along X
	TEX.butcher = canvasTex(2048, 512, (ctx, w, h) => {
		const pal = ["#b98a57", "#a8784a", "#c39462", "#9b6a3e", "#b07f4c", "#8a5a33"];
		let y = 0;
		while (y < h) {
			const sh = 18 + r() * 22;
			let x = 0;
			while (x < w) { const sw = 300 + r() * 700; grain(ctx, x, y, sw, sh, pal[Math.floor(r() * pal.length)], r, 6, 0.3); ctx.fillStyle = "rgba(30,15,5,0.35)"; ctx.fillRect(x, y, 1.2, sh); x += sw; }
			ctx.fillStyle = "rgba(30,15,5,0.25)"; ctx.fillRect(0, y, w, 1);
			y += sh;
		}
		// knife marks / wear
		for (let i = 0; i < 260; i++) { ctx.strokeStyle = `rgba(255,240,220,${0.04 + r() * 0.06})`; ctx.lineWidth = 0.6; const x0 = r() * w, y0 = r() * h, a = r() * Math.PI; ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x0 + Math.cos(a) * 30 * r(), y0 + Math.sin(a) * 30 * r()); ctx.stroke(); }
		for (let i = 0; i < 30; i++) { ctx.fillStyle = `rgba(60,30,10,${0.03 + r() * 0.05})`; ctx.beginPath(); ctx.ellipse(r() * w, r() * h, 20 + r() * 80, 10 + r() * 30, r() * 3, 0, 7); ctx.fill(); }
	}, true, [2, 1]);
	TEX.butcherRough = canvasTex(512, 256, (ctx, w, h) => {
		ctx.fillStyle = "#8c8c8c"; ctx.fillRect(0, 0, w, h);
		for (let i = 0; i < 500; i++) { const v = 100 + r() * 90; ctx.fillStyle = `rgba(${v},${v},${v},0.25)`; ctx.fillRect(r() * w, r() * h, 2 + r() * 50, 1 + r() * 4); }
	}, false, [2, 1]);
	TEX.oak = canvasTex(1024, 1024, (ctx, w, h) => {
		const pal = ["#8c6440", "#9a7049", "#7d5634", "#a47a50", "#86603c"];
		const pw = w / 6;
		for (let i = 0; i < 6; i++) {
			let y = -r() * 400;
			while (y < h) { const L = 300 + r() * 500; grain(ctx, i * pw, y, pw, L, pal[Math.floor(r() * pal.length)], r, 26, 0.2); ctx.fillStyle = "rgba(25,12,5,0.6)"; ctx.fillRect(i * pw, y, pw, 2); y += L; }
			ctx.fillStyle = "rgba(25,12,5,0.7)"; ctx.fillRect(i * pw, 0, 2, h);
		}
	}, true, [3, 3]);
	TEX.walnut = canvasTex(512, 1024, (ctx, w, h) => {
		grain(ctx, 0, 0, w, h, "#4a2e1c", r, 90, 0.35);
		ctx.save(); ctx.translate(w / 2, h / 2); ctx.rotate(Math.PI / 2); ctx.translate(-h / 2, -w / 2);
		ctx.restore();
	}, true);
	TEX.plaster = canvasTex(512, 512, (ctx, w, h) => {
		ctx.fillStyle = "#d8cbb6"; ctx.fillRect(0, 0, w, h);
		for (let i = 0; i < 3000; i++) { const v = 190 + r() * 50; ctx.fillStyle = `rgba(${v},${v - 8},${v - 20},0.08)`; ctx.beginPath(); ctx.arc(r() * w, r() * h, 2 + r() * 14, 0, 7); ctx.fill(); }
	}, true, [4, 3]);
	TEX.ready = true;
	return TEX;
}

const M = (o) => new THREE.MeshStandardMaterial(o);
const P = (o) => new THREE.MeshPhysicalMaterial(o);
const rbox = (w, h, d, r = 0.006, s = 3) => new RoundedBoxGeometry(w, h, d, s, Math.min(r, w / 2.01, h / 2.01, d / 2.01));

function add(parent, geo, mat, pos, name, rot) {
	const m = new THREE.Mesh(geo, mat);
	m.position.set(...pos);
	if (rot) m.rotation.set(...rot);
	if (name) m.name = name;
	m.castShadow = m.receiveShadow = true;
	parent.add(m);
	return m;
}
function empty(parent, name, pos, scale = [1, 1, 1], rot = [0, 0, 0]) {
	const e = new THREE.Object3D();
	e.name = name; e.position.set(...pos); e.scale.set(...scale); e.rotation.set(...rot);
	parent.add(e);
	return e;
}

// ---------------------------------------------------------------- kitchen stand-in (SPEC §3)
export function buildKitchenStandin() {
	const T = textures();
	const root = new THREE.Group();
	root.name = "kitchen";
	const wood = M({ map: T.butcher, roughnessMap: T.butcherRough, roughness: 0.62, color: "#ffffff" });
	const oak = M({ map: T.oak, roughness: 0.55 });
	const walnut = M({ map: T.walnut, roughness: 0.5, color: "#c9b0a0" });
	const plaster = M({ map: T.plaster, roughness: 0.92, color: "#f2e6d4" });
	const steelBlack = M({ color: "#141414", roughness: 0.35, metalness: 0.8 });
	const stainless = M({ color: "#c9c9c6", roughness: 0.28, metalness: 1.0 });
	const enamel = P({ color: "#121212", roughness: 0.25, clearcoat: 1, clearcoatRoughness: 0.08 });
	const brass = M({ color: "#c9a24a", roughness: 0.25, metalness: 1 });

	// floor
	const floor = add(root, new THREE.PlaneGeometry(9, 7), oak, [0.5, 0, 1.5], "floor", [-Math.PI / 2, 0, 0]);
	floor.castShadow = false;
	oak.map.repeat.set(4.5, 3.5);
	// ceiling
	add(root, new THREE.PlaneGeometry(9, 7), M({ color: "#e8dccb", roughness: 0.95 }), [0.5, 3.0, 1.5], "ceiling", [Math.PI / 2, 0, 0]);
	// back wall around the window opening x∈[-2,0.35], y∈[1.0,2.85]
	const wz = -0.66;
	const wallPiece = (x0, x1, y0, y1) => {
		const g = new THREE.PlaneGeometry(x1 - x0, y1 - y0);
		const uv = g.attributes.uv;
		for (let i = 0; i < uv.count; i++) uv.setXY(i, (x0 + uv.getX(i) * (x1 - x0)) / 2, (y0 + uv.getY(i) * (y1 - y0)) / 2);
		add(root, g, plaster, [(x0 + x1) / 2, (y0 + y1) / 2, wz], "wall");
	};
	wallPiece(-3.5, 3.5, 2.85, 3.0);
	wallPiece(-3.5, 3.5, 0, 1.0);
	wallPiece(-3.5, -2.0, 1.0, 2.85);
	wallPiece(0.35, 3.5, 1.0, 2.85);
	// window reveal (wall thickness 0.22) and the deep sill
	const reveal = M({ map: T.plaster, roughness: 0.9, color: "#e9dcc8" });
	add(root, new THREE.BoxGeometry(0.02, 1.85, 0.24), reveal, [-2.01, 1.925, wz - 0.11]);
	add(root, new THREE.BoxGeometry(0.02, 1.85, 0.24), reveal, [0.36, 1.925, wz - 0.11]);
	add(root, new THREE.BoxGeometry(2.4, 0.02, 0.24), reveal, [-0.825, 2.86, wz - 0.11]);
	add(root, rbox(2.42, 0.035, 0.3, 0.008), walnut, [-0.825, 0.9825, wz - 0.08], "sill");
	// steel mullions, 4 bays + transom
	const fz = wz - 0.2;
	for (let i = 0; i <= 4; i++) add(root, rbox(0.035, 1.85, 0.05, 0.004), steelBlack, [-2.0 + i * 0.5875, 1.925, fz], "mullion");
	add(root, rbox(2.38, 0.035, 0.05, 0.004), steelBlack, [-0.825, 2.1, fz], "transom");
	add(root, rbox(2.38, 0.04, 0.05, 0.004), steelBlack, [-0.825, 1.02, fz], "frame");
	add(root, rbox(2.38, 0.04, 0.05, 0.004), steelBlack, [-0.825, 2.83, fz], "frame");
	const glass = P({ color: "#ffffff", roughness: 0.04, metalness: 0, transparent: true, opacity: 0.07, envMapIntensity: 1.5, depthWrite: false });
	const gl = add(root, new THREE.PlaneGeometry(2.35, 1.85), glass, [-0.825, 1.925, fz - 0.005], "GLASS_window");
	gl.castShadow = false; gl.receiveShadow = false;

	// counter: butcher block top, 4 cm, top y=0.92, x∈[-2,2], z∈[-0.64,0]
	const top = add(root, rbox(4.0, 0.04, 0.64, 0.012, 4), wood, [0, 0.9, -0.32], "counter_top");
	// backsplash
	add(root, rbox(4.0, 0.08, 0.015, 0.004), wood, [0, 0.96, -0.648], "backsplash");
	// lower cabinets (walnut) with doors and toe kick
	add(root, new THREE.BoxGeometry(4.0, 0.1, 0.56), M({ color: "#120c08", roughness: 0.8 }), [0, 0.05, -0.36], "toekick");
	const doors = [-2, -1.5, -1, -0.5, 0, 0.5, 1.5, 2];
	for (let i = 0; i < doors.length - 1; i++) {
		const x0 = doors[i], x1 = doors[i + 1];
		if (x0 === 0.5) continue;
		add(root, rbox(x1 - x0 - 0.006, 0.76, 0.02, 0.004), walnut, [(x0 + x1) / 2, 0.49, -0.02], "cabinet_door");
		add(root, rbox(0.012, 0.16, 0.012, 0.005), brass, [x0 + (i % 2 ? 0.04 : x1 - x0 - 0.04), 0.72, -0.002], "pull");
	}
	add(root, new THREE.BoxGeometry(4.0, 0.78, 0.6), walnut, [0, 0.49, -0.34], "cabinet_body");
	// range: cooktop (x∈[0.75,1.5]) flush at 0.92, grates, brass knobs, stainless oven front
	add(root, rbox(0.75, 0.012, 0.62, 0.004), enamel, [1.125, 0.916, -0.32], "cooktop");
	const grate = M({ color: "#0b0b0b", roughness: 0.6, metalness: 0.4 });
	for (const [x, z] of [[0.93, -0.47], [1.32, -0.47], [0.93, -0.17], [1.32, -0.17]]) {
		add(root, new THREE.CylinderGeometry(0.045, 0.05, 0.012, 32), M({ color: "#2a2622", roughness: 0.5, metalness: 0.8 }), [x, 0.928, z], "burner");
		const t = add(root, new THREE.TorusGeometry(0.1, 0.006, 8, 48), grate, [x, 0.95, z], "grate", [Math.PI / 2, 0, 0]);
		for (let k = 0; k < 4; k++) add(root, new THREE.BoxGeometry(0.2, 0.012, 0.01), grate, [x, 0.95, z], "grate", [0, (k * Math.PI) / 4, 0]);
	}
	add(root, rbox(0.75, 0.78, 0.02, 0.006), stainless, [1.125, 0.49, -0.01], "oven_front");
	for (let k = 0; k < 4; k++) add(root, new THREE.CylinderGeometry(0.018, 0.02, 0.025, 24), brass, [0.86 + k * 0.17, 0.83, 0.012], "knob", [Math.PI / 2, 0, 0]);
	add(root, rbox(0.6, 0.02, 0.02, 0.008), brass, [1.125, 0.72, 0.02], "oven_handle");
	// hood (slim) above the range
	add(root, rbox(0.8, 0.14, 0.5, 0.01), stainless, [1.125, 2.22, -0.41], "hood");
	add(root, rbox(0.34, 0.7, 0.3, 0.01), stainless, [1.125, 2.64, -0.5], "hood_chimney");

	// gallery: open walnut shelf (high), posters below it
	add(root, rbox(1.5, 0.035, 0.2, 0.006), walnut, [1.25, 1.95, -0.56], "shelf");
	// fridge (stainless) x∈[2.05,2.95]
	add(root, rbox(0.9, 1.85, 0.7, 0.02, 4), stainless, [2.5, 0.925, -0.3], "fridge");
	add(root, rbox(0.02, 0.6, 0.03, 0.008), stainless, [2.1, 1.35, 0.07], "fridge_handle");

	// pendants: black enamel domes on cords
	const shade = P({ color: "#0d0d0d", roughness: 0.3, clearcoat: 1, clearcoatRoughness: 0.1, side: THREE.DoubleSide });
	const shadeGeo = new THREE.LatheGeometry([[0.004, 0.0], [0.03, 0.0], [0.05, -0.02], [0.1, -0.09], [0.135, -0.15], [0.14, -0.155]].map(([x, y]) => new THREE.Vector2(x, y)), 48);
	for (const x of [-0.72, 0.1, 0.92]) {
		add(root, shadeGeo, shade, [x, 1.98, -0.3], "pendant_shade");
		add(root, new THREE.CylinderGeometry(0.0025, 0.0025, 1.02, 6), M({ color: "#111", roughness: 0.6 }), [x, 2.49, -0.3], "pendant_cord");
		const bulb = add(root, new THREE.SphereGeometry(0.035, 24, 16), M({ color: "#000", emissive: "#ffcf9a", emissiveIntensity: 60 }), [x, 1.865, -0.3], "pendant_bulb");
		bulb.castShadow = false;
	}

	// sockets (SPEC §5/§6): posters salon-style on the gallery wall (scale = poster w,h in metres)
	const pz = wz + 0.012;
	const posters = [[0.68, 1.42, 0.3, 0.4], [1.06, 1.36, 0.28, 0.28], [1.06, 1.69, 0.3, 0.24], [1.45, 1.46, 0.3, 0.4], [1.8, 1.4, 0.26, 0.34], [1.8, 1.76, 0.24, 0.2]];
	posters.forEach(([x, y, w, h], i) => empty(root, `socket_poster_${i + 1}`, [x, y, pz], [w, h, 1]));
	[[2.3, 1.45], [2.68, 1.38], [2.3, 1.02], [2.68, 0.98]].forEach(([x, y], i) => empty(root, `socket_fridge_overflow_${i + 1}`, [x, y, 0.052], [0.2, 0.26, 1], [0, 0, (i % 2 ? -1 : 1) * 0.05]));
	empty(root, "socket_letterboard", [0.6, 0.92, -0.585], [1, 1, 1], [-0.2, -0.15, 0]);
	return root;
}

// ---------------------------------------------------------------- skyline stand-in (rendered in the sky scene)
export function buildSkylineStandin() {
	const g = new THREE.Group();
	g.name = "skyline";
	// sky dome: blue hour gradient
	const sky = new THREE.Mesh(new THREE.SphereGeometry(4000, 48, 24), new THREE.ShaderMaterial({
		side: THREE.BackSide, depthWrite: false,
		vertexShader: `varying vec3 vDir; void main(){ vDir = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
		fragmentShader: `varying vec3 vDir; void main(){ float h = vDir.y; vec3 top = vec3(0.025,0.05,0.16); vec3 mid = vec3(0.09,0.14,0.36); vec3 hor = vec3(0.55,0.32,0.34); vec3 glow = vec3(1.1,0.55,0.25);
			vec3 c = mix(hor, mid, smoothstep(0.0, 0.12, h)); c = mix(c, top, smoothstep(0.12, 0.6, h));
			c += glow * exp(-max(h,0.0) * 40.0) * 0.5 * smoothstep(-0.5, 0.3, -vDir.x * 0.3 + 0.2);
			if (h < 0.0) c = vec3(0.02,0.03,0.06);
			gl_FragColor = vec4(c * 1.2, 1.0); }`,
	}));
	g.add(sky);
	// water
	const water = new THREE.Mesh(new THREE.PlaneGeometry(8000, 3000), new THREE.ShaderMaterial({
		vertexShader: `varying vec3 vW; void main(){ vec4 w = modelMatrix * vec4(position,1.0); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`,
		fragmentShader: `varying vec3 vW; float h(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7)))*43758.5453); }
			void main(){ float d = length(vW.xz); vec3 c = mix(vec3(0.03,0.05,0.11), vec3(0.18,0.14,0.22), smoothstep(200.0, 1600.0, -vW.z));
			float streak = h(vec2(floor(vW.x / 6.0), 0.0)); float wv = h(floor(vW.xz / vec2(6.0, 2.0)));
			c += vec3(1.0,0.7,0.4) * step(0.82, streak) * step(0.6, wv) * smoothstep(1500.0, 500.0, -vW.z) * 0.9;
			gl_FragColor = vec4(c, 1.0); }`,
	}));
	water.rotation.x = -Math.PI / 2;
	water.position.set(0, -12, -1200);
	g.add(water);
	// towers: instanced boxes with a lit-window shader
	const r = rng(42);
	const N = 420;
	const geo = new THREE.BoxGeometry(1, 1, 1).translate(0, 0.5, 0);
	const towerMat = new THREE.ShaderMaterial({
		vertexShader: `attribute vec4 aParams; varying vec3 vLocal; varying vec3 vScale; varying vec4 vP; varying vec3 vW; varying vec3 vN;
			void main(){ vec4 w = modelMatrix * instanceMatrix * vec4(position,1.0); vW = w.xyz; vLocal = position; vScale = vec3(length(instanceMatrix[0].xyz), length(instanceMatrix[1].xyz), length(instanceMatrix[2].xyz)); vP = aParams; vN = normalize(mat3(instanceMatrix) * normal); gl_Position = projectionMatrix * viewMatrix * w; }`,
		fragmentShader: `varying vec3 vLocal; varying vec3 vScale; varying vec4 vP; varying vec3 vW; varying vec3 vN;
			float h(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7)))*43758.5453); }
			void main(){ vec2 f = abs(vN.x) > 0.5 ? vec2(vLocal.z * vScale.z, vLocal.y * vScale.y) : vec2(vLocal.x * vScale.x, vLocal.y * vScale.y);
				vec2 cell = floor(f / vec2(3.2, 3.6)); vec2 fr = fract(f / vec2(3.2, 3.6));
				float win = step(0.18, fr.x) * step(fr.x, 0.82) * step(0.2, fr.y) * step(fr.y, 0.8);
				float on = step(vP.x, h(cell + vP.yz * 100.0));
				vec3 warm = mix(vec3(1.0,0.62,0.3), vec3(0.75,0.85,1.0), step(0.75, h(cell * 1.7 + vP.y)));
				vec3 facade = mix(vec3(0.03,0.04,0.07), vec3(0.08,0.09,0.14), vLocal.y) * (abs(vN.x) > 0.5 ? 0.7 : 1.0);
				vec3 c = facade + warm * win * on * (0.8 + 2.2 * h(cell + 3.0)) * vP.w;
				if (vN.y > 0.5) c = vec3(0.04,0.05,0.08);
				float fogk = smoothstep(300.0, 2200.0, -vW.z); c = mix(c, vec3(0.16,0.15,0.27), fogk * 0.55);
				gl_FragColor = vec4(c, 1.0); }`,
	});
	const inst = new THREE.InstancedMesh(geo, towerMat, N);
	const params = new Float32Array(N * 4);
	const m4 = new THREE.Matrix4();
	for (let i = 0; i < N; i++) {
		const x = (r() - 0.5) * 2600 - 200, z = -520 - r() * 1300;
		const midtown = Math.exp(-(((x + 500) / 300) ** 2)) * 1.6 + Math.exp(-(((x - 700) / 200) ** 2)) * 1.2;
		const hgt = (25 + r() ** 2.4 * 150) * (1 + midtown * r() * 1.8);
		const w = 18 + r() * 40, d = 18 + r() * 40;
		m4.compose(new THREE.Vector3(x, -12, z), new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), (r() - 0.5) * 0.3), new THREE.Vector3(w, hgt, d));
		inst.setMatrixAt(i, m4);
		params.set([0.45 + r() * 0.35, r(), r(), 0.6 + r() * 0.8], i * 4);
	}
	geo.setAttribute("aParams", new THREE.InstancedBufferAttribute(params, 4));
	inst.frustumCulled = false;
	g.add(inst);
	// a suspension bridge (cables + towers + deck lights)
	const bridge = new THREE.Group();
	const dark = new THREE.MeshBasicMaterial({ color: "#05070d" });
	const deckY = 30, span = 900;
	for (const tx of [-span / 4, span / 4]) {
		const t = new THREE.Mesh(new THREE.BoxGeometry(14, 120, 10), dark);
		t.position.set(tx, -12 + 60, 0);
		bridge.add(t);
	}
	const deck = new THREE.Mesh(new THREE.BoxGeometry(span, 4, 20), dark);
	deck.position.y = deckY;
	bridge.add(deck);
	const pts = [];
	for (let i = 0; i <= 60; i++) {
		const x = -span / 2 + (span * i) / 60;
		const u = Math.abs(x) < span / 4 ? 1 - (x / (span / 4)) ** 2 : 1 - ((Math.abs(x) - span / 2) / (span / 4)) ** 2;
		pts.push(new THREE.Vector3(x, deckY + 6 + (Math.abs(x) < span / 4 ? 1 - u : 1 - u) * 72 * (Math.abs(x) < span / 4 ? 1 : 1), 0));
	}
	const lights = new THREE.Points(new THREE.BufferGeometry().setFromPoints(pts.concat(pts.map((p) => new THREE.Vector3(p.x, deckY + 3, 0)))), new THREE.PointsMaterial({ color: new THREE.Color(3, 2.6, 1.8), size: 3.2, sizeAttenuation: true }));
	bridge.add(lights);
	const cable = new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), new THREE.LineBasicMaterial({ color: "#3a3f55" }));
	bridge.add(cable);
	bridge.position.set(-700, 0, -520);
	bridge.rotation.y = -0.55;
	g.add(bridge);
	return g;
}

// ---------------------------------------------------------------- props stand-ins (placement per SPEC §3/§4)
export function buildPropsStandin() {
	const g = new THREE.Group();
	g.name = "props";
	const copper = M({ color: "#c46a3c", roughness: 0.28, metalness: 1 });
	const lathe = (pts, mat, pos, name) => add(g, new THREE.LatheGeometry(pts.map(([x, y]) => new THREE.Vector2(x, y)), 48), mat, pos, name);
	// copper pot on the front-left burner
	lathe([[0, 0], [0.085, 0], [0.09, 0.005], [0.09, 0.1], [0.095, 0.105], [0.09, 0.106], [0.085, 0.1], [0.085, 0.006], [0, 0.006]], copper, [0.93, 0.956, -0.17], "copper_pot");
	const soup = add(g, new THREE.CircleGeometry(0.085, 40), P({ color: "#b5521f", roughness: 0.15, clearcoat: 1 }), [0.93, 1.04, -0.17], "LIQUID_soup", [-Math.PI / 2, 0, 0]);
	// orange enamel kettle on the back-right burner
	lathe([[0, 0], [0.08, 0], [0.095, 0.04], [0.09, 0.11], [0.05, 0.16], [0.02, 0.17], [0.0, 0.17]], P({ color: "#e0561f", roughness: 0.25, clearcoat: 1 }), [1.32, 0.956, -0.47], "kettle");
	// wooden crate (chef's stand) — chef stands on it... it straddles the pot side
	const crateW = M({ color: "#b88d5a", roughness: 0.7 });
	const crate = add(g, rbox(0.09, 0.06, 0.07, 0.004), crateW, [0.79, 0.95, -0.12], "stand_chef");
	empty(crate, "socket_stand_top", [0, 0.03, 0]);
	// cutting board + zucchini
	add(g, rbox(0.34, 0.02, 0.22, 0.008), M({ color: "#d1a774", roughness: 0.55 }), [-0.35, 0.93, -0.3], "cutting_board");
	add(g, new THREE.CapsuleGeometry(0.018, 0.16, 8, 16), P({ color: "#2f5a1f", roughness: 0.35, clearcoat: 0.6 }), [-0.31, 0.958, -0.32], "zucchini", [0, 0.3, Math.PI / 2]);
	// cheese wedge carried by the porters
	add(g, new THREE.CylinderGeometry(0.06, 0.06, 0.045, 3, 1, false, 0, Math.PI / 2.2), M({ color: "#f0c048", roughness: 0.5 }), [-0.75, 0.99, -0.5], "cheese");
	// pantry jars at the back
	for (let i = 0; i < 3; i++) add(g, new THREE.CylinderGeometry(0.05, 0.05, 0.16 + i * 0.03, 32), P({ color: "#ffffff", roughness: 0.05, transmission: 0.9, thickness: 0.02, ior: 1.5 }), [-1.05 + i * 0.12, 0.92 + 0.08 + i * 0.015, -0.56], "GLASS_jar");
	// matchbox (reader's stand)
	const mb = add(g, rbox(0.05, 0.016, 0.035, 0.002), M({ color: "#b8322a", roughness: 0.6 }), [0.6, 0.928, -0.42], "stand_reader");
	empty(mb, "socket_stand_top", [0, 0.008, 0]);
	// basil pot on the sill
	lathe([[0, 0], [0.05, 0], [0.065, 0.1], [0.07, 0.1], [0, 0.1]], M({ color: "#b5603c", roughness: 0.8 }), [-0.82, 1.0, -0.72], "basil_pot");
	const leafM = M({ color: "#3f7a2a", roughness: 0.5, side: THREE.DoubleSide });
	const rr = rng(3);
	for (let i = 0; i < 26; i++) add(g, new THREE.SphereGeometry(0.022, 10, 6).scale(1, 0.25, 0.6), leafM, [-0.82 + (rr() - 0.5) * 0.12, 1.12 + rr() * 0.1, -0.72 + (rr() - 0.5) * 0.12], "basil_leaf", [rr() * 2, rr() * 6, rr() * 2]);
	return g;
}

// ---------------------------------------------------------------- rat stand-in
const RAT_LOOKS = {
	chef: { fur: "#7d8590", scale: 1.0, slim: 0.85 },
	chopper: { fur: "#8a5a36", scale: 0.95, slim: 1.15 },
	porter_a: { fur: "#3b3c40", scale: 1.02, slim: 0.85 },
	porter_b: { fur: "#c6a477", scale: 0.92, slim: 1.25 },
	herb: { fur: "#a9abb0", scale: 0.8, slim: 0.95 },
	reader: { fur: "#4a3426", scale: 0.98, slim: 1.1 },
};
export function buildRatStandin(id) {
	const look = RAT_LOOKS[id] || RAT_LOOKS.chef;
	const g = new THREE.Group();
	g.name = `rat_${id}`;
	const fur = M({ color: look.fur, roughness: 0.85 });
	const pink = P({ color: "#e8a3a0", roughness: 0.5, sheen: 1, sheenColor: new THREE.Color("#ffc0b0") });
	const H = 0.17 * look.scale;
	const body = add(g, new THREE.SphereGeometry(1, 32, 24), fur, [0, H * 0.33, 0], "body");
	body.scale.set(0.045 * look.slim, 0.06, 0.04 * look.slim);
	const head = add(g, new THREE.SphereGeometry(1, 32, 24), fur, [0, H * 0.72, 0.01], "head");
	head.scale.set(0.038, 0.034, 0.04);
	const snout = add(g, new THREE.ConeGeometry(0.022, 0.06, 24), fur, [0, H * 0.7, 0.055], "snout", [Math.PI / 2, 0, 0]);
	add(g, new THREE.SphereGeometry(0.008, 16, 12), pink, [0, H * 0.7, 0.087], "nose");
	for (const s of [-1, 1]) {
		const ear = add(g, new THREE.CircleGeometry(0.022, 24), pink, [s * 0.03, H * 0.86, 0.0], "ear", [0, s * 0.4, 0]);
		ear.material = pink.clone(); ear.material.side = THREE.DoubleSide;
		add(g, new THREE.SphereGeometry(0.008, 16, 12), P({ color: "#1a0f0a", roughness: 0.05, clearcoat: 1 }), [s * 0.019, H * 0.76, 0.038], "eye");
		add(g, new THREE.CapsuleGeometry(0.006, 0.03, 4, 8), pink, [s * 0.04, H * 0.42, 0.03], "arm", [0.8, 0, s * 0.4]);
		add(g, new THREE.CapsuleGeometry(0.008, 0.035, 4, 8), pink, [s * 0.02, 0.006, 0.02], "foot", [Math.PI / 2, 0, 0]);
	}
	const curve = new THREE.CatmullRomCurve3([new THREE.Vector3(0, 0.03, -0.035), new THREE.Vector3(0, 0.01, -0.08), new THREE.Vector3(0.03, 0.004, -0.14), new THREE.Vector3(0.08, 0.004, -0.17)]);
	add(g, new THREE.TubeGeometry(curve, 32, 0.004, 8), pink, [0, 0, 0], "tail");
	g.userData.standin = true;
	return g;
}

// Stations (SPEC §4); y is the support surface.
export const STATIONS = {
	chef: { pos: [0.79, 0.98, -0.12], rotY: 0.6 },
	chopper: { pos: [-0.38, 0.94, -0.16], rotY: 0.1 },
	porter_a: { pos: [-0.82, 0.92, -0.48], rotY: 1.4 },
	porter_b: { pos: [-0.68, 0.92, -0.5], rotY: 1.4 },
	herb: { pos: [-0.72, 1.0, -0.7], rotY: 0.4 },
	reader: { pos: [0.6, 0.936, -0.42], rotY: -0.5 },
};
