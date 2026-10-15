// The Veritas - textures dropped into Assets/Veritas/Art/Textures are imported the
// late-90s way: sharp pixels (no smoothing), no blur at a distance, small and
// uncompressed so the hand-painted pixels stay exactly as drawn.
using UnityEditor;
using UnityEngine;

namespace VeritasEditor
{
    public class RetroTextureImporter : AssetPostprocessor
    {
        const string Folder = "Assets/Veritas/Art/Textures/";

        void OnPreprocessTexture()
        {
            if (!assetPath.Replace('\\', '/').StartsWith(Folder)) return;
            var ti = (TextureImporter)assetImporter;
            ti.filterMode = FilterMode.Point;
            ti.mipmapEnabled = false;
            ti.anisoLevel = 0;
            ti.maxTextureSize = 256;
            ti.textureCompression = TextureImporterCompression.Uncompressed;
        }
    }
}
