// The Veritas - an over-the-shoulder camera like Smite's.
// Mouse to look; the camera pulls in when a wall is behind you, but ignores tree
// canopies so the forest never snaps the view in close. Esc frees the cursor.
using UnityEngine;

namespace Veritas
{
    public class OverShoulderCamera : MonoBehaviour
    {
        public Transform target;
        public Vector3 pivotOffset = new Vector3(0f, 1.7f, 0f);
        [Tooltip("x = to the right, y = up, z = behind (negative).")]
        public Vector3 shoulderOffset = new Vector3(0.8f, 0.35f, -4.5f);
        public float sensitivity = 0.12f;
        public float minPitch = -50f, maxPitch = 70f;
        public float collisionRadius = 0.3f;
        public LayerMask collisionMask = ~0;

        float yaw, pitch = 10f;

        void Start()
        {
            if (target != null) yaw = target.eulerAngles.y;
            LockCursor(true);
        }

        static void LockCursor(bool locked)
        {
            Cursor.lockState = locked ? CursorLockMode.Locked : CursorLockMode.None;
            Cursor.visible = !locked;
        }

        void LateUpdate()
        {
            if (target == null) return;

            if (InputShim.Pressed(DebugKey.Escape)) LockCursor(false);
            else if (Cursor.lockState != CursorLockMode.Locked && InputShim.ClickPressed()) LockCursor(true);

            if (Cursor.lockState == CursorLockMode.Locked)
            {
                Vector2 look = InputShim.Look() * sensitivity;
                yaw += look.x;
                pitch = Mathf.Clamp(pitch - look.y, minPitch, maxPitch);
            }

            Quaternion rot = Quaternion.Euler(pitch, yaw, 0f);
            Vector3 pivot = target.position + pivotOffset;
            Vector3 desired = pivot + rot * shoulderOffset;
            Vector3 dir = desired - pivot;
            float dist = dir.magnitude;
            if (dist > 0.001f && Physics.SphereCast(pivot, collisionRadius, dir / dist, out RaycastHit hit, dist, collisionMask, QueryTriggerInteraction.Ignore))
                desired = pivot + dir / dist * Mathf.Max(0.4f, hit.distance);

            transform.SetPositionAndRotation(desired, rot);
        }
    }
}
