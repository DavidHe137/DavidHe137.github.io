// Quality tiers (SPEC §7). Auto-detected, overridable with ?quality=high|medium|low.
export const TIERS = {
	high: { name: "high", maxDpr: 2, scale: 1, minScale: 0.6, shadowSize: 2048, shadowRadius: 5, ao: true, aoHalf: false, taa: true, dof: true, dofSamples: 80, bloomMips: 6, furShells: 32, shadowEvery: 1, contactShadows: true, volumetrics: true, anisotropy: 8 },
	medium: { name: "medium", maxDpr: 1.5, scale: 1, minScale: 0.55, shadowSize: 1024, shadowRadius: 4, ao: true, aoHalf: true, taa: true, dof: true, dofSamples: 36, bloomMips: 5, furShells: 16, shadowEvery: 2, contactShadows: true, volumetrics: true, anisotropy: 4 },
	low: { name: "low", maxDpr: 1, scale: 1, minScale: 0.5, shadowSize: 1024, shadowRadius: 3, ao: false, aoHalf: true, taa: true, dof: true, dofSamples: 16, bloomMips: 4, furShells: 8, shadowEvery: 3, contactShadows: false, volumetrics: false, anisotropy: 2 },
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
	return { ...TIERS[tier], forced: false, gpu };
}

function gpuName(renderer) {
	try {
		const gl = renderer.getContext();
		const ext = gl.getExtension("WEBGL_debug_renderer_info");
		return ext ? gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER);
	} catch { return "unknown"; }
}
