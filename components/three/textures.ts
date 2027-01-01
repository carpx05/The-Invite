import * as THREE from "three";

// Textures and the reflection environment are drawn in code, so nothing is downloaded.

function canvas(size: number, draw: (g: CanvasRenderingContext2D) => void) {
  const el = document.createElement("canvas");
  el.width = el.height = size;
  draw(el.getContext("2d")!);
  const texture = new THREE.CanvasTexture(el);
  texture.colorSpace = THREE.SRGBColorSpace;
  return texture;
}

/** A seeded generator, so the marble looks the same on every visit. */
function random(seed: number) {
  return () => ((seed = (seed * 16807) % 2147483647) - 1) / 2147483646;
}

export function marbleTexture() {
  const size = 1024;
  const next = random(25);
  const texture = canvas(size, (g) => {
    for (let x = 0; x < 2; x++) {
      for (let y = 0; y < 2; y++) {
        g.fillStyle = (x + y) % 2 ? "#3a1620" : "#b9a58c";
        g.fillRect((x * size) / 2, (y * size) / 2, size / 2, size / 2);
      }
    }
    for (let i = 0; i < 90; i++) {
      let x = next() * size;
      let y = next() * size;
      g.beginPath();
      g.moveTo(x, y);
      for (let s = 0; s < 14; s++) g.lineTo((x += (next() - 0.35) * 60), (y += (next() - 0.5) * 60));
      g.strokeStyle = `rgba(255,240,220,${0.04 + next() * 0.12})`;
      g.lineWidth = 0.5 + next() * 2;
      g.stroke();
    }
    g.strokeStyle = "#b08d57";
    g.lineWidth = 6;
    for (let i = 0; i <= 2; i++) {
      g.strokeRect((i * size) / 2, 0, 0, size);
      g.strokeRect(0, (i * size) / 2, size, 0);
    }
  });
  texture.wrapS = texture.wrapT = THREE.RepeatWrapping;
  texture.repeat.set(6, 6);
  texture.anisotropy = 8;
  return texture;
}

export function glowTexture() {
  return canvas(128, (g) => {
    const gradient = g.createRadialGradient(64, 64, 0, 64, 64, 64);
    gradient.addColorStop(0, "rgba(255,236,190,1)");
    gradient.addColorStop(0.25, "rgba(255,190,100,0.45)");
    gradient.addColorStop(1, "rgba(255,150,60,0)");
    g.fillStyle = gradient;
    g.fillRect(0, 0, 128, 128);
  });
}

/** Warm light panels in a dark room: what the gold and marble reflect. */
export function environment(renderer: THREE.WebGLRenderer) {
  const room = new THREE.Scene();
  room.background = new THREE.Color("#170609");
  const panel = (color: string, strength: number, position: [number, number, number], size: [number, number]) => {
    const mesh = new THREE.Mesh(
      new THREE.PlaneGeometry(...size),
      new THREE.MeshBasicMaterial({ color: new THREE.Color(color).multiplyScalar(strength), side: THREE.DoubleSide }),
    );
    mesh.position.set(...position);
    mesh.lookAt(0, 0, 0);
    room.add(mesh);
  };
  panel("#ffc978", 6, [0, 5, 2], [4, 2]);
  panel("#ff9d4d", 3, [-6, 1, 1], [1.5, 6]);
  panel("#ffe3b0", 3, [6, 2, 3], [1, 5]);
  panel("#8fa0c8", 1, [0, 1, 7], [6, 3]);
  const pmrem = new THREE.PMREMGenerator(renderer);
  const map = pmrem.fromScene(room, 0.04).texture;
  pmrem.dispose();
  return map;
}
