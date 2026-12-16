const $ = (id) => document.getElementById(id),
  T = THREE,
  main = document.querySelector("main"),
  V = (x, y, z) => new T.Vector3(x, y, z),
  r = new T.WebGLRenderer({
    antialias: !location.search.includes("capture"),
    preserveDrawingBuffer: true,
  }),
  c = r.domElement,
  cam = new T.PerspectiveCamera(45, 4 / 3, 0.025, 240),
  scene = new T.Scene();
main.append(c);
cam.up.set(0, 0, 1);
r.shadowMap.enabled = true;
r.shadowMap.type = T.PCFSoftShadowMap;
r.toneMapping = T.ACESFilmicToneMapping;
r.localClippingEnabled = true;
let src,
  data,
  index = 0,
  focus,
  world,
  modes = [],
  dirs = [],
  plane = new T.Plane(V(0, 1, 0), -3.2);
let sun = new T.DirectionalLight(0xffead1, 3),
  sky = new T.HemisphereLight(0xfffcfa, 0xe7c5a2, 1.72);
sky.position.set(0, 0, 1);
sun.castShadow = true;
sun.target.position.set(6, 4, 5);
Object.assign(sun.shadow.camera, {
  left: -16,
  right: 16,
  top: 16,
  bottom: -16,
  near: 0.1,
  far: 90,
});
sun.shadow.mapSize.set(1024, 1024);
sun.shadow.bias = -0.00022;
sun.shadow.normalBias = 0.023;
scene.add(sky, sun, sun.target);
for (let a of [
  [6, 3.3, 3.8],
  [10, 7.4, 4.5],
  [10, 4, 1.9],
  [2, 2, 2],
  [2, 2, 4.6],
  [6, 2, 7.7],
  [6, 2, 10.5],
  [6, 7, 13.3],
]) {
  let p = new T.PointLight(0xffbc72, 8, 7, 2);
  p.position.set(...a);
  scene.add(p);
  dirs.push(p);
}
const cache = {};
function tex(m) {
  if (cache[m]) return cache[m];
  let a = new Uint8Array(256 * 256 * 4),
    seed = 123;
  for (let j = 0; j < 256; j++)
    for (let i = 0; i < 256; i++) {
      let k = (i + j * 256) * 4,
        noise = ((seed = (seed * 16807) % 2147483647) / 2147483647) * 18;
      a[k] =
        a[k + 1] =
        a[k + 2] =
          252 -
          noise -
          (m === "wood" ? Math.sin(0.7 * j + Math.sin(0.1 * i)) * 14 + 15 : 0);
      a[k + 3] = 255;
    }
  let t = new T.DataTexture(a, 256, 256);
  t.needsUpdate = true;
  t.wrapS = t.wrapT = T.RepeatWrapping;
  return (cache[m] = t);
}
function init() {
  if (world) {
    scene.remove(world);
    world.traverse((o) => {
      o.geometry?.dispose();
      o.material?.dispose();
    });
    for (let [a, b] of modes) {
      b.dispose();
    }
  }
  let extras = Object.fromEntries(
    ["kitchen", "flue"]
      .filter((k) => data?.cameras[k])
      .map((k) => [k, data.cameras[k]]),
  );
  modes = [];
  data = build(src, $("dorm").checked, $("garden").checked);
  Object.assign(data.cameras, extras);
  world = new T.Group();
  scene.add(world);
  for (let [key, b] of Object.entries(data.meshes)) {
    let [g, m] = key.split("."),
      geom = new T.BufferGeometry(),
      p = [],
      uv = [];
    for (let f of b.f)
      for (let i = 1; i < f.length - 1; i++)
        for (let ix of [f[0], f[i], f[i + 1]]) {
          let [x, y, z] = b.v[ix].map((a) => a * 0.001);
          p.push(x, y, z);
          uv.push(x + y, z + y * 0.23);
        }
    geom.setAttribute("position", new T.Float32BufferAttribute(p, 3));
    geom.setAttribute("uv", new T.Float32BufferAttribute(uv, 2));
    geom.computeVertexNormals();
    let glass = m === "glass",
      map = ["wood", "wall", "rock", "stone", "sand", "road"].includes(m)
        ? tex(m)
        : null;
    let mat = new T.MeshStandardMaterial({
      color: "#" + data.palette[m],
      side: T.DoubleSide,
      map,
      bumpMap: map,
      bumpScale: 0.002,
      metalness: { metal: 0.55, steel: 0.75, iron: 0.32 }[m] || 0.015,
      roughness:
        { metal: 0.35, glass: 0.08, wood: 0.55, steel: 0.23 }[m] || 0.8,
      transparent: glass,
      opacity: glass ? 0.24 : 1,
      depthWrite: !glass,
      emissive: m === "light" ? 0xffb258 : 0,
    });
    let ob = new T.Mesh(geom, mat);
    ob.receiveShadow = !glass;
    ob.castShadow = !glass && g !== "greenery";
    world.add(ob);
    let clay = new T.MeshBasicMaterial({
      side: T.DoubleSide,
      color: 0xfffef8,
      polygonOffset: true,
      polygonOffsetFactor: 1,
      polygonOffsetUnits: 1,
    });
    let lines;
    if (!["greenery", "gardenPlants", "detail"].includes(g)) {
      lines = new T.LineSegments(
        new T.EdgesGeometry(geom, 26),
        new T.LineBasicMaterial({ color: 0x203034 }),
      );
      world.add(lines);
    }
    modes.push([ob, mat, clay, lines, glass, g]);
  }
  update();
}
function update() {
  let white = $("white").checked,
    cut = $("section").checked,
    cp = cut ? [plane] : [];
  plane.constant = -$("cut").value / 1000;
  $("cut").hidden = !cut;
  for (let [ob, mat, clay, line, glass, g] of modes) {
    ob.visible = !white || (!glass && g !== "greenery");
    ob.material = white ? clay : mat;
    ob.material.clippingPlanes = cp;
    if (line) {
      line.visible = white;
      line.material.clippingPlanes = cp;
    }
  }
  let t = +$("sun").value,
    day = Math.min(1, (19 - t) / 2.8);
  $("clock").textContent =
    String(Math.floor(t)).padStart(2, "0") +
    ":" +
    String((t % 1) * 60).padStart(2, "0");
  sun.position.set(
    6 + Math.cos((t - 7) * 0.29) * 23,
    -12,
    6 + day * (13 + 14 * Math.sin((t - 8) * 0.32)),
  );
  sun.intensity = day * 3.45;
  sky.intensity = 0.16 + day * 1.32;
  sun.color.set(t > 16 ? 0xffaf72 : t < 10 ? 0xffdbad : 0xfff6e8);
  dirs.forEach((p) => (p.intensity = 5 + (1 - day) * 32));
  scene.background = new T.Color(
    white ? 0xffffff : t > 17 ? 0x7886a0 : 0xbfd9e5,
  );
  scene.fog = white ? null : new T.FogExp2(scene.background, 0.0105);
  r.toneMappingExposure = index === 5 ? 1.48 : 1.04;
  paint();
}
let hold = location.search.includes("capture");
function paint() {
  if (focus && !hold) {
    cam.lookAt(focus);
    r.render(scene, cam);
  }
}
function preset(i) {
  index = i;
  let [name, p, t, f] = data.cameras[i];
  focus = V(...t).multiplyScalar(0.001);
  cam.position.copy(V(...p).multiplyScalar(0.001));
  cam.fov = (360 / Math.PI) * Math.atan(13.5 / f);
  cam.updateProjectionMatrix();
  document
    .querySelectorAll("nav button")
    .forEach((b, k) => b.classList.toggle("on", k === i));
  $("msg").textContent = name + "    /    " + f + " mm";
  update();
}
function size() {
  let w = Math.floor(Math.min(main.clientWidth, (main.clientHeight * 4) / 3));
  r.setSize(w, w * 0.75);
  paint();
}
function capture(w) {
  let old = r.getSize(new T.Vector2());
  r.setSize(w, w * 0.75, false);
  paint();
  let url = c.toDataURL("image/png");
  r.setSize(old.x, old.y, false);
  return url;
}
window.shot = (i, wire, w) => {
  $("white").checked = wire;
  hold = true;
  preset(i);
  hold = false;
  return capture(w);
};
$("save").onclick = () => {
  let a = document.createElement("a");
  a.download =
    data.cameras[index][0] + ($("white").checked ? "_Wire" : "") + ".png";
  a.href = capture(4096);
  a.click();
};
$("reset").onclick = () => preset(index);
$("dorm").onchange = $("garden").onchange = init;
for (let k of ["sun", "section", "cut", "white"]) $(k).oninput = update;
window.onresize = size;
c.oncontextmenu = (e) => e.preventDefault();
c.onpointerdown = (e) => c.setPointerCapture(e.pointerId);
c.onpointermove = (e) => {
  if (!e.buttons) return;
  let v = cam.position.clone().sub(focus);
  if (e.buttons === 2) {
    let delta = V(-e.movementX, e.movementY, 0)
      .applyQuaternion(cam.quaternion)
      .multiplyScalar(0.001 * v.length());
    cam.position.add(delta);
    focus.add(delta);
  } else {
    let a = Math.atan2(v.y, v.x) - e.movementX * 0.006,
      h = T.MathUtils.clamp(
        Math.asin(v.z / v.length()) + e.movementY * 0.006,
        -1.51,
        1.51,
      );
    cam.position
      .copy(focus)
      .addScaledVector(
        V(Math.cos(a) * Math.cos(h), Math.sin(a) * Math.cos(h), Math.sin(h)),
        v.length(),
      );
  }
  paint();
};
c.onwheel = (e) => {
  e.preventDefault();
  cam.position
    .sub(focus)
    .multiplyScalar(Math.exp(e.deltaY * 0.001))
    .add(focus);
  paint();
};
(async () => {
  src = window.snapshot || (await (await fetch("../../spec.json")).json());
  [
    "南偏东 · 主视角",
    "正南 · 开间校核",
    "东北 · 后路与双桥",
    "东院 · 菜园小径",
    "东南 · 退台俯瞰",
    "客厅 · 挑空夹层",
    "西立面 · 六扇西窗",
  ].forEach((label, i) => {
    let b = document.createElement("button");
    b.textContent = "0" + (i + 1) + "　" + label;
    b.onclick = () => preset(i);
    document.querySelector("nav").append(b);
  });
  size();
  console.log("size");
  init();
  console.log("init");
  preset(0);
  window.ready = true;
  console.log("ready");
})();

for (const [id, eye, look, f, label] of [
  ["kitchen", [9670, 5290, 4080], [9810, 9110, 3720], 17, "餐厨 · 西添东炒"],
  ["flue", [9510, 13800, 4420], [8290, 10000, 4500], 24, "后桥 · 烟道"],
]) {
  $(id).onclick = () => {
    index = id;
    data.cameras[id] = [label, eye, look, f];
    preset(id);
  };
}
