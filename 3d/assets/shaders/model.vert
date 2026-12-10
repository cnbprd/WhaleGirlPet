#version 330 core
layout(location = 0) in vec3 aPos;
layout(location = 1) in vec3 aNormal;
layout(location = 2) in vec2 aUV;
layout(location = 3) in vec4 aColor;
layout(location = 4) in vec4 aJoints;
layout(location = 5) in vec4 aWeights;
// E4 instancing: per-instance model matrix, columns 0..3.
layout(location = 6) in vec4 iModel0;
layout(location = 7) in vec4 iModel1;
layout(location = 8) in vec4 iModel2;
layout(location = 9) in vec4 iModel3;
uniform mat4 uMVP;
uniform mat4 uModel;
uniform mat4 uViewProj;
uniform mat4 uJoints[128];
uniform int uSkinned;
uniform int uUseInstance;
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
    mat4 model = (uUseInstance != 0)
        ? mat4(iModel0, iModel1, iModel2, iModel3)
        : uModel;
    vNormal = mat3(model) * n;
    vUV = aUV;
    vColor = aColor;
    gl_Position = (uUseInstance != 0) ? uViewProj * model * p : uMVP * p;
}