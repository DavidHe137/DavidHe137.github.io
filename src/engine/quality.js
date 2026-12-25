// Quality tiers (SPEC §7). Auto-detected, overridable with ?quality=high|medium|low.
// Perf knobs (engine perf unit, see docs/agent-notes/engine-perf.md):
//   ratLodPx [hero, mid]  rat screen height (px) at/above which it gets LOD 0 / 1 (else 2 = far)
//   ratMaxLod             finest LOD allowed as "2 - index": 2 = hero allowed, 1 = mid at best
//   ratShadowPx           on-screen rats smaller than this stop casting shadows
//   furBudget             fur-shell triangles per frame (fur look only)
//   shadowEvery           re-render shadow maps every N frames
//   maxDpr / aoFullMaxPx  high caps DPR at 1.5 (TAA + sharpen make 2x a waste: 6.4 MP vs 3.6 MP on a 1600x1000 retina
//                         laptop) and drops GTAO to half res above 2.4 MP internal
//   texMax                assets.js capTextures: runtime cap (px) on glb image textures, 0 = off (low: 1024, ~4x less VRAM)
//   skyScale              §23b: the far city (skyScene) renders at this fraction of the internal res, upsampled behind the glass
//   skyEvery              re-render the far city every N frames (sooner if the camera turned >= 0.5 sky px)
//   filmLook              §23b: false drops chromatic aberration, grain and sharpen (medium/low); medium also loses volumetrics
//   batchCollapse         assets.js batchStatic: textured static props under this radius (m) become flat-colour batch members.
//                         OFF everywhere: even at 0.08 m it blanks jar/wine labels and book spines (tested 0.3 and 0.08).
// 2026-12-13 (user: "super laggy, reduce the image effects"): high lost the lamp-beam raymarch (volumetrics),
// full-res GTAO (half-res now; the kitchen's AO is baked into the lightmaps anyway), film look (CA/grain/sharpen),
// DPR 1.5 -> 1.25, DoF 80 -> 32 taps, bloom 6 -> 5 mips, shadows every 2nd frame. Medium lost GTAO entirely.
// Previous values: git show 9806703:src/engine/quality.js
// 2026-12-16 (render perf): high anisotropy 8 -> 4 -> 2 (SwiftShader: -20..30 ms/frame in the scene pass; each step's
// look diff is <= 0.1% of pixels over 4/255 at every bookmark, docs/shots/render/). MSAA stays 4x: an emulated 2x
// (jittered 2-sample supersampling) shows visible 2-level steps on the window mullions and lamp rims.
export const TIERS = {
	high: { name: "high", maxDpr: 1.25, aoFullMaxPx: 0, scale: 1, minScale: 0.6, shadowSize: 2048, shadowRadius: 5, ao: true, aoHalf: true, taa: true, dof: true, dofSamples: 32, bloomMips: 5, furShells: 32, shadowEvery: 2, contactShadows: true, volumetrics: false, anisotropy: 2, ratLodPx: [110, 40], ratMaxLod: 2, ratShadowPx: 8, furBudget: 3.0e6, batchCollapse: 0, texMax: 0, skyScale: 0.5, skyEvery: 2, filmLook: false },
	medium: { name: "medium", maxDpr: 1.25, aoFullMaxPx: 0, scale: 1, minScale: 0.55, shadowSize: 1024, shadowRadius: 4, ao: false, aoHalf: true, taa: true, dof: true, dofSamples: 20, bloomMips: 4, furShells: 16, shadowEvery: 2, contactShadows: true, volumetrics: false, anisotropy: 4, ratLodPx: [140, 50], ratMaxLod: 2, ratShadowPx: 12, furBudget: 1.4e6, batchCollapse: 0, texMax: 0, skyScale: 0.5, skyEvery: 3, filmLook: false },
	low: { name: "low", maxDpr: 1, scale: 1, minScale: 0.5, shadowSize: 1024, shadowRadius: 3, ao: false, aoHalf: true, taa: true, dof: true, dofSamples: 16, bloomMips: 3, furShells: 8, shadowEvery: 3, contactShadows: false, volumetrics: false, anisotropy: 2, ratLodPx: [9999, 60], ratMaxLod: 1, ratShadowPx: 18, furBudget: 0.6e6, batchCollapse: 0, texMax: 1024, skyScale: 0.5, skyEvery: 3, filmLook: false },
};

export function detectQuality(renderer, params) {
	const forced = params.get("quality");
	if (forced && TIERS[forced]) return { ...TIERS[forced], forced: true, gpu: gpuName(renderer) };
	const gpu = gpuName(renderer);
	const mobile = matchMedia("(pointer: coarse)").matches || /Android|iPhone|iPad|Mobile/i.test(navigator.userAgent);
	const small = Math.min(screen.width, screen.height) < 700;
	let tier = "high";
	if (mobile || small) tier = "low";
	else if (/SwiftShader|llvmpipe|Software|Microsoft Basic/i.test(gpu)) tier = "low";
	else if (/Intel|UHD|Iris|Mali|Adreno|PowerVR/i.test(gpu) && !/Arc/i.test(gpu)) tier = "medium";
	const q = { ...TIERS[tier], forced: false, gpu };
	// phones and tablets: 1 px per point was a third of a phone's sharpness, a cap from before the lean renderer. A phone at
	// 1.75 is 0.8 MP, a third of a laptop's frame. Too slow = the dynamic resolution (dynres.js) steps down, but
	// not below a pixel per point: 0.35, as this was, is 0.6, and that is blocks, not a picture.
	if (mobile && !/SwiftShader|llvmpipe|Software/i.test(gpu)) { q.maxDpr = small ? 1.75 : 1.25; q.minScale = small ? 0.55 : 0.5; }
	return q;
}

function gpuName(renderer) {
	try {
		const gl = renderer.getContext();
		const ext = gl.getExtension("WEBGL_debug_renderer_info");
		return ext ? gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER);
	} catch { return "unknown"; }
}
