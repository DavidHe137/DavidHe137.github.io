// backdrop_shim.js: stands in for /src/world/skyline.js so the REAL kitchen page shows the layered backdrop without editing src/
// (tools/skyline/backdrop_shots.mjs routes the page's request for /src/world/skyline.js here with Playwright's page.route).
// Same surface as skyline.js's createSkyline(): { object, update(t), setExposure, setWeather, uniforms, weather, dispose }.
import * as THREE from "three";
import { createBackdrop } from "/tools/skyline/backdrop_ref.js";

export const WATER_Y = -16.14;

export async function createSkyline({ exposure = 1, weatherUrl = "/content/scene/skyline_weather.json" } = {}) {
	const json = await (await fetch("/assets/backdrop/backdrop.json")).json();
	const bd = createBackdrop({ json, THREE, baseUrl: "/assets/backdrop/", exposure });
	await bd.ready;
	let weather = {};
	try { weather = (await (await fetch(weatherUrl)).json()).weather; } catch {}
	console.info("[backdrop] layered backdrop in place of the 3D skyline", json.total_bytes, "bytes");
	return { ...bd, weather, setWeather() {}, update: (t) => bd.update(t) };
}

export async function install(root, ctx) {
	const sky = await createSkyline({});
	ctx.scene.add(sky.object);
	return { update: (dt, t) => sky.update(t), dispose: () => { sky.object.removeFromParent(); sky.dispose(); }, skyline: sky };
}
