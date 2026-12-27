using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.UIElements;

namespace PatenteArabo
{
    /// <summary>
    /// Britain drives on the left. The 3D world is built for the right-hand side and shown as a mirror image:
    /// the camera renders into a texture and the interface draws that texture flipped left to right.
    /// Sign faces are stored flipped (Mats.Sign), so they read normally.
    /// </summary>
    public static class MirrorView
    {
        public static RenderTexture Attach(Camera cam, VisualElement parent, float maxWidth = 1600f)
        {
            float sw = Mathf.Max(Screen.width, Screen.height), sh = Mathf.Max(1, Mathf.Min(Screen.width, Screen.height));
            float k = Mathf.Min(1f, maxWidth / sw);
            var rt = new RenderTexture(Mathf.RoundToInt(sw * k), Mathf.RoundToInt(sh * k), 24) { name = "Mirror", antiAliasing = 2 };
            rt.Create();
            cam.targetTexture = rt;
            cam.aspect = sw / sh;
            var im = new VisualElement { name = "mirror", pickingMode = PickingMode.Ignore };
            im.style.position = Position.Absolute;
            im.style.left = 0; im.style.right = 0; im.style.top = 0; im.style.bottom = 0;
            im.style.backgroundImage = new StyleBackground(Background.FromRenderTexture(rt));
            im.style.scale = new Scale(new Vector3(-1, 1, 1));
            parent.Insert(0, im);
            return rt;
        }

        public static void Release(Camera cam, RenderTexture rt)
        {
            if (cam != null) cam.targetTexture = null;
            if (rt != null) { rt.Release(); UnityEngine.Object.Destroy(rt); }
        }
    }

    /// <summary>When a hazard starts to develop and until when a click still scores.</summary>
    public class HazardWindow
    {
        public string Type;
        public float T0, T1;
        /// <summary>5 points in the first fifth of the window, then 4, 3, 2, 1.</summary>
        public int Points(float t) => t < T0 || t >= T1 ? 0 : 5 - Mathf.Clamp(Mathf.FloorToInt((t - T0) / (T1 - T0) * 5f), 0, 4);
    }

    /// <summary>
    /// One hazard-perception clip, played live in 3D from the driver's seat. The same type and seed always give the same clip;
    /// a new seed gives a new clip (place, timing, traffic, colours, haze), so learners cannot learn the clips by heart.
    /// All scenes are our own; none of them copies an official clip.
    /// </summary>
    public class HazardScene : MonoBehaviour
    {
        public static readonly string[] City = { "ball", "zebra", "pullout", "sideroad", "turnacross", "bus", "door", "cyclist", "reverse" };
        public static readonly string[] Country = { "overtake", "sheep", "obstruct" };
        public static readonly string[] Motorway = { "merge", "brake" };
        public static IEnumerable<string> All => City.Concat(Country).Concat(Motorway);

        class Actor { public Transform T; public Func<float, (Vector3 p, float yaw)> At; public float From = -1, To = 999; public bool Walk; }
        class Lamp { public GameObject Go; public float From, To; public bool Blink; }
        /// <summary>The own car's speed: brake from T with A down to V, until R, then back to cruising speed.</summary>
        class Slow { public float T, A, V, R; }

        public readonly List<HazardWindow> Windows = new List<HazardWindow>();
        public float Length { get; private set; }
        public float Now { get; private set; }
        public bool Playing;
        public bool Finished => Now >= Length;

        const float Dt = 1f / 30f, Lane = 1.9f, Kerb = 4.85f;
        readonly List<Actor> _actors = new List<Actor>();
        readonly List<Lamp> _lamps = new List<Lamp>();
        readonly List<Slow> _slow = new List<Slow>();
        readonly List<(float a, float b)> _keep = new List<(float, float)>();      // no houses and lines here (side roads)
        readonly List<(float a, float b)> _noPark = new List<(float, float)>();    // no random parked cars here
        readonly List<(float a, float b)> _noOncoming = new List<(float, float)>();
        readonly List<(float t, float x, float back)> _steer = new List<(float, float, float)>();
        float[] _z;
        float _v0;
        Biome _biome;
        System.Random _r;
        Transform _world;
        RoadBuilder _road;
        Camera _cam;
        RenderTexture _rt;
        Light _sun;
        bool _fog; Color _fogColor; FogMode _fogMode; float _fogStart, _fogEnd;

        float R(float a, float b) => a + (float)_r.NextDouble() * (b - a);

