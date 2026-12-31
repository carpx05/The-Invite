"use client";

import { useFrame, useThree } from "@react-three/fiber";
import { useEffect, useMemo, useRef } from "react";
import * as THREE from "three";
import type { TIERS } from "@/lib/quality";
import { archTrim, archWall, cuspedArch, jaliGeometry, pillarGeometry } from "./geometry";
import { environment, glowTexture, marbleTexture } from "./textures";

type Settings = (typeof TIERS)[keyof typeof TIERS];

const SPRING = 3.68;

function useAssets(detail: number) {
  const assets = useMemo(() => {
    const arch = cuspedArch(1.55, SPRING, 1.75);
    return {
      pillar: pillarGeometry(detail),
      wall: archWall(arch, 4.6, 7.4),
      trim: archTrim(arch, 0.045),
      innerTrim: archTrim(arch, 0.018, 1.07, SPRING),
      jali: jaliGeometry(3.6, 6, detail < 1 ? 0.4 : 0.3),
      marble: marbleTexture(),
      glow: glowTexture(),
      stone: new THREE.MeshStandardMaterial({ color: "#d9c7a8", roughness: 0.55, metalness: 0.05 }),
      wallStone: new THREE.MeshStandardMaterial({ color: "#5a1a27", roughness: 0.75 }),
      gold: new THREE.MeshStandardMaterial({ color: "#d4ac62", roughness: 0.28, metalness: 1 }),
      screen: new THREE.MeshStandardMaterial({ color: "#2b0d13", roughness: 0.7 }),
    };
  }, [detail]);
  useEffect(() => () => Object.values(assets).forEach((a) => a.dispose()), [assets]);
  return assets;
}

function Architecture({ a, shadows }: { a: ReturnType<typeof useAssets>; shadows: boolean }) {
  const cast = { castShadow: shadows, receiveShadow: shadows };
  return (
    <group>
      <mesh geometry={a.wall} material={a.wallStone} position={[0, 0, -0.5]} {...cast} />
      <mesh geometry={a.trim} material={a.gold} position={[0, 0, -0.1]} />
      <mesh geometry={a.innerTrim} material={a.gold} position={[0, 0, -0.1]} />
      {[-1.55, 1.55].map((x) => (
        <group key={x} position={[x, 0, 0.1]}>
          <mesh geometry={a.pillar} material={a.stone} {...cast} />
          {[0.18, 0.93, 3.08, 3.62].map((y, i) => (
            <mesh key={y} material={a.gold} position={[0, y, 0]} rotation-x={Math.PI / 2}>
              <torusGeometry args={[[0.47, 0.29, 0.23, 0.46][i], 0.022, 8, 48]} />
            </mesh>
          ))}
        </group>
      ))}
      {[-3.7, 3.7].map((x) => (
        <mesh key={x} geometry={a.pillar} material={a.stone} position={[x, 0, 0.5]} {...cast} />
      ))}
      {[5.95, 6.15].map((y) => (
        <mesh key={y} material={a.gold} position={[0, y, -0.1]}>
          <boxGeometry args={[9.2, 0.05, 0.08]} />
        </mesh>
      ))}
      <mesh geometry={a.jali} material={a.screen} position={[0, 0, -1.5]} />
      <mesh position={[0, 3, -1.7]}>
        <planeGeometry args={[4, 6.4]} />
        <meshBasicMaterial color="#e89a45" />
      </mesh>
    </group>
  );
}

function Lantern({ a }: { a: ReturnType<typeof useAssets> }) {
  const crystals = useRef<THREE.InstancedMesh>(null);
  useEffect(() => {
    const mesh = crystals.current!;
    const dummy = new THREE.Object3D();
    let i = 0;
    [[0.34, 0, 18], [0.26, -0.16, 14], [0.16, -0.3, 10], [0.01, -0.46, 1], [0.2, 0.16, 12]].forEach(([r, y, n]) => {
      for (let k = 0; k < n; k++) {
        const angle = (k / n) * Math.PI * 2;
        dummy.position.set(Math.cos(angle) * r, y, Math.sin(angle) * r);
        dummy.scale.set(1, 2.2, 1);
        dummy.updateMatrix();
        mesh.setMatrixAt(i++, dummy.matrix);
      }
    });
    mesh.instanceMatrix.needsUpdate = true;
  }, []);
  return (
    <group position={[0, 4.35, 0.15]}>
      <mesh material={a.gold} position-y={0.75}>
        <cylinderGeometry args={[0.008, 0.008, 1.2]} />
      </mesh>
      <mesh material={a.gold} rotation-x={Math.PI / 2}>
        <torusGeometry args={[0.34, 0.018, 8, 48]} />
      </mesh>
      <instancedMesh ref={crystals} args={[undefined, undefined, 55]}>
        <octahedronGeometry args={[0.028]} />
        <meshStandardMaterial color="#fff2d8" emissive="#ffc97a" emissiveIntensity={0.7} roughness={0.1} metalness={0.3} />
      </instancedMesh>
      <sprite scale={1.7}>
        <spriteMaterial map={a.glow} blending={THREE.AdditiveBlending} depthWrite={false} opacity={0.7} />
      </sprite>
      <pointLight color="#ffc37a" intensity={9} distance={7} />
    </group>
  );
}

