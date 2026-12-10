#version 330 core
// Inverted-hull outline pass. The vertex stage expands the shell; this stage
// only paints it. Keep the color near-black with a slight cool cast so it
// reads as an ink line on the pale apron without turning pure black.
out vec4 fragColor;
void main() {
    fragColor = vec4(0.07, 0.06, 0.09, 1.0);
}