        /// <summary>Builds the clip. types: one hazard, or two for the double clip of the test (same landscape).</summary>
        public void Begin(VisualElement view, string[] types, int seed, bool shortClip = false)
        {
            _r = new System.Random(seed * 7919 + types[0].Length * 31 + types[0][0]);
            _biome = Country.Contains(types[0]) ? Biome.Country : Motorway.Contains(types[0]) ? Biome.Highway : Biome.City;
            _v0 = _biome == Biome.City ? R(11.5f, 13.2f) : _biome == Biome.Country ? R(19f, 22f) : R(27f, 30f);
            _world = new GameObject("HazardWorld").transform; _world.SetParent(transform);

            float t = shortClip ? 7f : R(10f, 22f);
            foreach (var type in types)
            {
                Integrate();
                t = Hazard(type, t) + (shortClip ? 4f : R(7f, 11f));
            }
            Length = shortClip ? t : Mathf.Max(t, R(34f, 42f));
            Integrate();
            Traffic();

            _fog = RenderSettings.fog; _fogColor = RenderSettings.fogColor; _fogMode = RenderSettings.fogMode;
            _fogStart = RenderSettings.fogStartDistance; _fogEnd = RenderSettings.fogEndDistance;
            int sky = shortClip ? 0 : _r.Next(3);
            RenderSettings.fog = true; RenderSettings.fogMode = FogMode.Linear;
            RenderSettings.fogColor = sky == 0 ? new Color(0.76f, 0.83f, 0.9f) : sky == 1 ? new Color(0.72f, 0.74f, 0.77f) : new Color(0.93f, 0.82f, 0.68f);
            RenderSettings.fogStartDistance = sky == 1 ? 90f : 140f;
            RenderSettings.fogEndDistance = sky == 1 ? 260f : 330f;
            if (UnityEngine.Object.FindAnyObjectByType<Light>() == null)
            {
                _sun = new GameObject("Sun").AddComponent<Light>();
                _sun.type = LightType.Directional; _sun.intensity = sky == 1 ? 0.95f : 1.2f; _sun.shadows = LightShadows.Soft;
                if (sky == 2) _sun.color = new Color(1f, 0.88f, 0.7f);
                _sun.transform.rotation = Quaternion.Euler(sky == 2 ? 24 : 50, -35, 0);
                _sun.transform.SetParent(transform);
            }
            _cam = new GameObject("DashCam").AddComponent<Camera>();
            _cam.transform.SetParent(transform);
            _cam.farClipPlane = 400f; _cam.nearClipPlane = 0.15f; _cam.fieldOfView = 34f; _cam.clearFlags = CameraClearFlags.Skybox;
            _rt = MirrorView.Attach(_cam, view);

            _road = new RoadBuilder(_world, _ => _biome, (a, b) => _keep.Any(k => a < k.b && b > k.a), seed);
            _road.Update(0);
            Pose();
        }

        public void Close()
        {
            RenderSettings.fog = _fog; RenderSettings.fogColor = _fogColor; RenderSettings.fogMode = _fogMode;
            RenderSettings.fogStartDistance = _fogStart; RenderSettings.fogEndDistance = _fogEnd;
            MirrorView.Release(_cam, _rt);
            Destroy(gameObject);
        }

        /// <summary>Back to the start (watch again).</summary>
        public void Jump(float t)
        {
            Now = Mathf.Clamp(t, 0, Length);
            _road.Restart(Z(Now) - 45f);
            _road.Update(Z(Now));
            Pose();
        }

        void Update()
        {
            if (_cam == null || !Playing || Finished) return;
            Now = Mathf.Min(Length, Now + Mathf.Min(Time.deltaTime, 0.1f));
            _road.Update(Z(Now));
            Pose();
        }

        void Pose()
        {
            float t = Now, z = Z(t), x = X(t), dx = X(t + 0.4f) - x, v = (Z(t + 0.1f) - z) * 10f, a = ((Z(t + 0.3f) - Z(t + 0.2f)) * 10f - v) / 0.2f;
            _cam.transform.position = new Vector3(x - 0.25f, 1.42f + Mathf.Sin(t * 9f) * 0.004f * Mathf.Min(1f, v / 8f), z + 0.4f);
            _cam.transform.rotation = Quaternion.Euler(1.6f - Mathf.Clamp(a, -7f, 3f) * 0.16f, Mathf.Atan2(dx, Mathf.Max(3f, v * 0.4f)) * Mathf.Rad2Deg, 0);
            foreach (var ac in _actors)
            {
                bool on = t >= ac.From && t <= ac.To;
                if (ac.T.gameObject.activeSelf != on) ac.T.gameObject.SetActive(on);
                if (!on) continue;
                var (p, yaw) = ac.At(t);
                if (ac.Walk && (ac.At(t + 0.05f).p - p).sqrMagnitude > 0.0004f) p.y += Mathf.Abs(Mathf.Sin(t * 8f)) * 0.07f;
                ac.T.localPosition = p; ac.T.localRotation = Quaternion.Euler(0, yaw, 0);
            }
            foreach (var l in _lamps)
            {
                bool on = t >= l.From && t <= l.To && (!l.Blink || Mathf.Repeat(t, 0.8f) < 0.45f);
                if (l.Go.activeSelf != on) l.Go.SetActive(on);
            }
        }