function Diyas({ a, still }: { a: ReturnType<typeof useAssets>; still: boolean }) {
  const flames = useRef<THREE.Group>(null);
  useFrame(({ clock }) => {
    if (still) return;
    flames.current?.children.forEach((f, i) => f.scale.setScalar(0.3 + Math.sin(clock.elapsedTime * 7 + i * 2.1) * 0.025));
  });
  const spots: [number, number][] = [[-2.3, 1.0], [-1.2, 1.25], [1.2, 1.25], [2.3, 1.0], [-3.0, 1.7], [3.0, 1.7]];
  return (
    <group>
      {spots.map(([x, z]) => (
        <mesh key={x} material={a.gold} position={[x, 0.05, z]}>
          <cylinderGeometry args={[0.11, 0.06, 0.08, 20]} />
        </mesh>
      ))}
      <group ref={flames}>
        {spots.map(([x, z]) => (
          <sprite key={x} position={[x, 0.17, z]} scale={0.3}>
            <spriteMaterial map={a.glow} blending={THREE.AdditiveBlending} depthWrite={false} />
          </sprite>
        ))}
      </group>
    </group>
  );
}

function Dust({ a, count, still }: { a: ReturnType<typeof useAssets>; count: number; still: boolean }) {
  const points = useRef<THREE.Points>(null);
  const positions = useMemo(() => {
    const out = new Float32Array(count * 3);
    for (let i = 0; i < count; i++) {
      out.set([(Math.random() - 0.5) * 8, Math.random() * 6, Math.random() * 4 - 1], i * 3);
    }
    return out;
  }, [count]);
  useFrame((_, delta) => {
    const p = points.current?.geometry.attributes.position;
    if (still || !p) return;
    for (let i = 0; i < p.count; i++) p.setY(i, (p.getY(i) + delta * 0.06) % 6);
    p.needsUpdate = true;
  });
  return (
    <points ref={points}>
      <bufferGeometry key={count}>
        <bufferAttribute attach="attributes-position" args={[positions, 3]} />
      </bufferGeometry>
      <pointsMaterial map={a.glow} size={0.05} transparent opacity={0.55} blending={THREE.AdditiveBlending} depthWrite={false} />
    </points>
  );
}

/** Keeps the whole arch in frame on portrait and landscape screens. */
function CameraRig({ still }: { still: boolean }) {
  const { camera, size } = useThree();
  useFrame(({ clock, pointer }) => {
    const view = camera as THREE.PerspectiveCamera;
    const aspect = size.width / size.height;
    const tan = Math.tan(THREE.MathUtils.degToRad(view.fov / 2));
    // Far enough to fit 4.3 units across and 7.6 units up.
    const distance = Math.max(4.3 / (2 * tan * aspect), 7.6 / (2 * tan));
    const t = still ? 0 : clock.elapsedTime;
    view.position.set(still ? 0 : pointer.x * 0.35, 2.7 + (still ? 0 : pointer.y * 0.15), distance + Math.sin(t * 0.25) * 0.15);
    view.lookAt(0, 2.45, 0);
  });
  return null;
}

export function PillarBay({ settings, still }: { settings: Settings; still: boolean }) {
  const a = useAssets(settings.segments);
  const { gl, scene } = useThree();

  useEffect(() => {
    const map = environment(gl);
    scene.environment = map;
    return () => {
      scene.environment = null;
      map.dispose();
    };
  }, [gl, scene]);

  return (
    <>
      <color attach="background" args={["#14050a"]} />
      <fog attach="fog" args={["#14050a", 10, 24]} />
      <CameraRig still={still} />
      <hemisphereLight args={["#6b6f93", "#2a0e10", 0.35]} />
      <directionalLight
        position={[3, 7, 6]} intensity={1.1} color="#ffd9a6" castShadow={settings.shadows}
        shadow-mapSize={[1024, 1024]} shadow-bias={-0.0005} shadow-normalBias={0.02}
      />
      <pointLight position={[0, 2.2, -1]} color="#ff9d45" intensity={14} distance={7} />

      <Architecture a={a} shadows={settings.shadows} />
      {/* A mirrored copy under a part-transparent floor reads as polished marble, at low cost. */}
      {settings.reflection && (
        <group scale-y={-1}>
          <Architecture a={a} shadows={false} />
        </group>
      )}
      <mesh rotation-x={-Math.PI / 2} receiveShadow={settings.shadows} renderOrder={-1}>
        <planeGeometry args={[30, 30]} />
        <meshStandardMaterial map={a.marble} roughness={0.2} metalness={0.15} transparent={settings.reflection} opacity={settings.reflection ? 0.82 : 1} />
      </mesh>

      <Lantern a={a} />
      <Diyas a={a} still={still} />
      <Dust a={a} count={settings.particles} still={still} />
    </>
  );
}
