#version 330 core
layout(location = 0) in vec3 aPos;
layout(location = 1) in vec3 aNormal;
layout(location = 2) in vec2 aUV;
layout(location = 3) in vec4 aColor;
layout(location = 4) in vec4 aJoints;
layout(location = 5) in vec4 aWeights;
uniform mat4 uMVP;
uniform mat4 uModel;
uniform mat4 uJoints[128];
uniform int uSkinned;
uniform int uOutline;
uniform float uOutlineWidth;
out vec3 vNormal;
out vec2 vUV;
out vec4 vColor;
void main() {
    vec4 p = vec4(aPos, 1.0);
    vec3 n = aNormal;
    if (uSkinned != 0) {
        mat4 skin =
            aWeights.x * uJoints[int(aJoints.x)] +
            aWeights.y * uJoints[int(aJoints.y)] +
            aWeights.z * uJoints[int(aJoints.z)] +
            aWeights.w * uJoints[int(aJoints.w)];
        p = skin * p;
        n = mat3(skin) * n;
    }
    // Inverted-hull pass: expand the mesh along its model-space normal. The
    // main pass leaves uOutline at 0, so its vertex positions are unchanged.
    if (uOutline != 0) {
        p.xyz += normalize(n) * uOutlineWidth;
    }
    vNormal = mat3(uModel) * n;
    vUV = aUV;
    vColor = aColor;
    gl_Position = uMVP * p;
}