        // ---------------------------------------------------------------- own car
        void Integrate()
        {
            int n = Mathf.CeilToInt(90f / Dt);
            _z = new float[n]; float v = _v0, z = 0;
            for (int i = 0; i < n; i++)
            {
                _z[i] = z; float t = i * Dt, target = _v0, acc = 2.4f;
                foreach (var s in _slow) if (t >= s.T && t < s.R) { target = Mathf.Min(target, s.V); acc = s.A; }
                v = Mathf.MoveTowards(v, target, acc * Dt); z += v * Dt;
            }
        }
        float Z(float t) { float f = Mathf.Clamp(t / Dt, 0, _z.Length - 2); int i = (int)f; return Mathf.Lerp(_z[i], _z[i + 1], f - i); }
        float X(float t)
        {
            float x = Lane;
            foreach (var s in _steer) x += (s.x - Lane) * (Smooth((t - s.t) / 1.6f) - Smooth((t - s.back) / 1.8f));
            return x;
        }
        static float Smooth(float u) { u = Mathf.Clamp01(u); return u * u * (3 - 2 * u); }
        float StopDist(float a, float v1 = 0) => (_v0 * _v0 - v1 * v1) / (2 * a);

        // ---------------------------------------------------------------- building blocks
        static readonly string[] Paint = { "E9ECEF", "1F2937", "2D6CDF", "8A8F98", "B4232A", "2E7D5B" };
        Transform Car(string model = null, float yaw = 0) { var m = model ?? new[] { "sedan", "hatchback-sports", "suv", "sedan-sports", "van", "taxi" }[_r.Next(6)]; return Build.Car(_world, Vector3.zero, Theme.Hex(Paint[_r.Next(Paint.Length)]), "Car", m).transform; }
        Actor Add(Transform t, Func<float, (Vector3, float)> at, bool walk = false, float from = -1, float to = 999) { var a = new Actor { T = t, At = at, Walk = walk, From = from, To = to }; _actors.Add(a); return a; }
        void Lights(Transform car, string color, float side, float back, float from, float to, bool blink, float y = 0.72f, float size = 0.2f)
        {
            var g = Build.Prim(PrimitiveType.Cube, car, new Vector3(side, y, back), new Vector3(size, size * 0.8f, 0.08f), Mats.Unlit(Theme.Hex(color)), "Lamp");
            _lamps.Add(new Lamp { Go = g, From = from, To = to, Blink = blink });
        }
        void Brake(Transform car, float from, float to, float half = 0.62f, float back = -2.16f) { Lights(car, "FF1A1A", half, back, from, to, false, 0.8f, 0.34f); Lights(car, "FF1A1A", -half, back, from, to, false, 0.8f, 0.34f); }
        /// <summary>Indicator on one side, front and back (world side +1 = the kerb side of our lane).</summary>
        void Blink(Transform car, int side, float from, float to) { Lights(car, "FFA500", side * 0.8f, -2.16f, from, to, true); Lights(car, "FFA500", side * 0.8f, 2.16f, from, to, true); }
        void Parked(float x, float z, float yaw = 0, string model = null) { var c = Car(model); c.localPosition = new Vector3(x, 0.05f, z); c.localRotation = Quaternion.Euler(0, yaw, 0); }
        Transform Person(float k = 1f, string shirt = null)
        {
            var p = Build.Person(_world, Vector3.zero, Theme.Hex(shirt ?? new[] { "2F80ED", "D94F70", "F2C94C", "27AE60", "8E44AD", "E67E22" }[_r.Next(6)])).transform;
            p.localScale = Vector3.one * k; return p;
        }
        static Vector3 V(float x, float y, float z) => new Vector3(x, y, z);
        static float Ramp(float t, float t0, float t1) => Mathf.Clamp01((t - t0) / (t1 - t0));
        /// <summary>Distance covered since t0 when speeding up from v with a, up to vm.</summary>
        static float Run(float t, float t0, float v, float a, float vm) { float u = Mathf.Max(0, t - t0), tm = (vm - v) / a; return u < tm ? v * u + 0.5f * a * u * u : v * tm + 0.5f * a * tm * tm + vm * (u - tm); }

        void SideRoad(float z)      // on our side of the road, with give-way lines
        {
            var g = Build.Group("SideRoad", _world, V(0, 0, z)).transform;
            var white = Theme.Hex("F2F2F2");
            Build.Box(g, V(62f, -0.03f, 0), V(116f, 0.1f, 7.6f), Theme.Hex("3B3E44"), 0.25f);
            for (float x = 9f; x < 60f; x += 8f) Build.Box(g, V(x, 0.03f, 0), V(4f, 0.02f, 0.14f), white, 0.3f);
            for (int k = 0; k < 4; k++) for (int r = 0; r < 2; r++) Build.Box(g, V(4.4f + r * 0.45f, 0.03f, -3.3f + k * 0.85f), V(0.22f, 0.02f, 0.55f), white, 0.3f);
            Build.SignPost(g, V(6.6f, 0, 4.6f), "precedenza", 0.9f).transform.localRotation = Quaternion.Euler(0, -90, 0);
            _keep.Add((z - 6.5f, z + 6.5f)); _noPark.Add((z - 13f, z + 11f));
        }

