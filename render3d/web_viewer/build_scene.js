// Survey coordinates +X east +Y north +Z up. All distances in mm.
// Mesh batches shared between WebGL and Blender, no second architectural model.
function build(s, dormer = true, garden = true) {
  if (s.annex_side !== "right" || !Boolean(s.version))
    throw Error("Expected version and east annex");
  let {
    levels: L,
    floors: F,
    openings: O,
    roof: R,
    annex: [court, kitchen, dry],
    axes: [[W, , M, E, T], [S, H, N]],
    wall: [ext, part],
    retainingY: Y,
    road,
    terrace: terr,
  } = s;
  let P = F[2].main[1],
    eave = R[0][1],
    ridge = R[1][1],
    peak = R[1][0],
    gate = O.find((o) => o.start > E && o.line === S),
    ch = s.chimney;
  let G = s.landscape,
    palette = {
      frost: "c5d6d7",
      soil: G.soil,
      grass: "7f934e",
      olive: "687c37",
      sprout: "a0bc4b",
      fruit: "dc5b34",
      bamboo: "c6a36c",
      path: "81898b",
      wall: "F2EEE6",
      wood: "8E633A",
      cedar: "bb8550",
      metal: "2C3035",
      iron: "222628",
      tile: "363B40",
      seam: "495054",
      glass: "b6d4dc",
      steel: "a5adb1",
      rock: "938675",
      stone: "b9af9d",
      sand: "d3c6b1",
      floor: "b7a58c",
      road: "938f86",
      linen: "e7dbc4",
      tan: "be8658",
      light: "ffc277",
      dark: "171e23",
      green: "455c25",
      leaf: "729043",
      lime: "9ca953",
      sage: "315333",
      hill: "436649",
      pot: "9d6143",
      blue: "3d5960",
      white: "faf8ef",
    };
  let meshes = {},
    group = "shell",
    seed = 42,
    rand = () =>
      (seed = (Math.imul(1664525, seed) + 1013904223) >>> 0) / 4294967296,
    pick = (a) => a[Math.floor(rand() * a.length)],
    pi = Math.PI;
  function mesh(m, p, f) {
    let b = (meshes[group + "." + m] ??= { v: [], f: [] }),
      n = b.v.length;
    b.v.push(...p);
    for (let face of f) b.f.push(face.map((i) => i + n));
  }
  const faces = [
    [3, 2, 1, 0],
    [4, 5, 6, 7],
    [0, 1, 5, 4],
    [1, 2, 6, 5],
    [2, 3, 7, 6],
    [3, 0, 4, 7],
  ];
  function slope(m, x, y, z, u, v, w, d = 0, h = 0) {
    mesh(
      m,
      [
        [x, y, z],
        [u, y, z + h],
        [u, v, z + d + h],
        [x, v, z + d],
        [x, y, w],
        [u, y, w + h],
        [u, v, w + d + h],
        [x, v, w + d],
      ],
      faces,
    );
  }
  function B(m, x, y, z, u, v, w) {
    if (u > x && v > y && w > z) slope(m, x, y, z, u, v, w);
  }
  const sub = (a, b) => a.map((x, i) => x - b[i]),
    cross = ([a, b, c], [x, y, z]) => [
      b * z - c * y,
      c * x - a * z,
      a * y - b * x,
    ],
    unit = (a) => a.map((x) => x / Math.hypot(...a));
  function rod(m, a, b, r, n = 8, q = r) {
    let d = unit(sub(b, a)),
      u = unit(cross(d, Math.abs(d[2]) > 0.95 ? [1, 0, 0] : [0, 0, 1])),
      v = cross(d, u),
      p = [],
      f = [],
      ix = [];
    for (let j = 0; j < 2; j++)
      for (let i = 0; i < n; i++) {
        let t = (2 * pi * i) / n;
        p.push(
          (j ? b : a).map(
            (x, k) =>
              x + (j ? q : r) * (u[k] * Math.cos(t) + v[k] * Math.sin(t)),
          ),
        );
        if (!j) {
          ix.push(i);
          let h = (i + 1) % n;
          f.push([i, h, n + h, n + i]);
        }
      }
    mesh(m, p, [...f, ix.map((i) => i + n), ix.reverse()]);
  }
  function post(m, x, y, z, w, r, n = 12, q = r) {
    rod(m, [x, y, z], [x, y, w], r, n, q);
  }
  function fence(x, y, u, v, z, h = s.rails, gl = false) {
    let a = Math.min(x, u),
      b = Math.min(y, v),
      c = Math.max(x, u),
      d = Math.max(y, v);
    B("iron", a - 20, b - 20, z + h - 42, c + 20, d + 20, z + h);
    if (gl) B("glass", a - 8, b - 8, z, c + 8, d + 8, z + h - 42);
    else B("iron", a - 16, b - 16, z + 65, c + 16, d + 16, z + 95);
    let n = Math.ceil((c - a + d - b) / (gl ? 1150 : 120));
    for (let i = 0; i <= n; i++) {
      let X = a + ((c - a) * i) / n,
        Y = b + ((d - b) * i) / n,
        r = i % 9 ? 10 : 19;
      B("iron", X - r, Y - r, z, X + r, Y + r, z + h);
    }
  }
  const vertical = (o) => ["V", "E", "W"].includes(o.face);
  function cut(rect, holes, emit) {
    let pieces = [rect];
    for (let [a, b, c, d] of holes)
      pieces = pieces.flatMap(([x, y, u, v]) =>
        a >= u || c <= x || b >= v || d <= y
          ? [[x, y, u, v]]
          : [
              [x, y, a, v],
              [c, y, u, v],
              [Math.max(x, a), y, Math.min(c, u), b],
              [Math.max(x, a), d, Math.min(c, u), v],
            ].filter(([l, r, h, k]) => h > l && k > r),
      );
    for (let p of pieces) emit(...p);
  }
  let audit = {
    openings: [],
    stairs: [],
    columns: [],
    slabs: [],
    walls: [],
    bridges: s.bridges,
  };
  function slab(rect, z, d, holes = []) {
    cut(
      rect,
      holes.concat(
        O.filter((o) => o.stair && o.bottom < z && o.top > z - d).map((o) => [
          o.start,
          o.line - ext,
          o.end,
          o.line,
        ]),
      ),
      (x, y, u, v) => {
        B("floor", x, y, z - d, u, v, z);
        audit.slabs.push([x, y, z - d, u, v, z]);
      },
    );
  }
  function stone(x, y, z, u, w, row = 140) {
    let old = group;
    group = "detail";
    for (let b = z; b < w; b += row)
      for (let a = x; a < u;) {
        let c = Math.min(u, a + row * (1.1 + rand() * 3));
        B(
          pick(["stone", "sand", "rock", "stone"]),
          a,
          y - 15 - rand() * 20,
          b,
          c - 5,
          y + 1,
          Math.min(b + row - 6, w),
        );
        a = c;
      }
    group = old;
  }
  let made = new Set();
  for (let [j, f] of F.entries()) {
    let z = L[j],
      top = L[j + 1] ?? eave;
    group = "floor" + j;
    if (!j) slab([W, S, E, N], z, s.slab);
    else if (j === 4) {
      slab([W, P, E, H], terr, s.depthBuild[j - 1]);
      slab([W, H, E, N], z, s.depthBuild[j - 1], [s.stairs_opening]);
    } else
      slab(f.main, z, s.depthBuild[j - 1], [
        s.stairs_opening,
        ...(j === 1 ? [[M, S, E, H]] : []),
      ]);
    if (j < 3)
      slab([E, H, T, N], s.annex[j], j === 2 ? s.terraceBuild : s.storeBuild);
    if (!j) slab([E, S, T, H], court, s.slab);
    for (let [x, y, u, v] of f.columns) {
      let a = x >= E;
      let rect = [x, y, a ? s.annex[j] : z, u, v, a ? s.annex[j + 1] : top];
      audit.columns.push(rect);
      B("wall", ...rect);
    }
    for (let [x, y, u, v] of f.walls) {
      let V = x === u,
        p = V ? x : y,
        a = Math.min(V ? y : x, V ? v : u),
        b = Math.max(V ? y : x, V ? v : u);
      let annex = V ? p === T : a >= E,
        yard = annex && (V ? b <= H : p === S),
        tv = !V && !j && a === s.tv[0] && b === s.tv[2];
      let lo = annex ? s.annex[j] : z,
        hi = yard
          ? gate.top
          : annex
            ? s.annex[j + 1]
            : tv
              ? s.rails * 1.45
              : top;
      let l = p - part / 2,
        r = p + part / 2;
      if (
        (V && p === W) ||
        (!V && (p === P || p === S || (p === H && (annex || j === 4))))
      ) {
        l = p;
        r = p + ext;
      }
      if ((V && p === T) || (!V && p === N) || (V && p === E && j >= 2)) {
        l = p - ext;
        r = p;
      }
      if (V && p === E && j === 1) {
        l = p - ext / 2;
        r = p + ext / 2;
      }
      if (V && p === s.stairs_opening[2]) {
        l = p;
        r = p + part;
      }
      if (V && p === E && j === 0) lo = court;
      const draw = (m, A, Z, C, U, d = l, h = r) =>
        V ? B(m, d, A, Z, h, C, U) : B(m, A, d, Z, C, h, U);
      let openings = O.filter(
        (o) =>
          vertical(o) === V &&
          o.line === p &&
          o.start >= a &&
          o.end <= b &&
          o.bottom < hi &&
          o.top > lo,
      );
      let holes = openings.map((o) => [o.start, o.bottom, o.end, o.top]);
      if (j === 1 && !V && p === N && annex) {
        const [sx, sy, sz] = s.smoke.route[0],
          r = s.smoke.diameter / 2;
        holes.push([sx - r, sz - r, sx + r, sz + r]);
      }
      cut([a, lo, b, hi], holes, (A, Z, C, U) => {
        let frontStone = !V && p === S && !j && !annex;
        if (frontStone && A < M && C > M) {
          draw("rock", A, Z, M, U);
          stone(A, p, Z, M, U);
          audit.walls.push([V, p, A, Z, M, U, l, r]);
          A = M;
        }
        let rock = frontStone && C <= M;
        draw(tv ? "wood" : rock ? "rock" : "wall", A, Z, C, U);
        if (!rock && !tv) {
          let face =
            (V && p === W) ||
            (!V && [P, S, H].includes(p) && (p !== H || annex || j === 4))
              ? -1
              : (V && (p === T || p === E)) || (!V && p === N)
                ? 1
                : 0;
          if (face)
            draw(
              "wall",
              A,
              Z,
              C,
              U,
              face < 0 ? l - 1.2 : r + 0.2,
              face < 0 ? l - 0.2 : r + 1.2,
            );
        }
        audit.walls.push([V, p, A, Z, C, U, l, r]);
        if (rock) stone(A, p, Z, C, U);
      });
      if (yard) draw("tile", a, hi, b, hi + 85, l - 45, r + 45);
      for (let o of openings) {
        if (made.has(o)) continue;
        made.add(o);
        audit.openings.push(o);
        let { start: A, end: C, bottom: Z, top: U, kind: k } = o,
          mid = (l + r) / 2,
          solid = k === "swing" && o.face !== "E",
          m = solid ? (o.face === "S" ? "metal" : "wood") : "glass";
        let n =
          o.divisions ||
          (o.bedroom && o.face === "S") ||
          (o.face === "S" && p === P)
            ? 3
            : k === "in_frame_sliding"
              ? 4
              : (o.leaves ?? (C - A > 1250 ? 2 : 1));
        let open = V && p === E && j === 0;
        let frame = (aa, zz, cc, uu) =>
          draw("metal", aa, zz, cc, uu, mid - 46, mid + 46);
        if (o.face === "N" && o.f === 2 && solid && A > E) {
          frame(A, Z, A + 30, U);
          frame(C - 30, Z, C, U);
          frame(A, U - 40, C, U);
          B("wood", C - 35, N, Z, C, N + (C - A), U - 40);
          B(
            "metal",
            C - 75,
            N + C - A - 105,
            Z + 875,
            C + 18,
            N + C - A - 86,
            Z + 1080,
          );
          continue;
        }
        if (o.face === "W") {
          draw(o.frosted ? "frost" : "glass", A, Z, C, U, mid - 9, mid + 9);
          for (let a of [A, C - 62]) frame(a, Z, a + 62, U);
          for (let z of [Z, U - 62]) frame(A, z, C, z + 62);
          if (!o.frosted) frame((A + C) / 2 - 25, Z, (A + C) / 2 + 25, U);
          continue;
        }
        if (o.line === 2400 && o.f === 3 && o.face === "V") {
          let edge = p + (o.side * part) / 2,
            tip = edge + o.side * (C - A);
          B("wood", Math.min(edge, tip), A, Z, Math.max(edge, tip), A + 34, U);
          continue;
        }
        if (o.type === "侧门") {
          frame(A, Z, A + 44, U);
          frame(C - 44, Z, C, U);
          frame(A, U - 50, C, U);
          let len = (C - A) / 2;
          for (let y0 of [A, C - 42]) {
            B("metal", l - len, y0, Z + 20, l, y0 + 42, U - 50);
            for (let a = l - len + 36; a < l; a += 65)
              B("iron", a, y0 - 7, Z + 26, a + 6, y0 + 49, U - 65);
            B(
              "cedar",
              l - len + 50,
              y0 - 24,
              Z + 775,
              l - len + 73,
              y0 + 66,
              Z + 1170,
            );
          }
          continue;
        }
        if (o.frame) {
          let t = o.frame,
            q = U - o.transom;
          draw("glass", A, Z, C, U, mid - 9, mid + 9);
          frame(A, Z, C, Z + t);
          frame(A, U - t, C, U);
          frame(A, Z, A + t, U);
          frame(C - t, Z, C, U);
          for (let i = 1; i < n; i++) {
            let X = A + ((C - A) * i) / n;
            frame(X - 30, Z, X + 30, U);
          }
          frame(A, q - 27, C, q + 27);
          for (let i of [0, 2]) {
            let x = A + (i * (C - A)) / 3 + (i ? 42 : t + 8),
              u = A + ((i + 1) * (C - A)) / 3 - (i ? t + 8 : 42);
            for (let a of [x, u - 24])
              draw("metal", a, Z + t + 8, a + 24, q - 33, mid - 54, mid - 12);
            for (let z0 of [Z + t + 8, q - 57])
              draw("metal", x, z0, u, z0 + 24, mid - 54, mid - 12);
          }
          if (o.f === 2)
            draw("wood", A - 94, U, C + 94, U + 105, l - 115, l + 20);
          else {
            let [x, u, h, b] = s.loft_band;
            draw("wood", x, h - b / 2, u, h + b / 2, l - 92, l + 8);
          }
          continue;
        }
        if (!open) draw(m, A, Z, C, U, mid - 9, mid + 9);
        else draw(m, C - (C - A) / n, Z, C, U, mid - 9, mid + 9);
        frame(A, Z, C, Z + 42);
        frame(A, U - 52, C, U);
        for (let i = 0; i <= n; i++) {
          let t = A + ((C - A) * i) / n;
          if (!open || i !== 1)
            frame(Math.max(A, t - 24), Z, Math.min(t + 24, C), U);
        }
        if (solid) {
          for (let t = A + 95; t < C; t += 92)
            draw("iron", t, Z + 65, t + 6, U - 65, mid - 19, mid - 8);
          for (let t of [(A + C) / 2 - 72, (A + C) / 2 + 72])
            draw("cedar", t, Z + 700, t + 26, Z + 1510, mid - 95, mid - 12);
        }
        if (o.face === "S" && !solid)
          draw("wood", A - 94, U, C + 94, U + 105, l - 115, l + 20);
        if (!solid && o.face === "S" && o.f >= 3)
          for (let t of [A + 60, C - 390])
            for (let i = 0; i < 8; i++)
              draw(
                "linen",
                t + i * 44,
                Z,
                t + i * 44 + 46,
                U,
                r + 60 + 24 * (i % 2),
                r + 110,
              );
      }
    }
    if (j >= 2) {
      B("wood", W, P - 16, z - 245, E, P + 50, z - 40);
      B("metal", W, P - 32, z - 45, E, P + 65, z);
    }
    for (let [x, y, u, v] of f.rails) {
      let D = x >= E && u >= E && j === 2 ? dry : j === 4 ? terr : z;
      if (y === P && v === P) y = v = P + 20;
      fence(x, y, u, v, D, s.rails, j === 1);
    }
    if (j < 4) {
      let [a, b, c, d] = s.stairs_opening,
        n = s.risers[j] / 2,
        h = (top - z) / (2 * n),
        g = s.going[j],
        end = b + (n - 1) * g;
      audit.stairs.push([a, b, c, d, n, h, g, end]);
      B("floor", a, end, z + n * h - s.slab, c, d, z + n * h);
      for (let i = 0; i < n - 1; i++)
        for (let r = 0; r < 2; r++) {
          let X = r ? a : c - s.flight,
            Z = r ? top - (i + 1) * h : z + (i + 1) * h;
          B("wood", X, b + i * g, Z - h - 50, X + s.flight, b + (i + 1) * g, Z);
        }
    }
  }
  if (made.size !== O.length)
    throw Error(JSON.stringify(O.filter((o) => !made.has(o))));
  group = "roof";
  function gable(x, u, y, v, z, w) {
    let k = (y + v) / 2;
    for (let X of [x, u])
      mesh(
        "wall",
        [
          [X, y, z],
          [X, k, w],
          [X, v, z],
        ],
        [X === x ? [0, 1, 2] : [2, 1, 0]],
      );
    slope("tile", x, y, z - s.roofBuild, u, k, z, w - z);
    slope("tile", x, k, w - s.roofBuild, u, v, w, z - w);
    group = "detail";
    for (let X = x + 56; X < u; X += 145)
      for (let b of [y, v]) rod("seam", [X, b, z], [X, k, w], 42, 8);
    for (let i = 1; i < 12; i++)
      for (let b of [y, v])
        rod(
          "tile",
          [x, b + ((k - b) * i) / 12, z + ((w - z) * i) / 12],
          [u, b + ((k - b) * i) / 12, z + ((w - z) * i) / 12],
          23,
        );
    rod("tile", [x, k, w], [u, k, w], 85, 16);
    group = "roof";
  }
  gable(W, E, H, N, eave, ridge);
  if (dormer) {
    let x = s.dormer.center,
      D = s.dormer.width / 2,
      y = H + 165,
      h = eave + 400;
    B("wood", x - D, y, eave, x + D, y + 760, h);
    mesh(
      "cedar",
      [
        [x - D, y, h],
        [x + D, y, h],
        [x, y, h + 420],
        [x - D, y + 750, h],
        [x + D, y + 750, h],
        [x, y + 750, h + 420],
      ],
      [
        [0, 1, 2],
        [3, 5, 4],
        [0, 2, 5, 3],
        [2, 1, 4, 5],
        [0, 3, 4, 1],
      ],
    );
    for (let t of [-1, 1]) {
      rod("tile", [x, y - 100, h + 480], [x + (D + 90) * t, y - 100, h], 65);
      slope(
        "tile",
        x + (t < 0 ? -D - 90 : 0),
        y - 100,
        h + (t > 0 ? 400 : -80),
        x + (t > 0 ? D + 90 : 0),
        y + 780,
        h + (t > 0 ? 480 : 0),
        0,
        -480 * t,
      );
    }
    B("glass", x - D * 0.76, y - 14, eave + 90, x + D * 0.76, y, h + 5);
    B("metal", x - 18, y - 22, eave + 70, x + 18, y, h + 10);
  }
  let [, vx, vy] = F[4].mep.find((p) => p[0] === "通");
  post("steel", vx, vy, eave, eave + 550, s.pipe / 2);
  post("metal", vx, vy, eave + 550, eave + 620, s.pipe);
  let [cx, cy, cz] = ch,
    cr = (s.flue_box[2] - s.flue_box[0]) / 2;
  group = "flue";
  let [start, turn, base, cap] = s.smoke.route;
  rod("steel", start, turn, cr, 40);
  rod("steel", turn, base, cr, 40);
  post("steel", cx, cy, base[2], cz - 125, cr, 40);
  post("iron", cx, cy, cz - 180, cz - 65, cr * 0.82);
  post("steel", cx, cy, cz - 90, cz, cr * 1.5, 32, 30);
  for (let z of s.smoke.brackets) {
    B("metal", cx - 115, N, z - 60, cx + 115, N + 38, z + 60);
    post("metal", cx, cy + 6, z - 20, z + 20, cr + 6, 32);
  }
  for (let [x, y, z] of [turn, base]) {
    for (let i = 0; i < 16; i++) {
      let lat = (i) => Math.PI * (i / 16 - 0.5),
        zz = (i) => z + cr * Math.sin(lat(i)),
        rr = (i) => Math.max(0.001, cr * Math.cos(lat(i)));
      post("steel", x, y, zz(i), zz(i + 1), rr(i), 32, rr(i + 1));
    }
  }
  audit.smoke = s.smoke;
  group = "site";
  slope(
    "rock",
    W,
    N,
    s.ditch[0] - 100,
    T,
    Y,
    s.ditch[0],
    0,
    s.ditch[1] - s.ditch[0],
  );
  B("hill", -130000, -120000, -4000, 120000, 120000, -600);
  B("rock", -30000, Y, -500, 40000, Y + 250, road);
  stone(-9000, Y, -350, 23000, road, 330);
  B("road", -30000, Y + 250, road - 380, 40000, Y + 5200, road);
  B("steel", W, Y, road - 50, T, Y + 250, road);
  for (let x = W; x < T; x += 55)
    B("iron", x, Y + 15, road, x + 14, Y + 240, road + 5);
  let last = W;
  for (let [a, b, c, d] of s.bridges) {
    B("stone", a, b, road - 190, c, d, road);
    fence(last, d, a, d, road);
    last = c;
    for (let x of [a, c]) fence(x, b, x, d, road);
    if (a < E) {
      B("glass", a, b, road + 2700, c, d, road + 2740);
      for (let x of [a, (a + c) / 2, c])
        B("metal", x - 35, b, road + 2630, x + 35, d, road + 2710);
      B("metal", a, d - 60, road + 2600, c, d, road + 2750);
      let o = O.find(
        (o) => o.face === "N" && o.f === 2 && o.kind === "swing" && o.start < E,
      );
      B("stone", o.start, N - 20, road, o.end, N + 85, L[1]);
    }
  }
  fence(last, Y, T, Y, road);
  B("road", -45000, -36000, court - 500, 45000, N, court - 12);
  group = "detail";
  for (let a = -12; a < 22; a++)
    for (let i = 0; i < 18; i++) {
      let x = a * 1010 + (i % 2) * 505;
      B(
        pick(["stone", "road", "stone", "stone"]),
        x,
        -(i + 1) * 580,
        court - 20,
        x + 1004,
        -i * 580 - 7,
        court,
      );
    }
  for (let i = 0; i < 8; i++)
    for (let j = 0; j < 10; j++)
      B(
        pick(["sand", "stone", "floor"]),
        E + i * 500,
        j * 500,
        court,
        T - (7 - i) * 500 - 6,
        j * 500 + 494,
        court + 14,
      );
  group = "trim";
  let front = O.find(
    (o) => o.f === 1 && o.line === S && o.kind === "swing" && o.start < M,
  );
  for (let x of [front.start - 275, front.end + 275])
    B("wood", x - 93, P + 155, S, x + 93, P + 340, front.top + 140);
  B(
    "wood",
    front.start - 470,
    P,
    front.top + 95,
    front.end + 470,
    S,
    front.top + 255,
  );
  B(
    "metal",
    front.start - 500,
    P - 20,
    front.top + 255,
    front.end + 500,
    S,
    front.top + 315,
  );
  B("sand", front.start - 490, P, court, front.end + 490, S, L[0]);
  let [ax, ay, bx, by] = s.canopy;
  B("glass", ax, ay, court + 2500, bx, by, court + 2530);
  for (let x = ax; x <= bx; x += 500)
    B("wood", x - 26, ay, court + 2400, x + 26, by, court + 2500);
  B("wood", ax, ay, court + 2300, bx, ay + 110, court + 2450);
  for (let x of [ax + 130, bx - 190])
    B("wood", x, ay, court, x + 115, ay + 115, court + 2400);
  let rain = O.find((o) => o.f === 3 && o.face === "E" && o.kind === "swing");
  B(
    "glass",
    E,
    rain.start - 80,
    rain.top + 80,
    E + 750,
    rain.end + 80,
    rain.top + 115,
  );
  function tea(x, y, z) {
    post("wood", x, y, z, z + 460, 55);
    post("cedar", x, y, z + 460, z + 510, 250, 24);
    for (let X of [x - 620, x + 620]) {
      post("wood", X, y, z, z + 365, 176, 14, 242);
      post("linen", X, y, z + 365, z + 460, 244, 18);
      for (let i = 0; i <= 12; i++) {
        let a = (i * pi) / 12;
        post(
          "cedar",
          X + 241 * Math.cos(a),
          y + 226 * Math.sin(a),
          z + 345,
          z + 580 + 240 * Math.sin(a),
          17,
        );
      }
    }
  }
  for (let j of [2, 3]) {
    tea(M / 2, P / 2, L[j]);
    for (let x of [800, 3100])
      post(
        "light",
        x,
        P / 2,
        L[j + 1] - s.depthBuild[j] - 30,
        L[j + 1] - s.depthBuild[j],
        75,
      );
  }
  group = "interior";
  for (let [j, f] of F.entries())
    for (let [t, x, y, u, v] of f.items) {
      let z = x >= E ? s.annex[j] : j === 4 && y < H ? terr : L[j],
        X = (x + u) / 2,
        A = (y + v) / 2;
      if (t === "柴堆") {
        for (let j = 0; j < 6; j++)
          for (let a = x + 59; a < u - 40; a += 115)
            rod(
              j % 2 ? "wood" : "cedar",
              [a, y, z + 58 + j * 112],
              [a, v, z + 58 + j * 112],
              55,
              10,
            );
        continue;
      }
      if (t === "茶座") {
        tea(X, A, z);
        continue;
      }
      if (t.includes("晾")) {
        for (let b of [y, v]) {
          post("steel", X, b, z, z + 1760, 22);
          rod("steel", [x, b, z + 1750], [u, b, z + 1750], 19);
        }
        for (let a of [x, X, u])
          rod("steel", [a, y, z + 1750], [a, v, z + 1750], 19);
        continue;
      }
      if (t === "沙发") {
        B("tan", x, y, z + 90, u, v, z + 410);
        B("linen", x, y, z + 410, u, y + 170, z + 920);
        for (let i = 0; i < 3; i++)
          B(
            "linen",
            x + ((u - x) * i) / 3 + 8,
            y + 170,
            z + 410,
            x + ((u - x) * (i + 1)) / 3 - 8,
            v,
            z + 545,
          );
        for (let a of [x, u - 150])
          B("tan", a, y, z + 410, a + 150, v, z + 680);
        continue;
      }
      if (t.includes("床")) {
        B("wood", x, y, z, u, v, z + 340);
        B("linen", x, y, z + 340, u, v, z + 560);
        B("tan", x, y, z + 560, x + (u - x) * 0.33, v, z + 600);
        continue;
      }
      let h =
        t.includes("柜") || t === "冰箱" || t === "架" || t === "书架"
          ? 1950
          : t === "茶几" || t === "软垫"
            ? 380
            : t === "椅" || t === "坐榻" || t === "卡座"
              ? 450
              : t.includes("桌")
                ? 750
                : 860;
      let sink = ["盆", "池", "洗台", "水槽"].includes(t);
      if (t.includes("桌") || t.includes("几")) {
        for (let a of [x + 60, u - 60])
          for (let b of [y + 60, v - 60]) post("iron", a, b, z, z + h, 24);
        B("wood", x, y, z + h - 60, u, v, z + h);
        continue;
      }
      B(
        sink
          ? "stone"
          : t === "柴灶"
            ? "rock"
            : t === "冰箱" || t === "洗烘"
              ? "steel"
              : t === "淋" || t === "厕"
                ? "white"
                : "cedar",
        x,
        y,
        z,
        u,
        v,
        z + h,
      );
      if (sink) {
        B("steel", x + 80, y + 65, z + h, u - 80, v - 65, z + h + 10);
        post("steel", X, v - 55, z + h, z + h + 320, 22);
        rod("steel", [X, v - 55, z + h + 310], [X, A, z + h + 310], 18);
      }
      if (t === "柴灶") {
        for (let [px, py] of s.kitchen.pots) {
          post("dark", px, py, z + h, z + h + 55, 355, 32);
          B("iron", x - 2, py - 140, z + 220, x + 12, py + 140, z + 460);
        }
        B("steel", x, y, z + 1860, u, v, z + 2070);
        rod(
          "steel",
          [start[0], v - cr, z + 2070],
          [start[0], v - cr, start[2]],
          cr,
          32,
        );
        rod("steel", [start[0], v - cr, start[2]], start, cr, 32);
        audit.stove = { fuelX: x, cookX: u, pots: s.kitchen.pots };
      }
      if (t === "燃气") {
        B("steel", x, y, z + 1700, u, v, z + 1900);
        const vent = f.mep.find((a) => a[0] === "风");
        rod(
          "steel",
          [u, vent[2], z + 1800],
          [vent[1] + 15, vent[2], z + 1800],
          s.air / 2,
          24,
        );
        for (let a of [A - 200, A + 200])
          post("iron", X, a, z + h, z + h + 30, 155);
      }
    }
  let [tx, ty, tu] = s.tv;
  B("dark", tx + 160, ty - 50, 620, tu - 160, ty, 1590);
  let [, fx, fy] = F[0].mep.find((a) => a[0] === "扇"),
    fz = L[2] - 720;
  post("metal", fx, fy, fz, L[2], 28);
  post("wood", fx, fy, fz - 60, fz + 65, 130);
  for (let a = 0; a < 6; a += (2 * pi) / 3)
    rod(
      "wood",
      [fx, fy, fz],
      [fx + 740 * Math.cos(a), fy + 740 * Math.sin(a), fz],
      62,
      5,
    );
  for (let x of [M + 650, E - 700]) {
    post("iron", x, H - 950, fz - 810, fz, 9);
    post("light", x, H - 950, fz - 900, fz - 650, 136, 16, 38);
  }
  for (let i = 0; i < 12; i++)
    rod(
      "blue",
      [M - 1400 + i * 98, H - 1390, terr + 125],
      [M - 1400 + i * 98, H - 530, terr + 900],
      43,
    );
  rod(
    "steel",
    [M - 1560, H - 530, terr + 1000],
    [M - 160, H - 530, terr + 1000],
    180,
    18,
  );
  for (let x of [M - 1460, M - 280])
    post("iron", x, H - 530, terr, terr + 1010, 20);
  for (let y of [1450, 2960])
    for (let x of y === 1450 ? [9700] : [9280, 10120])
      rod("dark", [x - 65, y, 120], [x + 65, y, 120], 265, 16);
  B("blue", 9170, 2170, 350, 10230, 3420, 510);
  for (let x of [9170, 10180]) B("blue", x, 2170, 490, x + 50, 3420, 860);
  B("dark", 9420, 1790, 510, 9980, 2120, 640);
  post("steel", 9700, 1450, 140, 900, 39);
  rod("iron", [9350, 1450, 900], [10050, 1450, 900], 27);
  group = "greenery";
  function plant(x, y, z, h, pot = true) {
    if (pot) {
      post("pot", x, y, z, z + h * 0.31, h * 0.135, 16, h * 0.18);
      z += h * 0.3;
    }
    for (let j = 0; j < 28; j++) {
      let a = rand() * pi * 2,
        l = h * (0.2 + rand() * 0.6),
        r = (h - l) * 0.48;
      let X = x + r * Math.sin(a),
        A = y + r * Math.cos(a),
        b = h * 0.08;
      mesh(
        pick(["leaf", "sage", "green", "lime"]),
        [
          [x, y, z],
          [X + b * Math.cos(a), A - b * Math.sin(a), z + l * 0.7],
          [X + r * Math.sin(a), A + r * Math.cos(a), z + l],
          [X - b * Math.cos(a), A + b * Math.sin(a), z + l * 0.7],
          [X, A, z + l * 0.78],
        ],
        [
          [0, 1, 4],
          [1, 2, 4],
          [2, 3, 4],
          [3, 0, 4],
        ],
      );
    }
  }
  for (let z of L.slice(2, 4))
    for (let x of [405, 3580]) plant(x, -510, z, 860);
  for (let p of [
    [450, -400, terr],
    [S + 310, 3450, terr],
    [E - 470, -440, terr],
    [T - 540, H + 600, dry],
    [E + 390, H + 600, dry],
    [E + 350, 580, court],
    [T - 600, 980, court],
    [E - 440, 670, 0],
    [460, -565, 0],
    [M - 460, -540, 0],
  ])
    plant(...p, 1070);
  // Garden, paths and lawn. All plant positions use the same deterministic seed.
  group = "site";
  function oval(m, x, y, z, a, b, c, n = 7) {
    let p = [[x, y, z - c]],
      f = [];
    for (let j = 1; j < 5; j++)
      for (let i = 0; i < n; i++) {
        let t = (2 * pi * (i + 0.24 * j)) / n,
          h = pi * (j / 5 - 0.5),
          r = Math.cos(h) * (0.93 + 0.13 * rand());
        p.push([
          x + a * r * Math.cos(t),
          y + b * r * Math.sin(t),
          z + c * Math.sin(h),
        ]);
        let k = 1 + (j - 1) * n + i,
          u = 1 + (j - 1) * n + ((i + 1) % n);
        f.push(j === 1 ? [0, u, k] : [k - n, u - n, u, k]);
        if (j === 4) f.push([k, u, 4 * n + 1]);
      }
    p.push([x, y, z + c]);
    mesh(m, p, f);
  }
  function patch([x, y, u, v], m, z) {
    B(m, x, y, court - 25, u, v, z);
  }
  patch(G.west, "grass", court + 2);
  group = "garden";
  patch(G.garden, "grass", court + 3);
  B("road", G.west[0], S, court, W, 750, court + 12);
  for (let [x, y, u, v] of [G.path, G.cross]) {
    let hor = u - x > v - y,
      n = Math.ceil((hor ? u - x : v - y) / 770);
    for (let i = 0; i < n; i++) {
      let dx = hor ? (u - x) / n : 0,
        dy = hor ? 0 : (v - y) / n;
      if (!hor && y + i * dy > G.path[1] - 500 && y + i * dy < G.path[3])
        continue;
      B(
        pick(["path", "road", "stone"]),
        x + i * dx + 9,
        y + i * dy + 9,
        court + 3,
        hor ? x + (i + 1) * dx - 9 : u - 9,
        hor ? v - 9 : y + (i + 1) * dy - 9,
        court + 22,
      );
    }
  }
  for (let [x, y, u, v] of G.beds) {
    let h = court + G.edging;
    for (let a of [x, u - 70]) B("wood", a, y, court, a + 70, v, h);
    for (let b of [y, v - 70]) B("cedar", x, b, court, u, b + 70, h);
    patch([x + 70, y + 70, u - 70, v - 70], "soil", h - 28);
    group = "gardenPlants";
    let vine = y > 5400;
    for (let a = x + 265; a < u - 160; a += 412) {
      for (let b = y + 235; b < v - 135; b += 405) {
        let r = 95 + rand() * 60;
        oval(pick(["green", "leaf", "olive"]), a, b, h + 55, r, r, 95, 5);
        oval(
          pick(["sprout", "lime", "leaf"]),
          a,
          b,
          h + 125,
          r * 0.75,
          r * 0.72,
          88,
          5,
        );
        if (vine && b < y + 760) {
          post("bamboo", a, b, h, h + 1420, 18, 6);
          for (let k = 0; k < 6; k++) {
            oval(
              k % 2 ? "green" : "leaf",
              a + 75 * Math.cos(k * 3),
              b,
              h + 210 + k * 195,
              146,
              126,
              139,
              5,
            );
            oval("fruit", a, b - 105, h + 200 + k * 195, 46, 46, 52, 5);
          }
        }
      }
      if (vine)
        rod("bamboo", [a, y + 235, h + 1420], [a, y + 690, h + 1420], 24);
    }
    if (vine)
      for (let b of [y + 235, y + 640])
        rod("bamboo", [x, b, h + 1390], [u, b, h + 1390], 26);
    group = "garden";
  }
  function border(x, y, u, v) {
    let h = court + G.fence,
      n = Math.ceil(Math.hypot(u - x, v - y) / 240);
    for (let i = 0; i <= n; i++)
      post(
        "wood",
        x + ((u - x) * i) / n,
        y + ((v - y) * i) / n,
        court,
        h - rand() * 60,
        i % 5 ? 22 : 39,
        6,
      );
    for (let z of [h - 160, h - 580]) rod("bamboo", [x, y, z], [u, v, z], 32);
  }
  for (let y of [360, 8490]) {
    border(12900, y, 16100, y);
    border(17500, y, 20900, y);
  }
  for (let x of [12900, 20900]) {
    border(x, 360, x, 1460);
    border(x, 2750, x, 8490);
  }
  group = "gardenPlants";
  for (let [x, y, h] of G.trees) {
    post("wood", x, y, court, h * 0.66, 116, 10, 62);
    for (let i = 0; i < 15; i++) {
      let a = i * 2.4,
        r = h * rand() * 0.33,
        X = x + r * Math.cos(a),
        B0 = y + r * Math.sin(a),
        z = h * (0.8 + 0.22 * rand()) - r * 0.37;
      rod("wood", [x, y, h * 0.37], [X, B0, z], 47, 6, 19);
      oval(
        pick(["sage", "green", "olive", "leaf"]),
        X,
        B0,
        z,
        690,
        640,
        620,
        10,
      );
      for (let k = 0; k < 6; k++)
        oval(
          pick(["leaf", "sage", "green", "olive"]),
          X + 510 * Math.cos(k),
          B0 + 490 * Math.sin(k),
          z + rand() * 470,
          365,
          350,
          330,
          6,
        );
    }
  }
  for (let i = 0; i < 42; i++)
    oval(
      pick(["olive", "green", "leaf"]),
      12400 + i * 221,
      -500 + rand() * 250,
      30,
      320,
      300,
      185 + rand() * 250,
    );
  group = "greenery";
  for (let i = 0; i < 38; i++)
    oval(
      pick(["leaf", "green", "olive"]),
      -8200 + rand() * 6500,
      800 + rand() * 9000,
      court + 150,
      340,
      350,
      210 + rand() * 260,
    );
  group = "gardenPlants";
  for (let i = 0; i < 76; i++)
    oval(
      pick(["linen", "tan", "fruit"]),
      12350 + rand() * 9050,
      -565 + rand() * 220,
      390 + rand() * 100,
      60,
      55,
      53,
      5,
    );

  group = "greenery";
  slope("hill", -80000, Y + 5100, road - 2000, 80000, 68000, road, 18500);
  for (let i = 0; i < 370; i++) {
    let x = rand() * 84000 - 42000,
      y = Y + 5800 + rand() * 27000,
      z = road + (y - Y - 5200) * 0.35 - 550,
      h = 5000 + rand() * 8000;
    if (y < 24500 && x > 1500 && x < 21000) continue;
    rod("green", [x, y, z], [x + 300, y, z + h], 68, 5, 20);
    for (let j = 0; j < 25; j++) {
      let a = rand() * pi * 2,
        l = h * (0.54 + 0.46 * rand()),
        r = (h - l) * 0.31 + 410,
        X = x + Math.cos(a) * r,
        A = y + Math.sin(a) * r;
      rod(
        pick(["leaf", "sage", "green", "hill"]),
        [x + 220, y, z + l],
        [X, A, z + l + 1150],
        200,
        4,
        16,
      );
    }
  }
  let angle = (22 * pi) / 180;
  for (let i = 0; i < 105; i++) {
    let x = rand() * 60000 - 30000,
      y = 17400 + rand() * 19500;
    if (x > 1500 && x < 21000 && y < 24500) continue;
    let z = road + (y - 16600) * 0.35;
    for (let j = 0; j < 12; j++) {
      let a = x + rand() * 3000,
        b = y + rand() * 2000,
        h = rand() * 3000;
      post(
        pick(["hill", "sage", "green", "leaf"]),
        a,
        b,
        z - 300,
        z + h + 2100,
        1300,
        7,
        150,
      );
    }
  }
  for (let i = 0; i < 65; i++)
    plant(
      -8500 + rand() * 26000,
      -6800 - rand() * 1500,
      court,
      500 + rand() * 1600,
      false,
    );

  let cameras = [
    [
      "Cam1_Hero_SSE",
      [7300 + 28600 * Math.sin(angle), 3500 - 28600 * Math.cos(angle), 8700],
      [7300, 3500, 7050],
      35,
    ],
    ["Cam2_Front_South", [6000, -25600, 7310], [6000, 0, 7310], 35],
    ["Cam3_Rear_NE_Bridge", [12800, 21100, 16800], [6200, 9500, 7700], 21],
    ["Cam4_Courtyard_Link", [10590, 1930, 1440], [14600, 2300, 910], 18],
    ["Cam5_Aerial_SE", [26900, -15100, 25600], [9100, 4300, 6450], 27],
    ["Cam6_Interior_Loft", [7460, 4480, 1550], [4860, 1370, 2580], 15],
    ["Cam7_West_Facade", [-23800, -6200, 8300], [1700, 4700, 7300], 35],
  ];
  if (!garden)
    for (const k of Object.keys(meshes))
      if (k.startsWith("garden")) delete meshes[k];
  audit.openings.sort((a, b) => O.indexOf(a) - O.indexOf(b));
  return { palette, meshes, cameras, audit };
}
if (typeof module !== "undefined") {
  module.exports = build;
  if (require.main === module)
    console.log(
      JSON.stringify(
        build(
          JSON.parse(require("fs").readFileSync(process.argv[2])),
          process.argv[3] !== "false",
          process.argv[4] !== "false",
        ),
      ),
    );
}
