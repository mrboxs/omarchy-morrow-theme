#version 440
layout(location = 0) in vec2 qt_TexCoord0;
layout(location = 0) out vec4 fragColor;
layout(std140, binding = 0) uniform buf {
    mat4 qt_Matrix;
    float qt_Opacity;
    vec4 shadow;
    vec4 violet;
    vec4 amethyst;
    vec4 highlight;
    vec4 ivory;
};
layout(binding = 1) uniform sampler2D source;

void main() {
    // Qt textures are premultiplied. Tint straight RGB so translucent edges
    // have the same color as the solid parts of the original logo.
    vec4 pixel = texture(source, qt_TexCoord0);
    vec3 rgb = pixel.rgb / max(pixel.a, 0.0001);
    // A saturated blue or red mark can otherwise disappear into a dark tile.
    float peak = max(max(rgb.r, rgb.g), rgb.b);
    float chroma = peak - min(min(rgb.r, rgb.g), rgb.b);
    float luma = dot(rgb, vec3(0.25, 0.58, 0.17));
    float value = mix(luma, peak, 0.36 * smoothstep(0.68, 1.0, chroma));
    // Keep warm and cool details distinguishable at similar brightness.
    float warmth = smoothstep(-0.25, 0.4, rgb.r - rgb.b);
    vec3 mid = mix(mix(shadow.rgb, violet.rgb, 0.55), amethyst.rgb * 0.43, warmth);
    vec3 tint = mix(shadow.rgb * 0.48, mid, min(value / 0.44, 1.0));
    tint = mix(tint, amethyst.rgb, clamp((value - 0.44) / 0.34, 0.0, 1.0));
    tint = mix(tint, mix(highlight.rgb, ivory.rgb, 0.2), max((value - 0.78) / 0.22, 0.0));
    fragColor = vec4(tint * pixel.a, pixel.a) * qt_Opacity;
}