        void BusModel(Transform t)
        {
            var red = Theme.Hex("C8102E"); var glass = Theme.Hex("23303F");
            Build.Box(t, V(0, 1.75f, 0), V(2.4f, 2.7f, 10f), red, 0.6f);
            Build.Box(t, V(0, 2.1f, 0), V(2.45f, 0.9f, 9.2f), glass, 0.8f); Build.Box(t, V(0, 2.0f, 0), V(2.0f, 1.2f, 10.06f), glass, 0.8f);
            foreach (var z in new[] { -3.2f, 3.2f }) foreach (var x in new[] { -1.05f, 1.05f })
            { var w = Build.Prim(PrimitiveType.Cylinder, t, V(x, 0.48f, z), V(0.96f, 0.16f, 0.96f), Mats.Lit(new Color(0.07f, 0.07f, 0.07f))); w.transform.localRotation = Quaternion.Euler(0, 0, 90); }
            Build.Box(t, V(0.9f, 0.8f, -5.02f), V(0.3f, 0.2f, 0.06f), Theme.Hex("7A0C12")); Build.Box(t, V(-0.9f, 0.8f, -5.02f), V(0.3f, 0.2f, 0.06f), Theme.Hex("7A0C12"));
        }

        Transform Bike()
        {
            var g = Build.Group("Cyclist", _world, Vector3.zero).transform; var black = Mats.Lit(new Color(0.08f, 0.08f, 0.09f));
            foreach (var z in new[] { -0.52f, 0.52f }) { var w = Build.Prim(PrimitiveType.Cylinder, g, V(0, 0.34f, z), V(0.68f, 0.025f, 0.68f), black); w.transform.localRotation = Quaternion.Euler(0, 0, 90); }
            Build.Box(g, V(0, 0.62f, 0), V(0.05f, 0.06f, 0.95f), Theme.Hex("2D6CDF"), 0.5f); Build.Box(g, V(0, 0.98f, 0.48f), V(0.5f, 0.05f, 0.05f), Theme.Hex("1F2328"));
            var legs = Build.Prim(PrimitiveType.Capsule, g, V(0, 0.78f, 0.02f), V(0.26f, 0.34f, 0.3f), Mats.Lit(Theme.Hex("22304A")));
            var body = Build.Prim(PrimitiveType.Capsule, g, V(0, 1.28f, 0.08f), V(0.4f, 0.36f, 0.3f), Mats.Lit(Theme.Hex("D6F23C")), "Body"); body.transform.localRotation = Quaternion.Euler(24, 0, 0);
            Build.Prim(PrimitiveType.Sphere, g, V(0, 1.74f, 0.24f), V(0.27f, 0.29f, 0.27f), Mats.Lit(new Color(0.78f, 0.6f, 0.45f)));
            Build.Prim(PrimitiveType.Sphere, g, V(0, 1.82f, 0.22f), V(0.31f, 0.22f, 0.36f), Mats.Lit(Theme.Hex("E8E8E8")), "Helmet");
            return g;
        }

        void Sheep(Transform g)
        {
            var o = Build.MeshObj(g, Build.Blob, V(0, 0.72f, 0), V(0.75f, 0.75f, 1.15f), Mats.Lit(Theme.Hex("F1EDE2"), 0.02f)); o.name = "Wool";
            Build.Prim(PrimitiveType.Sphere, g, V(0, 0.95f, 0.66f), V(0.26f, 0.32f, 0.4f), Mats.Lit(Theme.Hex("2B2622")));
            foreach (var x in new[] { -0.18f, 0.18f }) foreach (var z in new[] { -0.3f, 0.3f }) Build.Box(g, V(x, 0.2f, z), V(0.09f, 0.42f, 0.09f), Theme.Hex("2B2622"));
        }

