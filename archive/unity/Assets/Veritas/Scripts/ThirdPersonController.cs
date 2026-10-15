// The Veritas - Smite-style third-person movement for a Pugil.
// The Pugil always faces where the camera looks (so aimed abilities go where you
// aim), walks and sprints relative to the camera, jumps, and climbs ClimbVolumes.
using UnityEngine;

namespace Veritas
{
    [RequireComponent(typeof(CharacterController))]
    public class ThirdPersonController : MonoBehaviour
    {
        public Transform cameraTransform;
        public float walkSpeed = 6f;
        public float sprintSpeed = 9f;
        public float jumpHeight = 1.4f;
        public float gravity = -22f;
        public float turnSpeed = 14f;
        public float climbSpeed = 3.5f;

        public bool IsClimbing { get; private set; }

        CharacterController cc;
        PugilStats stats;
        float verticalSpeed;

        void Awake()
        {
            cc = GetComponent<CharacterController>();
            stats = GetComponent<PugilStats>();
        }

        void Update()
        {
            if (stats != null && stats.Health.IsDead) return;

            Transform cam = cameraTransform != null ? cameraTransform : (Camera.main != null ? Camera.main.transform : null);
            Vector3 forward = cam != null ? Vector3.ProjectOnPlane(cam.forward, Vector3.up) : transform.forward;
            if (forward.sqrMagnitude < 0.0001f) forward = transform.forward;
            forward.Normalize();
            Vector3 right = Vector3.Cross(Vector3.up, forward);

            Vector2 input = InputShim.Move();
            Vector3 wish = forward * input.y + right * input.x;
            float mult = stats != null ? stats.MoveMultiplier : 1f;
            float speed = (InputShim.SprintHeld() ? sprintSpeed : walkSpeed) * mult;
            float dt = Time.deltaTime;

            // Face the camera's direction.
            transform.rotation = Quaternion.Slerp(transform.rotation, Quaternion.LookRotation(forward), 1f - Mathf.Exp(-turnSpeed * dt));

            // Climbing: inside a ClimbVolume, pushing forward toward its centre.
            IsClimbing = false;
            ClimbVolume vol = ClimbVolume.Find(transform.position + Vector3.up);
            if (vol != null && input.y > 0.1f)
            {
                Vector3 toCentre = vol.Centre - transform.position;
                toCentre.y = 0f;
                // Facing the obelisk, with its face within reach (the shaft tapers, so the box is wider than the stone near the top).
                if (toCentre.sqrMagnitude > 0.01f && Vector3.Dot(forward, toCentre.normalized) > 0.3f &&
                    Physics.Raycast(transform.position + Vector3.up, toCentre.normalized, cc.radius + 0.8f, ~0, QueryTriggerInteraction.Ignore))
                    IsClimbing = true;
            }

            if (IsClimbing)
            {
                verticalSpeed = 0f;
                cc.Move((Vector3.up * climbSpeed * mult + right * input.x * climbSpeed * 0.5f + forward * 0.5f) * dt);
                return;
            }

            if (cc.isGrounded && verticalSpeed < 0f) verticalSpeed = -2f;
            if (cc.isGrounded && InputShim.JumpPressed()) verticalSpeed = Mathf.Sqrt(jumpHeight * -2f * gravity);
            verticalSpeed += gravity * dt;

            cc.Move((wish * speed + Vector3.up * verticalSpeed) * dt);
        }
    }
}
