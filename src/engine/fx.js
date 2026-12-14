// Cooking FX bridge. The effects themselves (steam, splashes, tap stream, greens) are owned by the PROPS track as
// src/world/fx.js -> install(root, ctx) -> { update(dt, t), dispose() }, driven by director.onEvent / eventsBetween.
// This bridge installs it when present and does nothing when absent (§21 degrade gracefully).
//   setupFX(env) -> { update(dt, t), dispose() } | null
// It also installs the §12 night-glass reflection (lighting.js) until main.js calls installWindowReflection itself.
// (A deterministic reference implementation of the FX lived here at commit b48f159; props may reuse it.)
import { installWindowReflection, createLightingFX } from "./lighting.js";

export async function setupFX(env) {
	const { ctx, scene, tryImport } = env;
	if (env.params?.get("winrefl") !== "0" && !ctx.windowReflection && !ctx.lean) { // (lean: no reflection overlay)
		try { ctx.windowReflection = await installWindowReflection(scene); } catch (e) { console.warn("[fx] window reflection failed", e); }
	}
	// cool window rim on the rats + candle/burner flicker (lighting.js); rides on env.updaters
	if (env.params?.get("rim") !== "0") try { const lf = createLightingFX(scene, ctx.camera, { rim: env.lightingData?.rim }); env.updaters.push(lf); ctx.lightingFX = lf; } catch (e) { console.warn("[fx] lighting fx failed", e); }
	if (env.params?.get("fx") === "0") return null;
	const mod = await tryImport("/src/world/fx.js");
	const fn = mod?.install || mod?.applyMaterials;
	if (!fn) return null;
	try {
		const h = await fn(scene, { ...ctx, t: env.time?.t ?? 0 });
		return h?.update ? h : null;
	} catch (e) { console.error("[engine] props fx failed", e); return null; }
}
