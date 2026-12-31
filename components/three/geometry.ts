import * as THREE from "three";

/** A turned stone pillar with a fluted shaft, built from a height/radius profile. */
export function pillarGeometry(detail: number) {
  const profile: [number, number][] = [
    [0.0, 0], [0.52, 0], [0.52, 0.16], [0.44, 0.2], [0.47, 0.3], [0.36, 0.38], [0.3, 0.52],
    [0.4, 0.66], [0.33, 0.82], [0.27, 0.9], [0.29, 0.96], [0.25, 1.04], // base and urn
    [0.23, 1.6], [0.22, 2.3], [0.2, 3.0], // shaft
    [0.24, 3.06], [0.2, 3.12], [0.27, 3.2], [0.36, 3.36], [0.3, 3.44], [0.46, 3.56], [0.46, 3.68], [0.0, 3.68],
  ];
  const points = profile.map(([r, y]) => new THREE.Vector2(r, y));
  const geometry = new THREE.LatheGeometry(points, Math.round(96 * detail));
  const p = geometry.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const y = p.getY(i);
    const fluted = y > 1.0 && y < 3.02 ? 0.09 : y > 0.38 && y < 0.82 ? 0.07 : 0;
    if (!fluted) continue;
    const angle = Math.atan2(p.getZ(i), p.getX(i));
    const k = 1 - fluted * (1 - Math.abs(Math.sin(angle * 8)));
    p.setX(i, p.getX(i) * k);
    p.setZ(i, p.getZ(i) * k);
  }
  geometry.computeVertexNormals();
  // The first and last columns share positions; average their normals to hide the seam.
  const n = geometry.attributes.normal;
  const last = p.count - points.length;
  const normal = new THREE.Vector3();
  for (let i = 0; i < points.length; i++) {
    normal.set(n.getX(i) + n.getX(last + i), n.getY(i) + n.getY(last + i), n.getZ(i) + n.getZ(last + i)).normalize();
    n.setXYZ(i, normal.x, normal.y, normal.z);
    n.setXYZ(last + i, normal.x, normal.y, normal.z);
  }
  return geometry;
}

/** Points along a pointed, multi-cusped arch, from the left springing point to the right. */
export function cuspedArch(halfWidth: number, spring: number, rise: number, cusps = 4) {
  const side: THREE.Vector2[] = [];
  const start = new THREE.Vector2(-halfWidth, spring);
  const apex = new THREE.Vector2(0, spring + rise);
  const control = new THREE.Vector2(-halfWidth, spring + rise * 0.85);
  const curve = new THREE.QuadraticBezierCurve(start, control, apex);
  for (let i = 0; i < cusps; i++) {
    const a = curve.getPoint(i / cusps);
    const b = curve.getPoint((i + 1) / cusps);
    const mid = a.clone().add(b).multiplyScalar(0.5);
    const out = new THREE.Vector2(-(b.y - a.y), b.x - a.x).normalize(); // away from the opening
    const bulge = mid.add(out.multiplyScalar(a.distanceTo(b) * 0.55));
    side.push(...new THREE.QuadraticBezierCurve(a, bulge, b).getPoints(10).slice(0, -1));
  }
  const right = side.map((v) => new THREE.Vector2(-v.x, v.y)).reverse();
  return [...side, apex, ...right];
}

export function archWall(arch: THREE.Vector2[], halfWidth: number, height: number) {
  const shape = new THREE.Shape();
  shape.moveTo(-halfWidth, 0);
  shape.lineTo(arch[0].x, 0);
  arch.forEach((v) => shape.lineTo(v.x, v.y));
  shape.lineTo(arch[arch.length - 1].x, 0);
  shape.lineTo(halfWidth, 0);
  shape.lineTo(halfWidth, height);
  shape.lineTo(-halfWidth, height);
  return new THREE.ExtrudeGeometry(shape, {
    depth: 0.35, bevelEnabled: true, bevelSize: 0.03, bevelThickness: 0.03, bevelSegments: 2, curveSegments: 8,
  });
}

/** Gold moulding that follows the arch. */
export function archTrim(arch: THREE.Vector2[], radius: number, scale = 1, spring = 0) {
  const points = arch.map((v) => new THREE.Vector3(v.x * scale, spring + (v.y - spring) * scale, 0));
  const curve = new THREE.CatmullRomCurve3(points, false, "catmullrom", 0.05);
  return new THREE.TubeGeometry(curve, 400, radius, 8, false);
}

/** Pierced stone lattice (jali): a panel with rows of star and diamond openings. */
export function jaliGeometry(width: number, height: number, cell = 0.3) {
  const shape = new THREE.Shape();
  shape.moveTo(-width / 2, 0);
  shape.lineTo(width / 2, 0);
  shape.lineTo(width / 2, height);
  shape.lineTo(-width / 2, height);
  const hole = (cx: number, cy: number, points: number, outer: number, inner: number) => {
    const path = new THREE.Path();
    for (let i = 0; i < points * 2; i++) {
      const r = i % 2 ? inner : outer;
      const a = (i / (points * 2)) * Math.PI * 2;
      const x = cx + Math.cos(a) * r;
      const y = cy + Math.sin(a) * r;
      if (i) path.lineTo(x, y);
      else path.moveTo(x, y);
    }
    path.closePath();
    shape.holes.push(path);
  };
  const cols = Math.floor(width / cell);
  const rows = Math.floor(height / cell);
  for (let r = 0; r < rows; r++) {
    for (let c = 0; c < cols; c++) {
      const x = -width / 2 + (width - cols * cell) / 2 + (c + 0.5) * cell;
      const y = (r + 0.5) * cell;
      hole(x, y, 8, cell * 0.4, cell * 0.24);
      if (c < cols - 1 && r < rows - 1) hole(x + cell / 2, y + cell / 2, 4, cell * 0.17, cell * 0.08);
    }
  }
  return new THREE.ExtrudeGeometry(shape, { depth: 0.06, bevelEnabled: false });
}
