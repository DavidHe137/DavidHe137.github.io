// The target the room is drawn into: multisampled, resolved into a mipmapped texture. three can do that by itself, but
// in the way that costs a phone the most. The GPU of a phone draws in small tiles on the chip, and whatever is not
// declared useless is written out to memory at the end of a pass, with all its samples. three also resolves the depth,
// which nobody reads, and discards nothing. Per pixel and frame that was 48 bytes out, 48 in, 12 more in and out for the
// resolve. Here the depth never leaves the chip, and the colour is 4 bytes instead of 8 where the device can do that
// (R11F_G11F_B10F: the same range as half floats, no alpha, which nothing here reads): 16 out, 16 in, 4 out.
import * as THREE from "three";

const MIPS = 5; // the coarsest level anything reads (the bloom)

// a packed float target needs an extension, and that many samples of it
function packed(gl, samples) {
	if (!gl.getExtension("EXT_color_buffer_float")) return false;
	const n = gl.getInternalformatParameter(gl.RENDERBUFFER, gl.R11F_G11F_B10F, gl.SAMPLES);
	return !!n?.length && n[0] >= samples;
}

// Said to work is not the same as works: once, at the start, a small target of this kind goes the whole way (cleared, resolved,
// its smaller copies made), and what comes out in one of those copies is read back. A wrong answer and half floats are used.
let works = null;
function proven(renderer, samples) {
	if (works !== null) return works;
	works = false; const gl = renderer.getContext(), st = renderer.state, was = renderer.getRenderTarget(); let t = null, fb = null;
	try {
		while (gl.getError()) if (gl.isContextLost()) return false;
		t = Object.create(SceneTarget.prototype); Object.assign(t, { renderer, width: 16, height: 16, samples }); if (!t._make(true)) return false;
		st.bindFramebuffer(gl.FRAMEBUFFER, t.many); gl.disable(gl.SCISSOR_TEST); gl.colorMask(true, true, true, true); gl.clearBufferfv(gl.COLOR, 0, [0.25, 2, 6, 1]);
		t.finish();
		fb = gl.createFramebuffer(); st.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t.tex, 2);
		const px = new Float32Array(4); gl.readPixels(1, 1, 1, 1, gl.RGBA, gl.FLOAT, px);
		works = !gl.getError() && [0.25, 2, 6].every((v, i) => Math.abs(px[i] - v) < v * 0.05);
	} catch (e) { console.warn("[engine] packed scene target", e); } finally {
		if (fb) gl.deleteFramebuffer(fb); try { t?.dispose(); } catch {} st.bindFramebuffer(gl.FRAMEBUFFER, null); renderer.resetState(); renderer.setRenderTarget(was);
	}
	return works;
}

export class SceneTarget {
	constructor(renderer, width, height, samples = 4, format = "") {
		const gl = renderer.getContext();
		this.renderer = renderer; this.width = width; this.height = height;
		this.samples = Math.min(samples, gl.getParameter(gl.MAX_SAMPLES));
		if (format === "half" || !packed(gl, this.samples) || !proven(renderer, this.samples) || !this._make(true)) this._make(false);
	}
	_make(pack) {
		const { renderer, width: w, height: h } = this, gl = renderer.getContext();
		const rt = (this.rt = new THREE.WebGLRenderTarget(w, h, { type: pack ? THREE.UnsignedInt101111Type : THREE.HalfFloatType, format: pack ? THREE.RGBFormat : THREE.RGBAFormat, depthBuffer: false, generateMipmaps: false, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter }));
		renderer.initRenderTarget(rt); // (three makes the texture and its plain framebuffer, and goes on to clean them up)
		const P = renderer.properties.get(rt), tex = (this.tex = renderer.properties.get(rt.texture).__webglTexture), st = renderer.state;
		this.one = P.__webglFramebuffer;
		st.bindTexture(gl.TEXTURE_2D, tex); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAX_LEVEL, MIPS); st.unbindTexture();
		this.many = gl.createFramebuffer();
		const store = (format, at) => { const b = gl.createRenderbuffer(); gl.bindRenderbuffer(gl.RENDERBUFFER, b); gl.renderbufferStorageMultisample(gl.RENDERBUFFER, this.samples, format, w, h); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, at, gl.RENDERBUFFER, b); return b; };
		st.bindFramebuffer(gl.FRAMEBUFFER, this.many);
		this.buffers = [store(pack ? gl.R11F_G11F_B10F : gl.RGBA16F, gl.COLOR_ATTACHMENT0), store(gl.DEPTH_COMPONENT24, gl.DEPTH_ATTACHMENT)];
		gl.bindRenderbuffer(gl.RENDERBUFFER, null);
		const ok = gl.checkFramebufferStatus(gl.FRAMEBUFFER) === gl.FRAMEBUFFER_COMPLETE;
		st.bindFramebuffer(gl.FRAMEBUFFER, null);
		renderer.setRenderTargetFramebuffer(rt, this.many); // three draws into the samples
		this.packed = pack;
		if (!ok) this.dispose();
		return ok;
	}
	// after the last draw, while the pass is still open
	finish() {
		const { renderer, width: w, height: h } = this, gl = renderer.getContext(), st = renderer.state;
		st.bindFramebuffer(gl.FRAMEBUFFER, this.many);
		gl.invalidateFramebuffer(gl.FRAMEBUFFER, [gl.DEPTH_ATTACHMENT]);
		st.bindFramebuffer(gl.DRAW_FRAMEBUFFER, this.one);
		gl.invalidateFramebuffer(gl.DRAW_FRAMEBUFFER, [gl.COLOR_ATTACHMENT0]); // (all of it is about to be written)
		st.bindFramebuffer(gl.READ_FRAMEBUFFER, this.many);
		gl.blitFramebuffer(0, 0, w, h, 0, 0, w, h, gl.COLOR_BUFFER_BIT, gl.NEAREST);
		gl.invalidateFramebuffer(gl.READ_FRAMEBUFFER, [gl.COLOR_ATTACHMENT0]);
		st.bindFramebuffer(gl.READ_FRAMEBUFFER, null); st.bindFramebuffer(gl.DRAW_FRAMEBUFFER, null);
		st.bindTexture(gl.TEXTURE_2D, this.tex); gl.generateMipmap(gl.TEXTURE_2D); st.unbindTexture();
	}
	dispose() {
		const { renderer, rt } = this, gl = renderer.getContext(), P = renderer.properties.get(rt);
		if (P.__webglFramebuffer === this.many) { gl.deleteFramebuffer(this.many); for (const b of this.buffers) gl.deleteRenderbuffer(b); P.__webglFramebuffer = this.one; }
		rt.dispose();
	}
}

// what the current target holds of this is not needed after this pass: do not write it to memory
export function discard(renderer, ...what) {
	const gl = renderer.getContext();
	gl.invalidateFramebuffer(gl.FRAMEBUFFER, what.map((k) => (k === "depth" ? gl.DEPTH_ATTACHMENT : gl.COLOR_ATTACHMENT0)));
}
