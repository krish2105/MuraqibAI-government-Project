"use client";

import { Canvas, useFrame, useThree } from "@react-three/fiber";
import { useMemo, useRef } from "react";
import * as THREE from "three";

// -------------------------------------------------------------------------
//  Deterministic node graph — a rotating "attack surface" the guardian watches.
// -------------------------------------------------------------------------
const NODE_COUNT = 46;
const TEAL = new THREE.Color("#2DD4BF");
const SKY = new THREE.Color("#38BDF8");
const CORE = new THREE.Color("#14F1D9");

function seeded(i: number) {
  // Cheap deterministic pseudo-random so the layout is stable across renders.
  const x = Math.sin(i * 127.1) * 43758.5453;
  return x - Math.floor(x);
}

function useGraph() {
  return useMemo(() => {
    const nodes: THREE.Vector3[] = [];
    for (let i = 0; i < NODE_COUNT; i++) {
      const t = i / NODE_COUNT;
      const phi = Math.acos(1 - 2 * t);
      const theta = 2 * Math.PI * i * 0.61803398875; // golden-angle spiral
      const r = 2.6 + seeded(i) * 0.7;
      nodes.push(
        new THREE.Vector3(
          r * Math.sin(phi) * Math.cos(theta),
          r * Math.sin(phi) * Math.sin(theta),
          r * Math.cos(phi)
        )
      );
    }
    // Connect each node to a couple of nearby neighbours.
    const edges: [number, number][] = [];
    for (let i = 0; i < NODE_COUNT; i++) {
      const dists = nodes
        .map((n, j) => ({ j, d: nodes[i].distanceTo(n) }))
        .filter((x) => x.j !== i)
        .sort((a, b) => a.d - b.d);
      for (let k = 0; k < 2; k++) {
        const j = dists[k].j;
        if (!edges.some(([a, b]) => (a === i && b === j) || (a === j && b === i))) {
          edges.push([i, j]);
        }
      }
    }
    return { nodes, edges };
  }, []);
}

function Nodes({ nodes }: { nodes: THREE.Vector3[] }) {
  const ref = useRef<THREE.InstancedMesh>(null);
  const dummy = useMemo(() => new THREE.Object3D(), []);

  useFrame((state) => {
    if (!ref.current) return;
    const t = state.clock.elapsedTime;
    nodes.forEach((n, i) => {
      const pulse = 0.06 + Math.abs(Math.sin(t * 1.4 + i)) * 0.06;
      dummy.position.copy(n);
      dummy.scale.setScalar(pulse);
      dummy.updateMatrix();
      ref.current!.setMatrixAt(i, dummy.matrix);
    });
    ref.current.instanceMatrix.needsUpdate = true;
  });

  return (
    <instancedMesh ref={ref} args={[undefined, undefined, nodes.length]}>
      <icosahedronGeometry args={[1, 1]} />
      <meshStandardMaterial
        color={TEAL}
        emissive={TEAL}
        emissiveIntensity={1.6}
        roughness={0.3}
        metalness={0.4}
      />
    </instancedMesh>
  );
}

function Edges({ nodes, edges }: { nodes: THREE.Vector3[]; edges: [number, number][] }) {
  const geometry = useMemo(() => {
    const positions: number[] = [];
    edges.forEach(([a, b]) => {
      positions.push(nodes[a].x, nodes[a].y, nodes[a].z);
      positions.push(nodes[b].x, nodes[b].y, nodes[b].z);
    });
    const geo = new THREE.BufferGeometry();
    geo.setAttribute("position", new THREE.Float32BufferAttribute(positions, 3));
    return geo;
  }, [nodes, edges]);

  return (
    <lineSegments geometry={geometry}>
      <lineBasicMaterial color={SKY} transparent opacity={0.22} />
    </lineSegments>
  );
}

function Probes({ nodes, edges }: { nodes: THREE.Vector3[]; edges: [number, number][] }) {
  const count = 16;
  const ref = useRef<THREE.InstancedMesh>(null);
  const dummy = useMemo(() => new THREE.Object3D(), []);
  const assign = useMemo(
    () => Array.from({ length: count }, (_, i) => Math.floor(seeded(i * 3.3) * edges.length)),
    [edges.length]
  );

  useFrame((state) => {
    if (!ref.current) return;
    const t = state.clock.elapsedTime;
    for (let i = 0; i < count; i++) {
      const [a, b] = edges[assign[i] % edges.length];
      const p = (Math.sin(t * 0.6 + i * 1.7) + 1) / 2; // 0..1 ping-pong
      const pos = new THREE.Vector3().lerpVectors(nodes[a], nodes[b], p);
      dummy.position.copy(pos);
      dummy.scale.setScalar(0.05);
      dummy.updateMatrix();
      ref.current.setMatrixAt(i, dummy.matrix);
    }
    ref.current.instanceMatrix.needsUpdate = true;
  });

  return (
    <instancedMesh ref={ref} args={[undefined, undefined, count]}>
      <sphereGeometry args={[1, 8, 8]} />
      <meshBasicMaterial color="#FB4E6D" />
    </instancedMesh>
  );
}

function Core() {
  const ref = useRef<THREE.Mesh>(null);
  useFrame((s) => {
    if (ref.current) {
      const k = 1 + Math.sin(s.clock.elapsedTime * 2) * 0.05;
      ref.current.scale.setScalar(k);
    }
  });
  return (
    <mesh ref={ref}>
      <icosahedronGeometry args={[0.7, 2]} />
      <meshStandardMaterial
        color={CORE}
        emissive={CORE}
        emissiveIntensity={2.2}
        roughness={0.1}
        metalness={0.6}
        wireframe
      />
    </mesh>
  );
}

function Rig({ children }: { children: React.ReactNode }) {
  const group = useRef<THREE.Group>(null);
  const { pointer } = useThree();
  useFrame((state, delta) => {
    if (!group.current) return;
    group.current.rotation.y += delta * 0.12;
    // Mouse parallax.
    group.current.rotation.x = THREE.MathUtils.lerp(
      group.current.rotation.x,
      pointer.y * 0.25,
      0.05
    );
    group.current.position.x = THREE.MathUtils.lerp(group.current.position.x, pointer.x * 0.4, 0.05);
  });
  return <group ref={group}>{children}</group>;
}

export default function AttackSurface() {
  const { nodes, edges } = useGraph();
  return (
    <Canvas
      camera={{ position: [0, 0, 8], fov: 55 }}
      dpr={[1, 1.75]}
      gl={{ antialias: true, alpha: true }}
      className="!absolute inset-0"
    >
      <ambientLight intensity={0.5} />
      <pointLight position={[6, 6, 6]} intensity={40} color="#2DD4BF" />
      <pointLight position={[-6, -4, -6]} intensity={30} color="#38BDF8" />
      <Rig>
        <Core />
        <Nodes nodes={nodes} />
        <Edges nodes={nodes} edges={edges} />
        <Probes nodes={nodes} edges={edges} />
      </Rig>
    </Canvas>
  );
}