        // ---------------------------------------------------------------- the hazards; returns the time when the road is free again
        float Hazard(string type, float t0)
        {
            float brake = _biome == Biome.City ? 5f : 5.5f, tb = t0 + 1.7f;      // our car reacts later than a good driver would click
            float zStop = Z(tb) + StopDist(brake), stopT = _v0 / brake;
            float w = 4.2f, free;
            void Stop(float seconds) { free = tb + stopT + seconds; _slow.Add(new Slow { T = tb, A = brake, V = 0, R = free }); }
            free = t0 + 6f;
            switch (type)
            {
                case "ball":
                {
                    float z = zStop + 5f; for (int k = -2; k <= 2; k++) if (k != 0) Parked(Kerb, z + k * 5.4f + (k > 0 ? -2f : 2f));
                    var ball = Build.Prim(PrimitiveType.Sphere, _world, Vector3.zero, Vector3.one * 0.42f, Mats.Lit(Theme.Hex("F97316"), 0.4f), "Ball").transform;
                    Add(ball, t => (V(Mathf.Lerp(6.6f, -3.2f, Ramp(t, t0 - 0.3f, t0 + 3.4f)), 0.24f + Mathf.Abs(Mathf.Sin((t - t0) * 5.5f)) * 0.55f * (1 - Ramp(t, t0, t0 + 3f)), z + 0.3f), 0), false, t0 - 0.3f);
                    var kid = Person(0.72f, "E11D48");
                    Add(kid, t => { float a = Ramp(t, t0 + 1.1f, t0 + 4f), b = Ramp(t, t0 + 5.4f, t0 + 8.6f); return (V(Mathf.Lerp(Mathf.Lerp(8f, -2.6f, a), 7.4f, b), 0.03f, z + 0.3f), b > 0 ? 90 : -90); }, true);
                    Stop(Mathf.Max(0.5f, t0 + 7.8f - tb - stopT)); _noPark.Add((z - 17f, z + 17f)); _noOncoming.Add((t0 - 5f, free + 3f)); break;
                }
                case "zebra":
                {
                    float z = zStop + 15.5f; var white = Theme.Hex("F2F2F2");
                    for (float x = -3.5f; x <= 3.6f; x += 1f) Build.Box(_world, V(x, 0.028f, z), V(0.55f, 0.03f, 3.4f), white, 0.3f);
                    foreach (var s in new[] { -1, 1 })
                    {
                        for (int k = 0; k < 6; k++) Build.Box(_world, V(s * 4.6f, 0.25f + k * 0.5f, z - s * 2.2f), V(0.13f, 0.5f, 0.13f), k % 2 == 0 ? white : Theme.Hex("1F2328"), 0.3f);
                        Build.Prim(PrimitiveType.Sphere, _world, V(s * 4.6f, 3.35f, z - s * 2.2f), Vector3.one * 0.46f, Mats.Unlit(Theme.Hex("FFA21A")), "Beacon");
                        for (int k = 0; k < 12; k++) { var q = Build.Box(_world, V(s * 3.45f, 0.026f, z - 3f - k * 1.5f), V(0.12f, 0.02f, 1.6f), white, 0.3f); q.transform.localRotation = Quaternion.Euler(0, k % 2 == 0 ? 22 : -22, 0); }
                    }
                    float px = _r.Next(2) == 0 ? 1 : -1; var p = Person();
                    Add(p, t => { float a = Ramp(t, t0 - 5f, t0); float x = a < 1 ? 5.6f : Mathf.Lerp(5.6f, -5.8f, Ramp(t, t0 + 0.2f, t0 + 8.2f)); return (V(x * px, 0.1f, a < 1 ? z + 7.5f * (1 - a) : z), a < 1 ? 180 : -90 * px); }, true, t0 - 5f);
                    // the car in front stops first
                    var lead = Car("hatchback-sports"); float zl = z - 5.2f;
                    Add(lead, t => (V(Lane, 0, t > free ? zl + Run(t, free - 0.9f, 0, 2.6f, _v0) : Mathf.Min(Z(t + 1.25f) + 7f, zl)), 0));
                    Stop(Mathf.Max(1f, t0 + 7.4f - tb - stopT)); Brake(lead, t0 + 0.8f, free - 0.9f);
                    _noPark.Add((z - 24f, z + 12f)); _noOncoming.Add((t0 - 6f, free + 2f)); break;
                }
                case "pullout":
                {
                    float z = Z(tb) + StopDist(brake, 5f) + 11f; var c = Car("suv"); float go = t0 + 1.3f;
                    Parked(Kerb, z - 6.2f); Parked(Kerb, z + 6.4f + 2.4f);
                    Add(c, t => { float u = Smooth(Ramp(t, go, go + 2.4f)); return (V(Mathf.Lerp(Kerb, Lane, u), 0.02f, z + Run(t, go, 0, 2.3f, _v0 + 1f)), -14f * Mathf.Sin(u * Mathf.PI)); });
                    Blink(c, -1, t0, go + 2.6f); free = tb + 4.6f; _slow.Add(new Slow { T = tb, A = brake, V = 4.5f, R = free }); _noPark.Add((z - 14f, z + 60f)); w = 3.8f; break;
                }
                case "sideroad":
                {
                    float z = Z(tb) + StopDist(brake, 4f) + 12f; SideRoad(z); var c = Car("sedan");
                    Add(c, t =>
                    {
                        if (t < t0) return (V(Mathf.Lerp(17f, 7.4f, Smooth(Ramp(t, t0 - 7f, t0 - 3.4f))), 0, z + 1.8f), -90f);
                        float s = Run(t, t0, 0, 2.2f, _v0 + 1f), arc = 7.6f, u = Mathf.Clamp01(s / arc);
                        if (s >= arc) return (V(Lane, 0, z + 7.3f + s - arc), 0f);
                        var a = V(7.4f, 0, z + 1.8f); var b = V(Lane, 0, z + 1.8f); var d = V(Lane, 0, z + 7.3f);
                        return ((1 - u) * (1 - u) * a + 2 * u * (1 - u) * b + u * u * d, Mathf.Lerp(-90f, 0f, Smooth(u)));
                    });
                    free = tb + 5f; _slow.Add(new Slow { T = tb, A = brake, V = 3.5f, R = free }); w = 3.8f; break;
                }
                case "turnacross":
                {
                    float z = zStop + 8f; SideRoad(z); var c = Car("taxi"); float zt = z + 7f;
                    Add(c, t =>
                    {
                        if (t < t0) return (V(-Lane, 0, zt + Mathf.Max(0, (t0 - t)) * 7f), 180f);
                        float s = Run(t, t0, 3.5f, 1.4f, 8f), arc = 11f, u = Mathf.Clamp01(s / arc);
                        if (s >= arc) return (V(5.8f + s - arc, 0, z - 1.8f), 90f);
                        var a = V(-Lane, 0, zt); var b = V(-Lane, 0, z - 1.8f); var d = V(5.8f, 0, z - 1.8f);
                        return ((1 - u) * (1 - u) * a + 2 * u * (1 - u) * b + u * u * d, Mathf.Lerp(180f, 90f, Smooth(u)));
                    });
                    Blink(c, -1, t0 - 2.5f, t0 + 3f);
                    Stop(0.5f); _noOncoming.Add((t0 - 9f, free + 3f)); w = 3.4f; break;
                }
                case "bus":
                {
                    float z = zStop + 6.5f; var b = Build.Group("Bus", _world, V(5.15f, 0, z - 5.6f)).transform; BusModel(b);
                    var p = Person();
                    Add(p, t => { float a = Ramp(t, t0, t0 + 6f); return (V(Mathf.Lerp(5.4f, -5.8f, a), 0.05f, z + 0.9f), -90); }, true, t0 - 1f);
                    foreach (var k in new[] { 0f, 1.1f, 2f }) { var q = Person(); q.localPosition = V(7f + k * 0.2f, 0.17f, z - 4f - k); }
                    Stop(Mathf.Max(0.5f, t0 + 5.2f - tb - stopT)); _noPark.Add((z - 26f, z + 12f)); _noOncoming.Add((t0 - 5f, free + 2f)); break;
                }
                case "door":
                {
                    float z = Z(tb) + StopDist(brake, 5f) + 9f; Parked(Kerb - 0.25f, z, 0, "sedan"); Parked(Kerb, z + 6f); Parked(Kerb, z - 6f);
                    var hinge = Build.Group("Door", _world, V(Kerb - 1.15f, 0.72f, z + 0.75f)).transform; Build.Box(hinge, V(0, 0, -0.55f), V(0.07f, 0.75f, 1.1f), Theme.Hex("B4232A"), 0.6f); Build.Box(hinge, V(0, 0.55f, -0.55f), V(0.05f, 0.4f, 0.95f), Theme.Hex("23303F"), 0.9f);
                    Add(hinge, t => (V(Kerb - 1.15f, 0.72f, z + 0.75f), 72f * Smooth(Ramp(t, t0, t0 + 0.9f)) * (1 - Smooth(Ramp(t, t0 + 5.5f, t0 + 6.3f)))));
                    var p = Person(); Add(p, t => (V(Mathf.Lerp(3.7f, 2.9f, Ramp(t, t0 + 1.2f, t0 + 2.2f)), 0.02f, z - 0.6f - 3f * Ramp(t, t0 + 2.6f, t0 + 6f)), Ramp(t, t0 + 2.6f, t0 + 2.9f) * 180 - 90), true, t0 + 1f);
                    free = tb + 3.8f; _slow.Add(new Slow { T = tb, A = brake, V = 5f, R = free }); _steer.Add((tb + 0.4f, 0.2f, tb + 4.6f)); _noPark.Add((z - 14f, z + 14f)); _noOncoming.Add((t0 - 4f, free + 4f)); w = 3.6f; break;
                }
                case "cyclist":
                {
                    float zp = Z(tb) + StopDist(brake, 5f) + 22f, vb = 4.6f; Parked(Kerb - 1f, zp, 0, "van"); var b = Bike();
                    Add(b, t => { float zb = zp - 11f + vb * (t - t0); float u = Smooth(Ramp(t, t0, t0 + 1.5f)) - Smooth(Ramp(t, t0 + 5.2f, t0 + 7f)); return (V(Mathf.Lerp(3.3f, 1.7f, u), 0, zb), t < t0 + 1.5f && t > t0 ? -14 : 0); });
                    free = tb + 6.4f; _slow.Add(new Slow { T = tb, A = brake, V = 4.4f, R = free }); _steer.Add((free + 0.6f, -1.6f, free + 6f)); _noPark.Add((zp - 60f, zp + 60f)); _noOncoming.Add((t0 - 6f, free + 7f)); break;
                }
                case "reverse":
                {
                    float z = zStop + 8f; var c = Car("van"); Build.Box(_world, V(11f, 0.12f, z), V(14f, 0.14f, 3.4f), Theme.Hex("8D8F94"), 0.1f); _keep.Add((z - 4f, z + 4f));
                    Add(c, t => (V(Mathf.Lerp(10.5f, 3.3f, Smooth(Ramp(t, t0, t0 + 4.4f))) + 7f * Smooth(Ramp(t, t0 + 6.4f, t0 + 9f)), 0.05f, z), 90));
                    foreach (var s in new[] { -0.7f, 0.7f }) Lights(c, "FFFFFF", s, -2.18f, t0 - 0.4f, t0 + 5f, false, 0.8f, 0.26f);
                    Stop(Mathf.Max(0.5f, t0 + 8f - tb - stopT)); _noPark.Add((z - 12f, z + 12f)); break;
                }
                case "overtake":
                {
                    float d = 205f, z0 = Z(t0) + d; var lorry = Car("truck"); lorry.localScale = Vector3.one * 1.7f; var c = Car("sedan-sports");
                    Add(lorry, t => (V(-2.1f, 0, z0 + 2f - 15f * (t - t0)), 180), false, t0 - 9f); 
                    Add(c, t => { float u = Smooth(Ramp(t, t0, t0 + 1.4f)) - Smooth(Ramp(t, t0 + 4.4f, t0 + 5.8f)); float zc = t < t0 ? z0 + 13f - 15f * (t - t0) : z0 + 13f - 15f * (t - t0) - Run(t, t0, 0, 4.5f, 9.5f); return (V(Mathf.Lerp(-2f, 1.9f, u), 0, zc), 180 + (t > t0 && t < t0 + 1.4f ? 7 : t > t0 + 4.4f && t < t0 + 5.8f ? -7 : 0)); }, false, t0 - 9f);
                    foreach (var s in new[] { -0.6f, 0.6f }) Lights(c, "FFF7D6", s, 2.16f, -1, 999, false, 0.7f, 0.26f);
                    free = t0 + 6.4f; _slow.Add(new Slow { T = tb, A = 4.5f, V = 8f, R = free }); _noOncoming.Add((t0 - 12f, free + 6f)); w = 4f; break;
                }
                case "sheep":
                {
                    float z = zStop + 7f;
                    for (int k = 0; k < 4; k++)
                    {
                        int kk = k; var g = Build.Group("Sheep", _world, Vector3.zero).transform; Sheep(g); float zz = z + k * 1.5f, st = t0 + k * 0.8f;
                        Add(g, t => (V(Mathf.Lerp(8f + kk, -11f, Ramp(t, st - 1.8f, st + 8f)), 0, zz + Mathf.Sin(t * 1.3f + kk) * 0.3f), -90), true);
                    }
                    Stop(Mathf.Max(0.5f, t0 + 9f - tb - stopT)); _noOncoming.Add((t0 - 5f, free + 2f)); break;
                }
                case "obstruct":
                {
                    float z = Z(tb) + StopDist(4.5f, 6f) + 42f; Parked(-2.6f, z, 180, "delivery"); for (int k = 0; k < 4; k++) if (Models.Spawn("Roads", "construction-cone", _world, V(-3.4f + k * 0.8f, 0, z + 7f + (3 - k) * 0.9f), 0, 0.8f, true) == null) Build.Box(_world, V(-3.4f + k * 0.8f, 0.4f, z + 8f), V(0.3f, 0.8f, 0.3f), Theme.Hex("F97316"));
                    var c = Car("van");
                    Add(c, t => { float zz = z + 17f - 9f * (t - t0); float u = Smooth(Ramp(t, t0, t0 + 1.5f)) - Smooth(Ramp(t, t0 + 3.4f, t0 + 5f)); return (V(Mathf.Lerp(-2f, 1.7f, u), 0, zz), 180 + (t > t0 && t < t0 + 1.5f ? 9 : t > t0 + 3.4f && t < t0 + 5f ? -9 : 0)); }, false, t0 - 14f);
                    free = t0 + 5.2f; _slow.Add(new Slow { T = tb, A = 4.5f, V = 5f, R = free }); _noOncoming.Add((t0 - 14f, free + 8f)); w = 4f; break;
                }
                case "merge":
                {
                    var c = Car("suv"); float rel(float t) => t < t0 ? Mathf.Lerp(-14f, 11f, Smooth(Ramp(t, t0 - 9f, t0))) : 11f + 1.2f * (t - t0);
                    float zb = Z(t0);
                    Add(c, t => { float u = Smooth(Ramp(t, t0 + 0.7f, t0 + 3f)); return (V(Mathf.Lerp(-1.9f, Lane, u), 0, t < t0 ? Z(t) + rel(t) : zb + 11f + Run(t, t0, _v0, 0.01f, _v0 + 0.3f)), 4f * Mathf.Sin(u * Mathf.PI)); }, false, t0 - 9f);
                    Blink(c, 1, t0, t0 + 3f); free = t0 + 6f; _slow.Add(new Slow { T = tb, A = 3f, V = _v0 - 6f, R = free }); _noOncoming.Add((t0 - 14f, free + 6f)); w = 3.6f; break;
                }
                default: // "brake": the traffic in front slows suddenly
                {
                    float v1 = 5f, z0 = Z(t0) + 52f; free = tb + 9f;
                    for (int k = 0; k < 3; k++)
                        foreach (var x in new[] { Lane, -1.9f })
                        {
                            var c = Car(k == 1 ? "delivery" : null); float off = k * 15f + (x < 0 ? 5f : 0f), xx = x;
                            Add(c, t => { float u = Mathf.Max(0, t - t0 + k * 0.3f), tm = (_v0 - v1) / 7f; float s = t < t0 - k * 0.3f ? _v0 * (t - t0) : u < tm ? _v0 * u - 3.5f * u * u : _v0 * tm - 3.5f * tm * tm + v1 * (u - tm); if (t > free) s += Run(t, free, 0, 2.6f, _v0 - v1); return (V(xx, 0, z0 + off + s), 0); });
                            Brake(c, t0 - k * 0.3f, free); Blink(c, 1, t0 + 1.6f, free); Lights(c, "FFA500", -0.8f, -2.16f, t0 + 1.6f, free, true);
                        }
                    _slow.Add(new Slow { T = tb, A = 6.2f, V = v1, R = free + 0.8f }); _noOncoming.Add((-5f, 200f)); w = 3.4f; break;
                }
            }
            Windows.Add(new HazardWindow { Type = type, T0 = t0, T1 = t0 + w });
            Integrate();
            return free;
        }

