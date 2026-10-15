// The Veritas - one place for input, so the scripts work with Unity's new Input
// System (the default in Unity 6 projects) and with the old Input Manager.
using UnityEngine;
#if ENABLE_INPUT_SYSTEM
using UnityEngine.InputSystem;
#endif

namespace Veritas
{
    public enum DebugKey { F1, F2, F3, F4, LevelDown, LevelUp, Escape }

    public static class InputShim
    {
        // WASD / arrows, length up to 1.
        public static Vector2 Move()
        {
#if ENABLE_INPUT_SYSTEM
            var k = Keyboard.current;
            if (k == null) return Vector2.zero;
            float x = (k.dKey.isPressed || k.rightArrowKey.isPressed ? 1f : 0f) - (k.aKey.isPressed || k.leftArrowKey.isPressed ? 1f : 0f);
            float y = (k.wKey.isPressed || k.upArrowKey.isPressed ? 1f : 0f) - (k.sKey.isPressed || k.downArrowKey.isPressed ? 1f : 0f);
            return Vector2.ClampMagnitude(new Vector2(x, y), 1f);
#else
            return Vector2.ClampMagnitude(new Vector2(Input.GetAxisRaw("Horizontal"), Input.GetAxisRaw("Vertical")), 1f);
#endif
        }

        // Mouse movement this frame, in pixels.
        public static Vector2 Look()
        {
#if ENABLE_INPUT_SYSTEM
            var m = Mouse.current;
            return m == null ? Vector2.zero : m.delta.ReadValue();
#else
            return new Vector2(Input.GetAxisRaw("Mouse X"), Input.GetAxisRaw("Mouse Y")) * 10f;
#endif
        }

        public static bool JumpPressed()
        {
#if ENABLE_INPUT_SYSTEM
            var k = Keyboard.current;
            return k != null && k.spaceKey.wasPressedThisFrame;
#else
            return Input.GetKeyDown(KeyCode.Space);
#endif
        }

        public static bool SprintHeld()
        {
#if ENABLE_INPUT_SYSTEM
            var k = Keyboard.current;
            return k != null && k.leftShiftKey.isPressed;
#else
            return Input.GetKey(KeyCode.LeftShift);
#endif
        }

        public static bool ClickPressed()
        {
#if ENABLE_INPUT_SYSTEM
            var m = Mouse.current;
            return m != null && m.leftButton.wasPressedThisFrame;
#else
            return Input.GetMouseButtonDown(0);
#endif
        }

        public static bool Pressed(DebugKey key)
        {
#if ENABLE_INPUT_SYSTEM
            var k = Keyboard.current;
            if (k == null) return false;
            switch (key)
            {
                case DebugKey.F1: return k.f1Key.wasPressedThisFrame;
                case DebugKey.F2: return k.f2Key.wasPressedThisFrame;
                case DebugKey.F3: return k.f3Key.wasPressedThisFrame;
                case DebugKey.F4: return k.f4Key.wasPressedThisFrame;
                case DebugKey.LevelDown: return k.leftBracketKey.wasPressedThisFrame;
                case DebugKey.LevelUp: return k.rightBracketKey.wasPressedThisFrame;
                case DebugKey.Escape: return k.escapeKey.wasPressedThisFrame;
            }
            return false;
#else
            switch (key)
            {
                case DebugKey.F1: return Input.GetKeyDown(KeyCode.F1);
                case DebugKey.F2: return Input.GetKeyDown(KeyCode.F2);
                case DebugKey.F3: return Input.GetKeyDown(KeyCode.F3);
                case DebugKey.F4: return Input.GetKeyDown(KeyCode.F4);
                case DebugKey.LevelDown: return Input.GetKeyDown(KeyCode.LeftBracket);
                case DebugKey.LevelUp: return Input.GetKeyDown(KeyCode.RightBracket);
                case DebugKey.Escape: return Input.GetKeyDown(KeyCode.Escape);
            }
            return false;
#endif
        }
    }
}
