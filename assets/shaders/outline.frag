#version 330 core
// Inverted-hull outline pass. The vertex stage expands the shell; this stage
// only paints it. Near-black with a slight cool cast, so it reads as an ink
// line on pale cloth without becoming a pure-black hole on dark hair.
out vec4 fragColor;
void main() {
    fragColor = vec4(0.055, 0.050, 0.070, 1.0);
}