        // ---------------------------------------------------------------- ordinary traffic: things to watch that do not become hazards
        void Traffic()
        {
            float end = Z(Length) + 90f;
            if (_biome == Biome.City)
            {
                for (float z = 24f + R(0, 12f); z < end; z += R(9f, 26f))
                {
                    if (!Blocked(_noPark, z) && !Blocked(_keep, z) && _r.NextDouble() < 0.75) Parked(Kerb, z);
                    float z2 = z + R(-4f, 4f); if (!Blocked(_keep, z2) && !Blocked(_noPark, z2) && _r.NextDouble() < 0.5) Parked(-Kerb, z2, 180);
                }
                for (float z = 30f; z < end; z += R(16f, 34f))
                {
                    int s = _r.Next(2) == 0 ? 1 : -1; float z0 = z, dir = _r.Next(2) == 0 ? 1 : -1, sp = R(1f, 1.5f), tz = Z2T(z); if (Blocked(_keep, z)) continue;
                    var p = Person(R(0.9f, 1.05f)); Add(p, t => (V(s * 6.8f, 0.17f, z0 + dir * sp * (t - tz)), dir > 0 ? 0 : 180), true);
                }
            }
            for (float t = R(1f, 4f); t < Length; t += R(4.5f, 9f))
            {
                float tt = t; if (_noOncoming.Any(k => tt > k.a && tt < k.b)) continue;
                var c = Car(); float vo = _biome == Biome.City ? 12f : _biome == Biome.Country ? 20f : _v0 + 5f;
                if (_biome == Biome.Highway) { float zz = Z(tt); Add(c, u => (V(-1.9f, 0, zz + vo * (u - tt)), 0), false, tt - 8f, tt + 14f); }
                else { float zz = Z(tt); Add(c, u => (V(-2.05f, 0, zz - vo * (u - tt)), 180), false, tt - 14f, tt + 3f); foreach (var s in new[] { -0.6f, 0.6f }) Lights(c, "FFF7D6", s, 2.16f, -1, 999, false, 0.7f, 0.22f); }
            }
            float zs = 60f; string sign = _biome == Biome.City ? "limite_30" : "limite_nsl";
            if (_biome != Biome.Highway && !Blocked(_keep, zs)) Build.SignPost(_world, V(4.9f, 0, zs), sign, 1.0f);
        }
        static bool Blocked(List<(float a, float b)> l, float z) => l.Any(k => z > k.a && z < k.b);
        float Z2T(float z) { for (int i = 0; i < _z.Length; i++) if (_z[i] >= z) return i * Dt; return _z.Length * Dt; }

