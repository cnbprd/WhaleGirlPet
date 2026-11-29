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
    // Half-Lambert: a straight ndl gave a chalky terminator down the cheek and
    // neck at 420 px. Wrapping the light keeps the falloff gradual.
    float wrap = dot(n, L) * 0.5 + 0.5;
    // Hemisphere ambient: cool sky from above, warm bounce from below, so an
    // unlit side still carries form instead of going flat.
    float up = clamp(n.y * 0.5 + 0.5, 0.0, 1.0);
    vec3 ambient = mix(vec3(0.26, 0.24, 0.24), vec3(0.34, 0.37, 0.42), up);
    vec3 key = albedo.rgb * (ambient + vec3(0.86, 0.84, 0.82) * pow(wrap, 1.6) * 0.62);
    float rim = pow(1.0 - max(dot(n, vec3(0.0, 0.0, 1.0)), 0.0), 2.5);
    vec3 lit = key + vec3(0.16, 0.30, 0.38) * rim * 0.30;
    fragColor = vec4(lit, albedo.a);
}