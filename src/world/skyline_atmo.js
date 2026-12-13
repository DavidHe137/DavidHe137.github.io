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
//   vec3  haloTint(vec3 lc, float dist, float y)  halo colour: lamp colour -> cloud colour deep in the deck
//   float haloSpread(float dist, float y)  halo width multiplier 1..2.5 (grows inside the cloud deck); use with
//   float haloProfile(float rPx, float pxScale, float spread)  and a sprite size of HALO_ANGLE*pxScale*16*spread
//   vec3  skyAmbient(vec3 n)               cool (overcast) + warm (city) ambient irradiance for a normal n
//   vec3  rainBackdrop(vec3 d)             approximate radiance of the scene behind a raindrop seen along d (city band
//                                          + sky); used by skyline_rainfall.js for forward-scattered light on drops
//
// WEATHER IS DATA (SPEC §21). Every knob is a uniform (uW*), declared here, so every skyline shader sees it. Defaults are the
// 18 Nov 19:40 steady-light-rain night. Feed them from content/scene/skyline_weather.json:
//   Object.assign(uniforms, weatherUniforms(THREE, json.weather));   // once, when building the shared uniforms
//   applyWeather(uniforms, json.weather);                             // any time later (hot-swap a preset)
// JSON fields (all optional; see WEATHER_DEFAULTS and WEATHER_PRESETS):
//   rain        uWRain   0 dry .. 1 steady light rain .. 3 downpour: streak count/brightness, water roughness, extra extinction
//   cloudBase   uWCloud.x  m above the river where the deck starts;  cloudFull uWCloud.y  m where it is opaque
//   cover       uWCover  0 clear .. 1 unbroken deck (lumpy texture, height fog)
//   glow        uWGlow   linear rgb of the light-pollution glow (sodium/LED mix);  skyLevel uWSky  its brightness scale
//   visibility  uWVis    m, meteorological visibility near the ground (extinction = 3.9 / vis)
//   mist        uWMist   m, e-folding visibility of the extra low mist over the river (0 = none)
//   halo        uWHalo   gain on light halos
//   blueHour    uWBlue   0 night .. 1 the clear blue-hour sky (the earlier look), mixed
//   wind        uWWind   m/s (x, z) at street level: rain slant, cloud drift (x4 aloft)
export const WEATHER_DEFAULTS = {
	rain: 1.0, cloudBase: 270, cloudFull: 400, cover: 1.0, glow: [1.0, 0.56, 0.42], skyLevel: 1.0,
	visibility: 12000, mist: 4500, halo: 1.4, blueHour: 0.0, wind: [1.6, 0.5],
};
export const WEATHER_PRESETS = {
	"rain-night": {},
	"heavy-rain": { rain: 2.5, cloudBase: 150, cloudFull: 260, visibility: 4000, mist: 1500, halo: 1.4, wind: [3.5, 1.0] },
	"drizzle-fog": { rain: 0.35, cloudBase: 120, cloudFull: 220, visibility: 3500, mist: 900, halo: 1.6 },
	"dry-overcast": { rain: 0.0, cloudBase: 450, cloudFull: 650, visibility: 16000, mist: 6000, halo: 0.6 },
	"blue-hour": { rain: 0.0, cover: 0.0, cloudBase: 1800, cloudFull: 2400, visibility: 16000, mist: 6000, halo: 0.4, blueHour: 1.0, skyLevel: 1.0 },
};
const W_MAP = { rain: "uWRain", cover: "uWCover", skyLevel: "uWSky", visibility: "uWVis", mist: "uWMist", halo: "uWHalo", blueHour: "uWBlue" };
/** resolve {preset?, ...overrides} against the defaults */
export function resolveWeather(w = {}) {
	return { ...WEATHER_DEFAULTS, ...(WEATHER_PRESETS[w.preset] || {}), ...w };
}
/** uniform objects for the shared skyline uniforms (merge them in before the materials are built) */
export function weatherUniforms(THREE, w = {}) {
	const u = {
		uWSet: { value: 1 }, uWRain: { value: 0 }, uWCover: { value: 0 }, uWSky: { value: 0 }, uWVis: { value: 0 }, uWMist: { value: 0 },
		uWHalo: { value: 0 }, uWBlue: { value: 0 }, uWCloud: { value: new THREE.Vector2() }, uWGlow: { value: new THREE.Vector3() },
		uWWind: { value: new THREE.Vector2() },
	};
	applyWeather(u, w);
	return u;
}
/** write a (partial) weather description into the uniforms; returns the resolved values */
export function applyWeather(uniforms, w = {}) {
	const r = resolveWeather(w);
	for (const [k, n] of Object.entries(W_MAP)) if (uniforms[n]) uniforms[n].value = r[k];
	uniforms.uWCloud?.value.set(r.cloudBase, Math.max(r.cloudFull, r.cloudBase + 1));
	uniforms.uWGlow?.value.set(...r.glow);
	uniforms.uWWind?.value.set(...r.wind);
	return r;
}
export const ATMO = /* glsl */ `
uniform float uWSet, uWRain, uWCover, uWSky, uWVis, uWMist, uWHalo, uWBlue;
uniform vec2 uWCloud, uWWind;
uniform vec3 uWGlow;
// uWSet is 1 once weatherUniforms() has been merged; until then (unset uniforms read 0) fall back to the defaults
#define W_ON (uWSet > 0.5)
#define W_RAIN (W_ON ? uWRain : ${WEATHER_DEFAULTS.rain.toFixed(3)})
#define W_COVER (W_ON ? uWCover : ${WEATHER_DEFAULTS.cover.toFixed(3)})
#define W_SKY (W_ON ? uWSky : ${WEATHER_DEFAULTS.skyLevel.toFixed(3)})
#define W_VIS (W_ON ? uWVis : ${WEATHER_DEFAULTS.visibility.toFixed(1)})
#define W_MIST (W_ON ? uWMist : ${WEATHER_DEFAULTS.mist.toFixed(1)})
#define W_HALO (W_ON ? uWHalo : ${WEATHER_DEFAULTS.halo.toFixed(3)})
#define W_BLUE (W_ON ? uWBlue : ${WEATHER_DEFAULTS.blueHour.toFixed(3)})
#define W_CLOUD (W_ON ? uWCloud : vec2(${WEATHER_DEFAULTS.cloudBase.toFixed(1)}, ${WEATHER_DEFAULTS.cloudFull.toFixed(1)}))
#define W_WIND (W_ON ? uWWind : vec2(${WEATHER_DEFAULTS.wind.map((x) => x.toFixed(3)).join(", ")}))
#define W_GLOW (W_ON ? uWGlow : vec3(${WEATHER_DEFAULTS.glow.map((x) => x.toFixed(3)).join(", ")}))
#define CLOUD_B0 (WATER_Y + W_CLOUD.x)
#define CLOUD_B1 (WATER_Y + W_CLOUD.y)
#define HALO_ANGLE 0.0065
// colour of city light scattered by wet air and cloud: mostly sodium-orange, desaturated by LED white
#define GLOW (W_GLOW * W_SKY)

// azimuth weight: Manhattan fills the view (world -Z is NW); Brooklyn behind is lit but dimmer
// azimuth weight of the city's warm underglow: concentrated over Lower Manhattan and the bridges (world -Z ~ NW),
// falling off to the sides and behind, where the deck is lit only by the cool ambient of the overcast
float cityAz(vec3 d) {
	float az = atan(d.x, -d.z);
	return exp(-az * az / (2.0 * 0.75 * 0.75)) + 0.35 * exp(-pow((az - 0.6) / 0.35, 2.0)); // + Midtown to the right
}
// cool, desaturated blue-grey of the overcast away from the city glow (sky shadows, zenith, the far deck)
const vec3 COOL = vec3(0.55, 0.88, 1.25);   // slightly cyan: the shadow side of the grade
vec3 nightSky(vec3 d) {
	float el = d.y;
	float ca = cityAz(d);
	float e = max(el, 0.0);
	float lum = dot(GLOW, vec3(0.3, 0.55, 0.15));
	// cool base: blue-grey, brighter toward the horizon, dark and cold overhead
	vec3 c = COOL * lum * mix(0.036, 0.011, smoothstep(0.0, 0.7, e));   // calm cool top, not a black void
	// warm underglow of the deck over the city: orange-pink low over Manhattan only
	c += GLOW * 0.20 * ca * exp(-e / 0.20) + GLOW * 0.10 * ca * exp(-e / 0.06);   // warm city glow on the deck, up to ~1/3 of the sky   // warm sodium band hugging the skyline
	// luminous mist band right on the horizon, where the line of sight runs through the most lit wet air
	c += GLOW * 0.06 * (0.25 + ca) * exp(-e / 0.035);
	// extra glow of the deck right above the Lower Manhattan core (the densest light under it), slowly breathing
	float az = atan(d.x, -d.z);
	float core = exp(-pow((az + 0.15) / 0.38, 2.0)) * exp(-pow((e - 0.07) / 0.09, 2.0));
	c += GLOW * 0.07 * core * (0.85 + 0.3 * vnoise(vec2(az * 3.0 + uTime * 0.01, 2.0)));
	if (el < 0.0) c = mix(c, (COOL * lum * 0.045 + GLOW * 0.16 * ca) * 0.6, smoothstep(0.0, -0.08, el));
	// the low veil in front of the city is thinner than the glow it sees, and cooler: the warm colour belongs to the
	// deck and the lamps; the wet air at the far bank is a dim blue-grey (keeps the far bank's blacks down)
	float lowv = 1.0 - smoothstep(0.015, 0.10, e);
	c = mix(c, vec3(dot(c, vec3(0.3, 0.55, 0.15))) * COOL, 0.8 * lowv);
	c *= mix(1.0, 0.68, lowv);   // a blue-grey waterline veil that separates the skyline from the water
	return c;
}
// cool+warm ambient irradiance from the overcast for a surface with normal n (for the near field / facades):
// cool blue-grey from above and the sides, warm from the city direction near the horizon
vec3 skyAmbient(vec3 n) {
	float up = clamp(n.y * 0.5 + 0.5, 0.0, 1.0);
	float lum = dot(GLOW, vec3(0.3, 0.55, 0.15));
	vec3 cool = COOL * lum * 0.022 * (0.35 + 0.65 * up);
	vec3 hn = normalize(vec3(n.x, 0.0, n.z) + vec3(0.0, 1e-3, 0.0));
	vec3 warm = GLOW * 0.05 * cityAz(hn) * clamp(1.0 - abs(n.y), 0.0, 1.0);
	return (cool + warm) * W_COVER + cool * (1.0 - W_COVER);
}

// Blue-hour preset (the earlier clear look), kept for WEATHER_PRESETS["blue-hour"]
vec3 blueHourSky(vec3 d) {
	float el = asin(clamp(d.y, -1., 1.));
	float az = atan(d.x, -d.z);
	float back = 0.55 + 0.45 * cos(az);
	vec3 zen = vec3(0.0015, 0.0055, 0.032);
	vec3 mid = vec3(0.004, 0.020, 0.105) * (0.75 + 0.25 * back);
	vec3 hor = vec3(0.022, 0.058, 0.165) * (0.6 + 0.4 * back);
	float e = max(el, 0.);
	vec3 c = mix(hor, mid, smoothstep(0.0, 0.25, e));
	c = mix(c, zen, smoothstep(0.2, 1.35, e));
	float da = az - SUN_AZ; da = atan(sin(da), cos(da));
	float glow = exp(-da * da / (2. * 0.75 * 0.75));
	c += vec3(0.36, 0.11, 0.022) * glow * exp(-e / 0.06);
	c += vec3(0.03, 0.06, 0.07) * exp(-pow((e - 0.13) / 0.06, 2.0)) * glow;
	c += vec3(0.040, 0.020, 0.018) * glow * exp(-e / 0.20);
	float fwd = exp(-pow(az / 0.85, 2.));
	c += vec3(0.075, 0.040, 0.018) * exp(-e / 0.025) * (0.35 + 0.65 * fwd);
	if (el < 0.) c = mix(c, hor * 0.5, smoothstep(0., -0.06, el));
	return c;
}
vec3 skyColor(vec3 d) {
	if (W_BLUE <= 0.0) return nightSky(d);
	if (W_BLUE >= 1.0) return blueHourSky(d);
	return mix(nightSky(d), blueHourSky(d), W_BLUE);
}

// --- the cloud deck's lumpy underside, shared by the sky dome and hazeColor so towers dissolve into the same texture
float atmoFbm(vec2 p) {
	float a = 0.5, s = 0.0;
	for (int i = 0; i < 4; i++) { s += a * vnoise(p); p = p * 2.03 + vec2(1.7, 9.2); a *= 0.5; }
	return s;
}
vec2 deckWind() { return W_WIND * 2.7 * uTime; }      // aloft: ~4.5 m/s drift toward +x (right) by default
// where the view ray d meets the deck base (world xz) and how far that is
vec2 deckHit(vec3 d, out float dist) {
	float cy = WATER_Y + abs(cameraPosition.y - WATER_Y);
	float h = max(CLOUD_B0 + 40.0 - cy, 30.0);
	// curved-dome projection (d.y + 0.1): a flat plane stretches lumps near the horizon into horizontal streaks
	dist = h / max(d.y, 0.012);
	return cameraPosition.xz + d.xz * (h / (max(d.y, 0.0) + 0.1));
}
float deckLightMap(vec2 q) {
	// q: metres from the camera on the deck plane. Lower Manhattan core ~1.3 km out, a little left; the two bridges
	// fan out to the right; the river right in front is dark.
	float core = exp(-dot(q - vec2(-450.0, -1400.0), q - vec2(-450.0, -1400.0)) / (900.0 * 900.0));
	float mid = exp(-dot(q - vec2(700.0, -2600.0), q - vec2(700.0, -2600.0)) / (1300.0 * 1300.0));
	float bridges = exp(-pow((q.x - 250.0 + q.y * -0.25) / 350.0, 2.0)) * smoothstep(-200.0, -900.0, q.y) * smoothstep(-2200.0, -1200.0, q.y);
	float river = exp(-pow((q.y + 600.0) / 300.0, 2.0));
	return 0.78 + 0.55 * core + 0.25 * mid + 0.22 * bridges - 0.14 * river;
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
	float b = mix(0.55, 1.32, lump);
	// thin, higher breaks catch less city light: darker, with soft edges
	b *= 1.0 - 0.22 * smoothstep(0.42, 0.22, n) * smoothstep(0.06, 0.3, d.y);
	// what lights the deck from below: brightest over the downtown core and along the bridges, dimmer over the
	// water and the dark Brooklyn blocks (positions relative to the camera, world -Z ~ 318 deg)
	b *= deckLightMap(p - cameraPosition.xz);
	// near the horizon the deck plane is seen so obliquely that lumps smear into horizontal streaks: fade them there
	return mix(1.0, b, max(exp(-dist / 3000.0), 0.55 * smoothstep(0.2, 0.6, d.y)) * smoothstep(0.03, 0.12, d.y) * W_COVER);   // soft masses overhead too
}
// distant rain curtains: faint vertical streak texture drifting down (scaled by the rain); shared by dome and haze
float rainCurtain(vec3 d) {
	// broad, slow luminance sheets only (a fine per-azimuth texture aliased into vertical pixel stripes)
	float az = atan(d.x, -d.z);
	float c = vnoise(vec2(az * 9.0 + uTime * 0.05, d.y * 1.5 + uTime * 0.25));
	return 1.0 + 0.05 * min(W_RAIN, 2.0) * (c - 0.5);
}
// the deck as seen along d (smooth sky * lumps * rain curtains): EXACTLY what the dome draws minus its fine detail, so
// anything fogged into it (tower tops) disappears without a seam
vec3 deckColor(vec3 d) {
	vec3 c = skyColor(d);
	if (d.y > 0.01) {
		float n; vec2 w; float lf = mix(1.0, deckLump(d, n, w), smoothstep(0.01, 0.06, d.y));
		c *= lf;
		// the lit undersides of the lumps pick up the city's warm light over Manhattan, fading upward
		c += GLOW * 0.06 * cityAz(d) * max(lf - 0.95, 0.0) * exp(-d.y / 0.25);
	}
	return c * rainCurtain(d);
}
vec3 hazeColor(vec3 d) {
	vec3 c = deckColor(normalize(vec3(d.x, max(d.y, 0.0), d.z))) * 0.98;
	// looking down (the river, the far bank's foot): the veil there is darker, lit mostly from the side
	c *= mix(1.0, 0.55, smoothstep(0.0, -0.06, d.y));
	// right at eye level the veil lies over dark ground and water at ~1 km: keep it dim so the far bank holds its blacks
	c *= 1.0 - 0.3 * exp(-pow(d.y / 0.025, 2.0));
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
	float sAir = 3.9 / W_VIS;
	// low mist over the river, thinning with height
	const float H = 45.0;
	float mist;
	if (abs(dy) > 1.0) mist = H * (exp(-(cy - WATER_Y) / H) - exp(-(y - WATER_Y) / H)) / dy;
	else mist = exp(-(y - WATER_Y) / H);
	float sMist = W_MIST > 0.0 ? 1.0 / W_MIST : 0.0;
	// cloud deck
	float cl;
	if (abs(dy) > 1.0) cl = (cloudG(y, b0, b1) - cloudG(cy, b0, b1)) / dy;
	else cl = clamp((y - b0) / (b1 - b0), 0.0, 1.0);
	float sCloud = W_COVER / 28.0;
	// the nearest ~80 m is almost clear (drops are resolved as streaks there, see skyline_rainfall.js)
	float d = max(dist - 80.0, 0.0);
	// a thin skin of mist right on the water (~12 m): the far shore's lights sit inside it
	const float H2 = 25.0;
	float skin = abs(dy) > 1.0 ? H2 * (exp(-(cy - WATER_Y) / H2) - exp(-(y - WATER_Y) / H2)) / dy : exp(-(y - WATER_Y) / H2);
	// scud: a thin, patchy-looking band ~50-100 m under the base that softens the roofs of the tallest towers
	float s0 = b0 - 70.0, s1 = b0 - 10.0;
	float sc = abs(dy) > 1.0 ? (cloudG(y, s0, s1) - cloudG(cy, s0, s1) - (cloudG(y, b0, b0 + 1.0) - cloudG(cy, b0, b0 + 1.0))) / dy
	                         : clamp((y - s0) / (s1 - s0), 0.0, 1.0) * step(y, b0);
	// wet air thickens with height toward the deck (cloud droplets forming below the base): tall far towers lose
	// contrast faster than the waterfront
	float h0 = WATER_Y + 60.0;
	float hr = abs(dy) > 1.0 ? (cloudG(y, h0, b0) - cloudG(cy, h0, b0) - (cloudG(y, b0, b0 + 1.0) - cloudG(cy, b0, b0 + 1.0))) / dy
	                         : clamp((y - h0) / (b0 - h0), 0.0, 1.0) * step(y, b0);
	return d * (sAir + sMist * mist + W_COVER / 1600.0 * max(hr, 0.0)) + dist * (sCloud * max(cl, 0.0) + W_COVER / 900.0 * max(sc, 0.0));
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
	// a light inside cloud does not vanish: nearly all of its energy is scattered into a glow (clouds scatter, they
	// hardly absorb); the glow spreads wider with optical depth (haloSpread) so its peak falls
	float tau = hazeTau(dist, y, CLOUD_B0, CLOUD_B1);
	// ...but a beacon in cloud must read as a modest smeared patch, not a moon: energy falls as the glow widens
	float spread = clamp(1.0 + 0.4 * max(tau - 1.0, 0.0), 1.0, 2.5);
	return W_HALO * clamp(0.10 + 0.9 * (1.0 - exp(-tau * 1.3)), 0.0, 0.92) * exp(-0.06 * max(tau - 1.0, 0.0)) / (spread * spread * spread);
}
// width multiplier of the halo (1 in clear rain, up to 4 for a light deep inside the deck)
float haloProfileR(float rPx, float R) {
	float x = rPx / R;
	// exponential halo, normalized over the plane: 1 / (2 pi R^2)
	// tight exponential core of the halo + a dim, 4x wider skirt (both normalized over the plane)
	return 0.8 * exp(-x) / (6.2831853 * R * R) + 0.2 * exp(-x * 0.25) / (6.2831853 * 16.0 * R * R);
}
// halo colour: the light's own colour in clear rain, pulled toward the lit cloud's colour as the light sinks into the deck
// (multiple scattering in cloud washes out a lamp's hue); use as vHalo = haloTint(_lc, td, wp.y) * ...
vec3 haloTint(vec3 lc, float dist, float y) {
	float tau = hazeTau(dist, y, CLOUD_B0, CLOUD_B1);
	float m = smoothstep(1.0, 6.0, tau);
	vec3 g = GLOW / max(max(GLOW.r, GLOW.g), max(GLOW.b, 1e-4)) * max(max(lc.r, lc.g), lc.b);
	return mix(lc, g, m);
}
float haloSpread(float dist, float y) {
	float tau = hazeTau(dist, y, CLOUD_B0, CLOUD_B1);
	return clamp(1.0 + 0.4 * max(tau - 1.0, 0.0), 1.0, 2.5);
}
float haloProfile(float rPx, float pxScale, float spread) {
	return haloProfileR(rPx, HALO_ANGLE * spread * pxScale);
}
float haloProfile(float rPx, float pxScale) { return haloProfileR(rPx, HALO_ANGLE * pxScale); }
vec3 rainBackdrop(vec3 d) {
	float el = d.y;
	float az = atan(d.x, -d.z);
	// the lit city band across the river (roughly elevations -0.03..0.12 toward Manhattan) and the near street level
	float band = smoothstep(-0.06, -0.01, el) * (1.0 - smoothstep(0.03, 0.16, el)) * smoothstep(1.45, 0.9, abs(az));
	float street = 0.0;
	// only the part brighter than the sky matters: a drop in front of plain sky shows nothing
	return skyColor(normalize(vec3(d.x, max(el, 0.0), d.z))) * 0.12 + GLOW * (band * 0.55 + street * 0.04);
}
`;
