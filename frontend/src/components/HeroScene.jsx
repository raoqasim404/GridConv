import { useMemo, useRef, useState, Suspense } from 'react'
import { Canvas, useFrame, useThree } from '@react-three/fiber'
import { RoundedBox, Edges, Float, Grid, Sparkles } from '@react-three/drei'
import * as THREE from 'three'

/* ------------------------------------------------------------------
   A "replica" — a glowing GPU slab with inner compute cells.
   Two replicas exchange gradient packets through the all-reduce ring.
------------------------------------------------------------------ */

const LIME = '#d6f36a'
const VIOLET = '#a99cff'
const CYAN = '#6ee7e0'

function Cells({ color }) {
  const cells = useMemo(() => {
    const out = []
    for (let x = -1; x <= 1; x++) {
      for (let y = -2; y <= 2; y++) {
        out.push({ x: x * 0.34, y: y * 0.32, d: Math.random() })
      }
    }
    return out
  }, [])
  const group = useRef()
  useFrame(({ clock }) => {
    if (!group.current) return
    const t = clock.elapsedTime
    group.current.children.forEach((c, i) => {
      const p = (Math.sin(t * 1.6 + cells[i].d * 8) + 1) / 2
      c.material.opacity = 0.18 + p * 0.62
    })
  })
  return (
    <group ref={group}>
      {cells.map((c, i) => (
        <mesh key={i} position={[c.x, c.y, 0.19]}>
          <planeGeometry args={[0.24, 0.22]} />
          <meshBasicMaterial color={color} transparent opacity={0.3} toneMapped={false} />
        </mesh>
      ))}
    </group>
  )
}

function Replica({ position, color, flip = 1, label }) {
  const root = useRef()
  useFrame(({ clock }) => {
    if (!root.current) return
    const t = clock.elapsedTime
    root.current.position.y = position[1] + Math.sin(t * 0.7 + flip) * 0.09
    root.current.rotation.y = Math.sin(t * 0.35) * 0.18 + flip * 0.06
    root.current.rotation.z = Math.sin(t * 0.5 + flip) * 0.02
  })

  return (
    <group ref={root} position={position}>
      <RoundedBox args={[1.22, 2.16, 0.3]} radius={0.09} smoothness={5} castShadow>
        <meshStandardMaterial color="#0d0f16" metalness={0.92} roughness={0.3} envMapIntensity={0.6} />
        <Edges scale={1.006} threshold={22}>
          <lineBasicMaterial color={color} transparent opacity={0.85} toneMapped={false} />
        </Edges>
      </RoundedBox>

      {/* inner cell matrix */}
      <Cells color={color} />

      {/* bezel frame */}
      <mesh position={[0, 0, 0.16]}>
        <ringGeometry args={[0.34, 0.36, 48]} />
        <meshBasicMaterial color={color} transparent opacity={0.45} toneMapped={false} />
      </mesh>

      {/* core light */}
      <pointLight position={[0, 0, 0.9]} color={color} intensity={3.4} distance={5} decay={2} />
      <mesh position={[0, 1.2, 0.012]}>
        <planeGeometry args={[1.22, 0.02]} />
        <meshBasicMaterial color={color} toneMapped={false} />
      </mesh>

      {/* status LEDs */}
      {[-0.36, -0.12, 0.12, 0.36].map((x, i) => (
        <mesh key={i} position={[x, -1.28, 0.16]}>
          <circleGeometry args={[0.026, 12]} />
          <meshBasicMaterial color={i === 0 ? LIME : '#3d4457'} toneMapped={false} />
        </mesh>
      ))}
    </group>
  )
}

