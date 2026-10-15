// The Veritas - the late-90s look (in the spirit of Thief and Gloomwood).
//
// The game camera renders into a small, sharp-pixelled picture (360 lines tall by
// default), which is then stretched over the screen through the RetroScreen
// shader. That shader cuts the number of colours and dithers between them, the way
// old 16-bit-colour games did. The HUD is drawn afterwards at full resolution, so
// text, health bars and ability icons stay crisp and readable.
using UnityEngine;
using UnityEngine.UI;

namespace Veritas
{
    [RequireComponent(typeof(Camera))]
    public class RetroScreen : MonoBehaviour
    {
        public bool retroEnabled = true;
        [Tooltip("Height of the picture in pixels before it is stretched to the screen.")]
        [Range(180, 1080)] public int verticalResolution = 360;
        [Tooltip("Material using the Veritas/RetroScreen shader.")]
        public Material screenMaterial;
        [Tooltip("Shades per colour channel. Fewer = more retro.")]
        [Range(2, 64)] public int colourLevels = 24;
        [Range(0f, 1f)] public float dither = 0.6f;
        [Range(0.5f, 2f)] public float brightness = 1.1f;

        static readonly int LevelsId = Shader.PropertyToID("_Levels");
        static readonly int DitherId = Shader.PropertyToID("_Dither");
        static readonly int BrightnessId = Shader.PropertyToID("_Brightness");

        Camera cam;
        RenderTexture rt;
        GameObject screenRig;
        Canvas canvas;
        RawImage image;
        Material liveMaterial;

        void OnEnable()
        {
            cam = GetComponent<Camera>();
            BuildRig();
        }

        void OnDisable()
        {
            if (cam != null) cam.targetTexture = null;
            if (rt != null) { rt.Release(); Destroy(rt); rt = null; }
            if (screenRig != null) Destroy(screenRig);
            if (liveMaterial != null) Destroy(liveMaterial);
        }

        void BuildRig()
        {
            screenRig = new GameObject("Retro Screen (runtime)");
            screenRig.hideFlags = HideFlags.DontSave;

            // A camera that renders nothing, so the real screen is always cleared to black.
            var blank = screenRig.AddComponent<Camera>();
            blank.cullingMask = 0;
            blank.clearFlags = CameraClearFlags.SolidColor;
            blank.backgroundColor = Color.black;
            blank.depth = cam.depth + 1;

            var canvasGo = new GameObject("Retro Canvas");
            canvasGo.hideFlags = HideFlags.DontSave;
            canvasGo.transform.SetParent(screenRig.transform, false);
            canvas = canvasGo.AddComponent<Canvas>();
            canvas.renderMode = RenderMode.ScreenSpaceOverlay;
            canvas.sortingOrder = -100;   // under any HUD canvas

            var imageGo = new GameObject("Retro Picture");
            imageGo.transform.SetParent(canvasGo.transform, false);
            image = imageGo.AddComponent<RawImage>();
            image.raycastTarget = false;
            var rect = image.rectTransform;
            rect.anchorMin = Vector2.zero;
            rect.anchorMax = Vector2.one;
            rect.offsetMin = Vector2.zero;
            rect.offsetMax = Vector2.zero;

            if (screenMaterial == null)
            {
                Shader sh = Shader.Find("Veritas/RetroScreen");
                if (sh != null) screenMaterial = new Material(sh);
            }
            if (screenMaterial != null)
            {
                liveMaterial = new Material(screenMaterial);
                image.material = liveMaterial;
            }
        }

        void LateUpdate()
        {
            if (!retroEnabled)
            {
                cam.targetTexture = null;
                if (canvas != null) canvas.enabled = false;
                return;
            }
            if (canvas != null) canvas.enabled = true;

            int h = verticalResolution;
            int w = Mathf.Max(1, Mathf.RoundToInt(h * (float)Screen.width / Mathf.Max(1, Screen.height)));
            if (rt == null || rt.width != w || rt.height != h)
            {
                if (rt != null) { cam.targetTexture = null; rt.Release(); Destroy(rt); }
                rt = new RenderTexture(w, h, 24) { filterMode = FilterMode.Point, antiAliasing = 1, name = "Veritas Retro Picture" };
                rt.Create();
                image.texture = rt;
            }
            cam.targetTexture = rt;

            if (liveMaterial != null)
            {
                liveMaterial.SetFloat(LevelsId, colourLevels);
                liveMaterial.SetFloat(DitherId, dither);
                liveMaterial.SetFloat(BrightnessId, brightness);
            }
        }
    }
}