        /// <summary>Points of one clip. Clicking without a break or in a rhythm scores nothing, like at the real test.</summary>
        public static int[] Score(List<HazardWindow> windows, List<float> clicks, out bool cheating)
        {
            cheating = clicks.Count > 14;
            if (clicks.Count >= 6)
            {
                var gaps = new List<float>(); for (int i = 1; i < clicks.Count; i++) gaps.Add(clicks[i] - clicks[i - 1]);
                float m = gaps.Average(), sd = Mathf.Sqrt(gaps.Average(g => (g - m) * (g - m)));
                if (sd < 0.22f * m) cheating = true;
            }
            bool c = cheating;
            return windows.Select(w => c ? 0 : clicks.Select(w.Points).DefaultIfEmpty(0).Max()).ToArray();
        }

        /// <summary>The 14 clips of a mock test: every kind of hazard once, one clip with two hazards (15 in all, 75 points).</summary>
        public static List<string[]> MockClips(System.Random rnd)
        {
            var l = All.OrderBy(_ => rnd.Next()).Select(x => new[] { x }).ToList();
            int i = l.FindIndex(x => City.Contains(x[0]));
            var other = City.Where(x => x != l[i][0]).OrderBy(_ => rnd.Next()).First();
            l[i] = new[] { l[i][0], other };
            return l;
        }
    }
}
