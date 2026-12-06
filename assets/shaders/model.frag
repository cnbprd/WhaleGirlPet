#version 330 core
in vec3 vNormal;
in vec2 vUV;
in vec4 vColor;
uniform vec4 uBaseColor;
uniform sampler2D uTex;
uniform int uUseTex;
uniform int uFaceAtlas;
uniform int uFaceFrame;
uniform int uFaceFrameB;
uniform float uFaceMix;
uniform sampler2D uFaceNegTex;
uniform int uHasNegTex;
uniform int uNegFace;
uniform float uNegMix;
uniform float uSpeakBlend;
uniform vec3 uLightDir;
out vec4 fragColor;
void main() {
    vec4 albedo = uBaseColor * vColor;
    if (uUseTex != 0) {
        vec2 uv = vUV;
        // Face atlas: 2048x256, frames at x=0,512,1024,1536; body uses x=1792.
        if (uFaceAtlas != 0 && uv.x < 0.5) {
            vec2 uvA = uv;
            vec2 uvB = uv;
            uvA.x += float(uFaceFrame) * 0.25;
            uvB.x += float(uFaceFrameB) * 0.25;
            vec4 face = mix(texture(uTex, uvA), texture(uTex, uvB), uFaceMix);
            if (uHasNegTex != 0 && uNegMix > 0.001) {
                // The negative strip is four 512px cells, exactly like the
                // main 2048px atlas. Cells 0/1 are sad/angry closed mouths;
                // cells 2/3 are the same expressions with the existing open
                // mouth patch, mixed by the TTS envelope while speaking.
                vec2 uvN = uv;
                uvN.x += float(uNegFace) * 0.25;
                vec2 uvNOpen = uv;
                uvNOpen.x += float(uNegFace + 2) * 0.25;
                vec4 neg = mix(texture(uFaceNegTex, uvN),
                               texture(uFaceNegTex, uvNOpen), uSpeakBlend);
                face = mix(face, neg, uNegMix);
            }
            albedo *= face;
        } else if (uFaceAtlas == 0) {
            // Route B / ordinary GLB: UVs are real material UVs, not the
            // whale-girl four-frame atlas. glTF's V origin is bottom-left;
            // this renderer's atlas path uses the opposite convention, so
            // flip V for the ordinary-GLB branch only. A cutout alpha test
            // keeps card-style hair readable without requiring a blending
            // pass; opaque materials are unaffected.
            vec2 uv = vec2(vUV.x, 1.0 - vUV.y);
            vec4 tx = texture(uTex, uv);
            if (tx.a < 0.45) discard;
            albedo *= tx;
        } else {
            // The body strip in the atlas is a neutral white helper; the
            // visible shirt/skin colors come from vertex colors. Do not sample
            // the external face atlas here: its right edge is face pixels and
            // would tint the whole body skin-colored.
        }
    }
    vec3 n = normalize(vNormal);
    vec3 L = normalize(uLightDir);
    // Toon ramp: three hard bands instead of half-Lambert's continuous
    // falloff. The transitions stay narrow (0.04 wide) so the terminator is
    // readable at 420 px without looking like stair-stepped pixel art.
    float wrap = dot(n, L) * 0.5 + 0.5;
    float shadowStep = smoothstep(0.30, 0.34, wrap);
    float lightStep = smoothstep(0.64, 0.68, wrap);
    float band = shadowStep * 0.64 + lightStep * 0.36;
    // Hemisphere ambient still carries form in the dark band, but at a lower
    // level than the old half-Lambert so the shadow side reads as a shadow.
    float up = clamp(n.y * 0.5 + 0.5, 0.0, 1.0);
    vec3 ambient = mix(vec3(0.26, 0.25, 0.26), vec3(0.31, 0.34, 0.39), up) * 0.82;
    // Cool the shadow side slightly; warm the lit band. This is the cheap
    // "anime cel" color separation, not a second light.
    vec3 shadowTint = mix(vec3(0.78, 0.83, 1.0), vec3(1.0, 1.0, 1.0), shadowStep);
    vec3 key = albedo.rgb * vec3(1.02, 1.00, 0.97) * band * 0.68;
    vec3 lit = albedo.rgb * ambient * shadowTint + key;
    // Thin rim light; the old broad pow() rim was reading as plastic sheen.
    float rim = pow(1.0 - max(dot(n, vec3(0.0, 0.0, 1.0)), 0.0), 3.0);
    lit += vec3(0.18, 0.30, 0.38) * smoothstep(0.55, 0.95, rim) * 0.28;
    fragColor = vec4(lit, albedo.a);
}
