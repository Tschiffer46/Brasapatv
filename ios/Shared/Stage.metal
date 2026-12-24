#include <metal_stdlib>
using namespace metal;

// ---- the film

struct FilmUniforms {
    float2 luma;        // scale and offset from the stored value to 0...1
    float2 chroma;
    float fade;
    uint isRGB;         // a still picture instead of a film
};
struct Point { float4 position [[position]]; float2 uv; };

vertex Point filmVertex(uint id [[vertex_id]]) {
    float2 p = float2((id << 1) & 2, id & 2);
    return { float4(p * float2(2, -2) + float2(-1, 1), 0, 1), p };
}

fragment float4 filmFragment(Point in [[stage_in]], constant FilmUniforms &u [[buffer(0)]],
                             texture2d<float> luma [[texture(0)]], texture2d<float> chroma [[texture(1)]]) {
    constexpr sampler s(filter::linear, address::clamp_to_edge);
    float3 rgb;
    if (u.isRGB) {
        rgb = luma.sample(s, in.uv).rgb;
    } else {
        float y = luma.sample(s, in.uv).r * u.luma.x + u.luma.y;
        float2 c = chroma.sample(s, in.uv).rg * u.chroma.x + u.chroma.y;
        rgb = float3(y + 1.5748 * c.y, y - 0.187324 * c.x - 0.468124 * c.y, y + 1.8556 * c.x);
    }
    // The film has ten bits, the screen buffer eight. Without noise the dark
    // wall around the fire turns into visible steps.
    float n = fract(52.9829189 * fract(dot(in.position.xy, float2(0.06711056, 0.00583715)))) - 0.5;
    return float4(saturate(rgb) * u.fade + n / 255.0, 1);
}

// ---- the words

struct LabelUniforms {
    float4 ink;         // sRGB; w is how much of the text is faded in
    float2 film;        // the size the grid is measured in
    uint cols, rows;
    float fade;
    uint alwaysInSight;
};

vertex Point labelVertex(uint id [[vertex_id]], const device short2 *mesh [[buffer(0)]],
                         constant LabelUniforms &u [[buffer(1)]]) {
    float2 p = float2(mesh[id]) / 8.0 / u.film;
    float2 uv = float2(id % u.cols, id / u.cols) / float2(u.cols - 1, u.rows - 1);
    return { float4(p * float2(2, -2) + float2(-1, 1), 0, 1), uv };
}

static float3 toLinear(float3 c) {
    return select(pow((c + 0.055) / 1.055, 2.4), c / 12.92, c <= 0.04045);
}

fragment float4 labelFragment(Point in [[stage_in]], constant LabelUniforms &u [[buffer(1)]],
                              texture2d<float> art [[texture(0)]], texture2d<float> light [[texture(1)]],
                              texture2d<float> vis [[texture(2)]]) {
    constexpr sampler fine(filter::linear, mip_filter::linear, address::clamp_to_edge, max_anisotropy(4));
    constexpr sampler soft(filter::linear, address::clamp_to_edge);
    float4 t = art.sample(fine, in.uv);
    float4 l = light.sample(soft, in.uv);
    float seen = (u.alwaysInSight ? 1.0 : vis.sample(soft, in.uv).r) * u.ink.w;
    // The same steps as when the film was made: colour times light, a soft
    // shoulder, and the glow of the flames spilling over the edge.
    float thread = t.b / max(t.a, 0.001);
    // 0.023 is the wool's sheen, light that bounces off without taking the colour.
    float3 c = (toLinear(u.ink.rgb * thread) + 0.023) * l.rgb * l.rgb * 8.0;
    c = c / (1.0 + 0.35 * c);
    c = pow(c, 1.0 / 2.2);
    c = 1.0 - (1.0 - c) * (1.0 - 0.42 * l.a);
    float a = t.r * seen, s = t.g * seen;
    return float4(c * a * u.fade, a + (1.0 - a) * s);
}
