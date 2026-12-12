// Sky radiance, haze colour and haze amount, shared by every skyline shader (owner: skyline water/sky unit).
// GLSL functions only; injected into COMMON by skyline.js. Available there: uTime, WATER_Y, SUN_AZ, h11/h21/h31, vnoise,
// and three's cameraPosition (vertex and fragment).
//
// The moment: Wed 18 Nov, 19:40, steady light rain. No sun, no stars, no blue hour. A low, lumpy cloud deck (base ~230-360 m
// above the river) lit orange-grey from below by sodium and LED street light; the air between us and Manhattan is full of
// rain and mist, so contrast falls off with distance and tower tops dissolve into the lit deck.
//
// API (all linear radiance, before exposure):
//   vec3  skyColor(vec3 d)                 mean sky radiance looking along unit d (the smooth part of the cloud deck)
//   vec3  hazeColor(vec3 d)                in-scattered colour of the rain/mist/cloud along d (what things fade to)
//   float hazeAmount(float dist, float y)  0..1 veil for a point at true distance dist and world height y, integrated
//                                          along the ray from the camera: rain extinction + low river mist + cloud deck
//   float hazeAmount(vec3 wp)              same, for a world point, with the lumpy drifting cloud base (preferred)
//   float haloAmount(float dist, float y)  0..1 share of a point light's energy that rain/mist scatter into a halo
//   float haloProfile(float rPx, float pxScale)  halo shape: angular, normalized so a halo of amount a around a light
//                                          of core energy E (px^2 * radiance) is E * a * haloProfile(r, uPxScale)
//   HALO_ANGLE                              e-folding angular radius of the rain halo (radians)
//   vec3  rainBackdrop(vec3 d)             approximate radiance of the scene behind a raindrop seen along d (city band
//                                          + sky); used by skyline_rainfall.js for forward-scattered light on drops
export const CLOUD_BASE = 230; // metres above WATER_Y where the deck starts to thicken
export const CLOUD_FULL = 360; // fully inside the deck
export const ATMO = /* glsl */ `
#define CLOUD_B0 (WATER_Y + ${CLOUD_BASE.toFixed(1)})
#define CLOUD_B1 (WATER_Y + ${CLOUD_FULL.toFixed(1)})
#define HALO_ANGLE 0.0065
const vec3 GLOW_SODIUM = vec3(1.0, 0.50, 0.20);
const vec3 GLOW_LED = vec3(0.80, 0.78, 0.76);
// colour of city light scattered by wet air and cloud: mostly sodium-orange, desaturated by LED white
const vec3 GLOW = vec3(1.0, 0.70, 0.50);

// azimuth weight: Manhattan fills the view (world -Z is NW); Brooklyn behind is lit but dimmer
float cityAz(vec3 d) {
	float az = atan(d.x, -d.z);
	return 0.55 + 0.45 * exp(-az * az / (2.0 * 1.0 * 1.0)) + 0.12 * exp(-pow((az - 0.6) / 0.35, 2.0)); // + Midtown to the right
}

vec3 skyColor(vec3 d) {
	float el = d.y;
	float ca = cityAz(d);
	float e = max(el, 0.0);
	// underside of the deck: brightest low over the city (we see the deck above Manhattan, lit by it), darker overhead
	vec3 hor = GLOW * 0.13 * ca;
	vec3 mid = GLOW * 0.034 * (0.75 + 0.25 * ca) + vec3(0.004, 0.004, 0.005);
	vec3 zen = GLOW * 0.006 + vec3(0.003, 0.003, 0.0042);
	vec3 c = mix(hor, mid, smoothstep(0.0, 0.25, e));
	c = mix(c, zen, smoothstep(0.12, 0.9, e));
	// luminous mist band right on the horizon, where the line of sight runs through the most lit wet air
	c += GLOW * 0.065 * ca * exp(-e / 0.035);
	// extra glow of the deck right above the Lower Manhattan core (the densest light under it), slowly breathing
	float az = atan(d.x, -d.z);
	float core = exp(-pow((az + 0.15) / 0.38, 2.0)) * exp(-pow((e - 0.07) / 0.09, 2.0));
	c += GLOW * 0.045 * core * (0.85 + 0.3 * vnoise(vec2(az * 3.0 + uTime * 0.01, 2.0)));
	if (el < 0.0) c = mix(c, hor * 0.6, smoothstep(0.0, -0.08, el));
	return c;
}

// --- the cloud deck's lumpy underside, shared by the sky dome and hazeColor so towers dissolve into the same texture
float atmoFbm(vec2 p) {
	float a = 0.5, s = 0.0;
	for (int i = 0; i < 4; i++) { s += a * vnoise(p); p = p * 2.03 + vec2(1.7, 9.2); a *= 0.5; }
	return s;
}
vec2 deckWind() { return vec2(4.2, 1.6) * uTime; }     // ~4.5 m/s drift toward +x (right)
// where the view ray d meets the deck base (world xz) and how far that is
vec2 deckHit(vec3 d, out float dist) {
	float cy = WATER_Y + abs(cameraPosition.y - WATER_Y);
	float h = max(CLOUD_B0 + 40.0 - cy, 30.0);
	dist = h / max(d.y, 0.012);
	return cameraPosition.xz + d.xz * dist;
}
// brightness multiplier of the deck along d (mean ~1), already faded toward 1 with distance
float deckLump(vec3 d, out float n, out vec2 w) {
	float dist;
	vec2 p = deckHit(d, dist);
	vec2 cp = (p - deckWind()) / 900.0;
	w = vec2(atmoFbm(cp * 0.7 + 3.1), atmoFbm(cp * 0.7 - 7.3));
	n = atmoFbm(cp + w * 1.3);
	float mid = atmoFbm((p - deckWind() * 1.15) / 330.0 + w * 0.8 + 4.7);
	float lump = smoothstep(0.30, 0.70, n * 0.6 + mid * 0.4);
	float b = mix(0.62, 1.25, lump);
	// thin, higher breaks catch less city light: darker, with soft edges
	b *= 1.0 - 0.28 * smoothstep(0.42, 0.22, n) * smoothstep(0.08, 0.35, d.y);
	return mix(1.0, b, exp(-dist / 4500.0));
}
vec3 hazeColor(vec3 d) {
	vec3 dd = normalize(vec3(d.x, max(d.y, 0.0), d.z));
	vec3 c = skyColor(dd) * 0.98;
	if (d.y > 0.01) { float n; vec2 w; c *= mix(1.0, deckLump(dd, n, w), smoothstep(0.01, 0.06, d.y)); }
	// looking down (the river, the far bank's foot): the veil there is darker, lit mostly from the side
	c *= mix(1.0, 0.55, smoothstep(0.0, -0.06, d.y));
	// the low veil in front of the city is thinner than the luminous horizon behind it: keep the far bank's blacks
	// lifted to a dim warm grey, not to the brightness of the horizon glow (matches the deck again above ~6 deg)
	c *= mix(0.62, 1.0, smoothstep(0.02, 0.11, d.y));
	return c;
}

// antiderivative of the cloud density ramp clamp((h - b0) / (b1 - b0), 0, 1)
float cloudG(float h, float b0, float b1) {
	float w = b1 - b0;
	if (h <= b0) return 0.0;
	if (h <= b1) return (h - b0) * (h - b0) / (2.0 * w);
	return 0.5 * w + (h - b1);
}
// optical depth along the ray camera -> (dist, y)
float hazeTau(float dist, float y, float b0, float b1) {
	float cy = WATER_Y + abs(cameraPosition.y - WATER_Y);   // the mirrored reflection camera sees the same air
	float dy = y - cy;
	// rain + general wet air (visibility a few km): the main contrast eater
	float sAir = 1.0 / 2500.0;
	// low mist over the river, thinning with height
	const float H = 45.0;
	float mist;
	if (abs(dy) > 1.0) mist = H * (exp(-(cy - WATER_Y) / H) - exp(-(y - WATER_Y) / H)) / dy;
	else mist = exp(-(y - WATER_Y) / H);
	float sMist = 1.0 / 3000.0;
	// cloud deck
	float cl;
	if (abs(dy) > 1.0) cl = (cloudG(y, b0, b1) - cloudG(cy, b0, b1)) / dy;
	else cl = clamp((y - b0) / (b1 - b0), 0.0, 1.0);
	float sCloud = 1.0 / 28.0;
	// the nearest ~80 m is almost clear (drops are resolved as streaks there, see skyline_rainfall.js)
	float d = max(dist - 80.0, 0.0);
	return d * (sAir + sMist * mist) + dist * sCloud * max(cl, 0.0);
}
float hazeAmount(float dist, float y) { return 1.0 - exp(-hazeTau(dist, y, CLOUD_B0, CLOUD_B1)); }
float cloudBaseLump(vec2 xz) {
	vec2 p = xz / 520.0 + vec2(uTime * 0.0055, uTime * 0.0021);
	return (vnoise(p) - 0.5) * 70.0 + (vnoise(p * 2.7 + 5.1) - 0.5) * 30.0;
}
float hazeAmount(vec3 wp) {
	float off = cloudBaseLump(wp.xz);
	return 1.0 - exp(-hazeTau(length(wp - cameraPosition), wp.y, CLOUD_B0 + off, CLOUD_B1 + off));
}
float haloAmount(float dist, float y) {
	// forward-scattering share of the optical depth, saturating: distant lights become soft blobs
	// scattered once into the halo, then itself extinguished: a light deep inside the deck shows no orb at all, just
	// a faint lift of the cloud around it
	float tau = hazeTau(dist, y, CLOUD_B0, CLOUD_B1);
	return clamp(0.10 + 0.9 * (1.0 - exp(-tau * 1.3)), 0.0, 0.92) * exp(-0.45 * max(tau - 1.0, 0.0));
}
float haloProfile(float rPx, float pxScale) {
	float R = HALO_ANGLE * pxScale;            // e-folding radius in px
	float x = rPx / R;
	// exponential halo, normalized over the plane: 1 / (2 pi R^2)
	return exp(-x) / (6.2831853 * R * R);
}
vec3 rainBackdrop(vec3 d) {
	float el = d.y;
	float az = atan(d.x, -d.z);
	// the lit city band across the river (roughly elevations -0.03..0.12 toward Manhattan) and the near street level
	float band = smoothstep(-0.06, -0.01, el) * (1.0 - smoothstep(0.03, 0.16, el)) * smoothstep(1.45, 0.9, abs(az));
	float street = 0.0;
	// only the part brighter than the sky matters: a drop in front of plain sky shows nothing
	return skyColor(normalize(vec3(d.x, max(el, 0.0), d.z))) * 0.12 + GLOW * (band * 0.30 + street * 0.04);
}
`;