/* Gradient packets flowing along arcs between the two replicas. */
function AllReduceFlow({ from = [-2.15, 0.1, 0], to = [2.15, 0.1, 0] }) {
  const COUNT = 64
  const pointsRef = useRef()
  const curves = useMemo(() => {
    const list = []
    for (let i = 0; i < 4; i++) {
      const lift = 0.55 + i * 0.24
      list.push(
        new THREE.CatmullRomCurve3([
          new THREE.Vector3(from[0], from[1] + i * 0.1, from[2]),
          new THREE.Vector3(from[0] * 0.55, from[1] + lift * 1.5, 0.55 + i * 0.1),
          new THREE.Vector3(0, from[1] + lift * 1.9, 0.3),
          new THREE.Vector3(to[0] * 0.55, to[1] + lift * 1.5, 0.55 + i * 0.1),
          new THREE.Vector3(to[0], to[1] + i * 0.1, to[2]),
        ])
      )
    }
    return list
  }, [from, to])

  const data = useMemo(
    () =>
      Array.from({ length: COUNT }, (_, i) => ({
        curve: i % 4,
        t: Math.random(),
        speed: 0.12 + Math.random() * 0.16,
        lane: (Math.random() - 0.5) * 0.14,
        size: 0.5 + Math.random() * 0.8,
      })),
    []
  )

  const geom = useMemo(() => {
    const g = new THREE.BufferGeometry()
    g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(COUNT * 3), 3))
    return g
  }, [])

  const tmp = useMemo(() => new THREE.Vector3(), [])

  useFrame((_, delta) => {
    const arr = geom.attributes.position.array
    for (let i = 0; i < COUNT; i++) {
      const d = data[i]
      d.t += delta * d.speed
      if (d.t > 1) d.t -= 1
      curves[d.curve].getPoint(d.t, tmp)
      arr[i * 3] = tmp.x
      arr[i * 3 + 1] = tmp.y + d.lane
      arr[i * 3 + 2] = tmp.z + d.lane * 0.6
    }
    geom.attributes.position.needsUpdate = true
    if (pointsRef.current) pointsRef.current.rotation.y = Math.sin(performance.now() / 9000) * 0.05
  })

  return (
    <points ref={pointsRef} geometry={geom}>
      <pointsMaterial
        size={0.055}
        color={LIME}
        transparent
        opacity={0.95}
        sizeAttenuation
        depthWrite={false}
        blending={THREE.AdditiveBlending}
        toneMapped={false}
      />
    </points>
  )
}

/* Faint static arcs so the "ring" topology is legible even when still. */
function RingArcs() {
  const curves = useMemo(
    () =>
      [0, 1, 2].map((i) => {
        const h = 1.5 + i * 0.42
        return new THREE.CatmullRomCurve3([
          new THREE.Vector3(-2.15, 0.1, 0),
          new THREE.Vector3(-0.9, h, 0.3),
          new THREE.Vector3(0, h * 1.22, 0.1),
          new THREE.Vector3(0.9, h, 0.3),
          new THREE.Vector3(2.15, 0.1, 0),
        ])
      }),
    []
  )
  return (
    <group>
      {curves.map((c, i) => (
        <mesh key={i}>
          <tubeGeometry args={[c, 90, 0.0045, 6, false]} />
          <meshBasicMaterial color={i === 1 ? CYAN : VIOLET} transparent opacity={0.28} toneMapped={false} />
        </mesh>
      ))}
    </group>
  )
}

/* Orbiting data shards: each rank gets a slice of the dataset. */
function ShardRing({ radius = 3.35, count = 26, color = VIOLET }) {
  const group = useRef()
  const shards = useMemo(
    () =>
      Array.from({ length: count }, (_, i) => ({
        a: (i / count) * Math.PI * 2,
        y: Math.sin(i * 1.7) * 0.9,
        r: radius + Math.cos(i * 2.3) * 0.22,
        s: 0.035 + Math.random() * 0.05,
        sp: 0.05 + Math.random() * 0.05,
      })),
    [count, radius]
  )
  useFrame(({ clock }) => {
    if (!group.current) return
    const t = clock.elapsedTime
    group.current.children.forEach((m, i) => {
      const s = shards[i]
      const a = s.a + t * s.sp
      m.position.set(Math.cos(a) * s.r, s.y + Math.sin(t * 0.6 + i) * 0.12, Math.sin(a) * s.r)
      m.rotation.x = t * 0.4 + i
      m.rotation.y = t * 0.3 + i
    })
  })
  return (
    <group ref={group}>
      {shards.map((s, i) => (
        <mesh key={i}>
          <boxGeometry args={[s.s, s.s * 0.5, s.s]} />
          <meshBasicMaterial color={i % 5 === 0 ? LIME : color} transparent opacity={0.65} toneMapped={false} />
        </mesh>
      ))}
    </group>
  )
}

