// The Veritas - stretches the small game picture over the screen with fewer
// colours and ordered (Bayer) dithering, like late-90s 16-bit-colour games.
// Used by RetroScreen.cs on a full-screen UI RawImage.
Shader "Veritas/RetroScreen"
{
    Properties
    {
        [PerRendererData] _MainTex ("Picture", 2D) = "black" {}
        _Levels ("Shades per channel", Range(2, 64)) = 24
        _Dither ("Dither", Range(0, 1)) = 0.6
        _Brightness ("Brightness", Range(0.5, 2)) = 1.1
    }

    SubShader
    {
        Tags { "Queue" = "Overlay" "RenderType" = "Opaque" "IgnoreProjector" = "True" "PreviewType" = "Plane" }
        Cull Off
        ZWrite Off
        ZTest Always
        Blend Off

        Pass
        {
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"

            sampler2D _MainTex;
            float4 _MainTex_TexelSize;   // x = 1/width, y = 1/height, z = width, w = height
            float _Levels;
            float _Dither;
            float _Brightness;

            struct appdata
            {
                float4 vertex : POSITION;
                float2 uv : TEXCOORD0;
            };

            struct v2f
            {
                float4 pos : SV_POSITION;
                float2 uv : TEXCOORD0;
            };

            v2f vert (appdata v)
            {
                v2f o;
                o.pos = UnityObjectToClipPos(v.vertex);
                o.uv = v.uv;
                return o;
            }

            // 4x4 Bayer matrix, 0..15
            float Bayer4(float2 p)
            {
                float4x4 m = float4x4(
                     0,  8,  2, 10,
                    12,  4, 14,  6,
                     3, 11,  1,  9,
                    15,  7, 13,  5);
                int2 i = int2(fmod(p, 4.0));
                return m[i.y][i.x];
            }

            fixed4 frag (v2f i) : SV_Target
            {
                // Sample the centre of the picture's pixel so every screen pixel inside it matches.
                float2 px = floor(i.uv * _MainTex_TexelSize.zw);
                float2 uv = (px + 0.5) * _MainTex_TexelSize.xy;
                float3 c = tex2D(_MainTex, uv).rgb * _Brightness;

                // Quantise in gamma space so dark tones keep their steps.
                #if !defined(UNITY_COLORSPACE_GAMMA)
                c = LinearToGammaSpace(saturate(c));
                #endif

                float levels = max(2.0, _Levels) - 1.0;
                float threshold = (Bayer4(px) + 0.5) / 16.0 - 0.5;
                c = floor(saturate(c) * levels + 0.5 + threshold * _Dither) / levels;

                #if !defined(UNITY_COLORSPACE_GAMMA)
                c = GammaToLinearSpace(saturate(c));
                #endif
                return fixed4(c, 1.0);
            }
            ENDCG
        }
    }
}
