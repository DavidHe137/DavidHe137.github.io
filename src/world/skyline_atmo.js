// Sky radiance, haze colour and haze amount, shared by every skyline shader (owner: skyline water/sky unit).
// GLSL functions only; injected into COMMON by skyline.js. Available there: uTime, WATER_Y, SUN_AZ, h11/h21/h31, vnoise.
export const ATMO = /* glsl */ `
// Blue-hour sky radiance (linear, before exposure). d = normalized world direction.
vec3 skyColor(vec3 d) {
	float el = asin(clamp(d.y, -1., 1.));
	float az = atan(d.x, -d.z);
	float back = 0.55 + 0.45 * cos(az);                 // east (behind the camera) is darker
	vec3 zen = vec3(0.0015, 0.0055, 0.032);
	vec3 mid = vec3(0.004, 0.020, 0.105) * (0.75 + 0.25 * back);
	vec3 hor = vec3(0.022, 0.058, 0.165) * (0.6 + 0.4 * back);
	float e = max(el, 0.);
	vec3 c = mix(hor, mid, smoothstep(0.0, 0.25, e));
	c = mix(c, zen, smoothstep(0.2, 1.35, e));
	float da = az - SUN_AZ; da = atan(sin(da), cos(da));
	float glow = exp(-da * da / (2. * 0.75 * 0.75));
	c += vec3(0.36, 0.11, 0.022) * glow * exp(-e / 0.06);           // lingering orange band
	c += vec3(0.03, 0.06, 0.07) * exp(-pow((e - 0.13) / 0.06, 2.0)) * glow; // cyan transition above it
	c += vec3(0.040, 0.020, 0.018) * glow * exp(-e / 0.20);         // rose transition belt
	float fwd = exp(-pow(az / 0.85, 2.));
	c += vec3(0.075, 0.040, 0.018) * exp(-e / 0.025) * (0.35 + 0.65 * fwd); // city light dome
	if (el < 0.) c = mix(c, hor * 0.5, smoothstep(0., -0.06, el));
	return c;
}
// colour of the air between the camera and a distant point (looking along d)
vec3 hazeColor(vec3 d) { return skyColor(normalize(vec3(d.x, 0.045, d.z))) * vec3(0.72, 0.74, 0.9) + vec3(0.012, 0.006, 0.002); }
float hazeAmount(float dist, float y) {
	float dens = 1.0 / 4200.0 * (0.45 + 1.1 * exp(-(y - WATER_Y) / 70.0)) * smoothstep(300.0, 1600.0, dist);
	return 1.0 - exp(-dist * dens);
}
`;