/* Wireframe shell that frames the whole scene. */
function Shell() {
  const ref = useRef()
  useFrame(({ clock }) => {
    if (!ref.current) return
    ref.current.rotation.y = clock.elapsedTime * 0.05
    ref.current.rotation.x = Math.sin(clock.elapsedTime * 0.16) * 0.08
  })
  return (
    <group ref={ref}>
      <mesh>
        <icosahedronGeometry args={[4.6, 1]} />
        <meshBasicMaterial color="#5b6180" wireframe transparent opacity={0.14} />
      </mesh>
      <mesh rotation={[Math.PI / 2.2, 0, 0.4]}>
        <torusGeometry args={[3.9, 0.006, 8, 140]} />
        <meshBasicMaterial color={LIME} transparent opacity={0.3} toneMapped={false} />
      </mesh>
      <mesh rotation={[Math.PI / 1.7, 0.6, 0]}>
        <torusGeometry args={[4.25, 0.005, 8, 140]} />
        <meshBasicMaterial color={VIOLET} transparent opacity={0.28} toneMapped={false} />
      </mesh>
    </group>
  )
}

/* Mouse-driven parallax rig. */
function Rig({ children }) {
  const group = useRef()
  const { pointer } = useThree()
  useFrame((_, delta) => {
    if (!group.current) return
    const k = 1 - Math.pow(0.001, delta)
    group.current.rotation.y += (pointer.x * 0.34 - group.current.rotation.y) * k
    group.current.rotation.x += (-pointer.y * 0.2 - group.current.rotation.x) * k
    group.current.position.x += (pointer.x * 0.16 - group.current.position.x) * k
  })
  return <group ref={group}>{children}</group>
}

function Scene() {
  return (
    <>
      <color attach="background" args={['#08090c']} />
      <fog attach="fog" args={['#08090c', 9, 20]} />

      <ambientLight intensity={0.42} />
      <directionalLight position={[5, 8, 6]} intensity={1.1} color="#dfe6ff" />
      <directionalLight position={[-6, -3, -5]} intensity={0.7} color={VIOLET} />
      <spotLight position={[0, 9, 3]} angle={0.65} penumbra={1} intensity={26} color="#eaf7c0" distance={22} />

      <Rig>
        <group position={[0, -0.1, 0]}>
          <Replica position={[-2.15, 0.1, 0]} color={LIME} flip={0} />
          <Replica position={[2.15, 0.1, 0]} color={VIOLET} flip={2.4} />
          <RingArcs />
          <AllReduceFlow />
          <ShardRing />
          <Shell />
          <Sparkles count={70} scale={[11, 6, 8]} size={1.6} speed={0.32} color="#c9d2f0" opacity={0.5} />
        </group>
      </Rig>

      <Float speed={1.4} rotationIntensity={0.25} floatIntensity={0.5}>
        <mesh position={[-4.4, 2.4, -1.6]} rotation={[0.4, 0.6, 0.2]}>
          <octahedronGeometry args={[0.34, 0]} />
          <meshBasicMaterial color={LIME} wireframe transparent opacity={0.55} toneMapped={false} />
        </mesh>
      </Float>
      <Float speed={1.1} rotationIntensity={0.3} floatIntensity={0.6}>
        <mesh position={[4.6, -2.1, -1.2]} rotation={[0.2, 0.9, 0.4]}>
          <octahedronGeometry args={[0.24, 0]} />
          <meshBasicMaterial color={CYAN} wireframe transparent opacity={0.5} toneMapped={false} />
        </mesh>
      </Float>

      <Grid
        position={[0, -2.9, 0]}
        args={[30, 30]}
        cellSize={0.55}
        cellThickness={0.5}
        cellColor="#2a3040"
        sectionSize={2.75}
        sectionThickness={1}
        sectionColor="#4b5470"
        fadeDistance={19}
        fadeStrength={1.4}
        infiniteGrid
        followCamera={false}
      />
    </>
  )
}

export default function HeroScene({ className = '' }) {
  const [ready, setReady] = useState(false)
  return (
    <div className={`hero-canvas ${ready ? 'is-ready' : ''} ${className}`}>
      <Canvas
        dpr={[1, 1.75]}
        gl={{ antialias: true, alpha: false, powerPreference: 'high-performance' }}
        camera={{ position: [0, 0.7, 8.4], fov: 42 }}
        onCreated={({ gl }) => {
          gl.toneMapping = THREE.ACESFilmicToneMapping
          gl.toneMappingExposure = 1.06
          setReady(true)
        }}
      >
        <Suspense fallback={null}>
          <Scene />
        </Suspense>
      </Canvas>
      <div className="hero-canvas__vignette" aria-hidden="true" />
    </div>
  )
}
