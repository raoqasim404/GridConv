import { useMemo, useRef, useState, Suspense } from 'react'
import { Canvas, useFrame } from '@react-three/fiber'
import { RoundedBox, Edges, Html, Sparkles } from '@react-three/drei'
import * as THREE from 'three'

const LIME = '#d6f36a'
const VIOLET = '#a99cff'
const CYAN = '#6ee7e0'

/* A GPU card with a live-ish utilisation surface. */
function GPUNode({ position, color, rank, util, onHover }) {
  const group = useRef()
  const fan = useRef()
  useFrame(({ clock }) => {
    const t = clock.elapsedTime
    if (group.current) {
      group.current.position.y = position[1] + Math.sin(t * 0.9 + rank * 1.7) * 0.05
      group.current.rotation.y = Math.sin(t * 0.4 + rank) * 0.16
    }
    if (fan.current) fan.current.rotation.z = t * 4.2
  })

  return (
    <group
      ref={group}
      position={position}
      onPointerOver={(e) => {
        e.stopPropagation()
        onHover?.(rank)
      }}
      onPointerOut={() => onHover?.(null)}
    >
      <RoundedBox args={[2.15, 0.92, 0.26]} radius={0.08} smoothness={4}>
        <meshStandardMaterial color="#0e1119" metalness={0.9} roughness={0.28} />
        <Edges scale={1.006} threshold={22}>
          <lineBasicMaterial color={color} transparent opacity={0.9} toneMapped={false} />
        </Edges>
      </RoundedBox>

      {/* fan */}
      <group position={[-0.72, 0, 0.14]}>
        <mesh>
          <circleGeometry args={[0.26, 40]} />
          <meshBasicMaterial color="#161a25" />
        </mesh>
        <group ref={fan}>
          {[0, 1, 2, 3, 4, 5, 6].map((i) => (
            <mesh key={i} rotation={[0, 0, (i / 7) * Math.PI * 2]} position={[0, 0, 0.004]}>
              <planeGeometry args={[0.05, 0.24]} />
              <meshBasicMaterial color={color} transparent opacity={0.55} toneMapped={false} />
            </mesh>
          ))}
        </group>
        <mesh position={[0, 0, 0.01]}>
          <ringGeometry args={[0.235, 0.275, 42]} />
          <meshBasicMaterial color={color} transparent opacity={0.7} toneMapped={false} />
        </mesh>
      </group>

      {/* utilisation bars */}
      {Array.from({ length: 7 }).map((_, i) => {
        const h = 0.1 + ((Math.sin(i * 1.9 + rank) + 1) / 2) * 0.42 * util
        return (
          <mesh key={i} position={[0.02 + i * 0.13, -0.42 + h / 2, 0.15]}>
            <boxGeometry args={[0.075, h, 0.02]} />
            <meshBasicMaterial color={i % 3 === 0 ? LIME : color} transparent opacity={0.82} toneMapped={false} />
          </mesh>
        )
      })}

      <Html center distanceFactor={7.5} position={[0, 0.74, 0]} className="node-tag">
        <span className="node-tag-inner">
          <i style={{ background: color }} />
          rank {rank}
        </span>
      </Html>
    </group>
  )
}

/* NVLink bridge between the two GPUs. */
function Bridge({ y = 0.2 }) {
  const packets = useRef()
  const geo = useMemo(() => {
    const N = 26
    const g = new THREE.BufferGeometry()
    g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(N * 3), 3))
    g.userData = { N }
    return g
  }, [])
  const data = useMemo(() => Array.from({ length: 26 }, () => ({ x: Math.random(), s: 0.16 + Math.random() * 0.3, o: Math.random() * 0.4 })), [])
  useFrame((_, dt) => {
    const a = geo.attributes.position.array
    data.forEach((d, i) => {
      d.x += dt * d.s
      if (d.x > 1) d.x -= 1
      a[i * 3] = -0.95 + d.x * 1.9
      a[i * 3 + 1] = y + Math.sin(d.x * Math.PI) * 0.16 + d.o * 0.16
      a[i * 3 + 2] = 0.18 + Math.sin(d.x * 9) * 0.05
    })
    geo.attributes.position.needsUpdate = true
  })
  return (
    <group>
      <mesh position={[0, y, 0.05]}>
        <boxGeometry args={[2.2, 0.035, 0.05]} />
        <meshBasicMaterial color={CYAN} transparent opacity={0.35} toneMapped={false} />
      </mesh>
      <points ref={packets} geometry={geo}>
        <pointsMaterial
          size={0.045}
          color={LIME}
          transparent
          opacity={0.95}
          depthWrite={false}
          blending={THREE.AdditiveBlending}
          toneMapped={false}
        />
      </points>
    </group>
  )
}

function Spine({ children }) {
  const g = useRef()
  const [hovered, setHovered] = useState(null)
  useFrame(({ pointer }) => {
    if (!g.current) return
    g.current.rotation.y += (pointer.x * 0.3 - g.current.rotation.y) * 0.06
    g.current.rotation.x += (-pointer.y * 0.16 + 0.03 - g.current.rotation.x) * 0.06
  })
  return (
    <group ref={g}>
      <group position={[0, 0, 0]}>
        <GPUNode position={[-1.25, 0.02, 0]} color={LIME} rank={0} util={hovered === 0 ? 1.25 : 0.92} onHover={setHovered} />
        <GPUNode position={[1.25, -0.02, 0]} color={VIOLET} rank={1} util={hovered === 1 ? 1.25 : 0.8} onHover={setHovered} />
        <Bridge y={0.66} />
      </group>

      {/* chassis underneath */}
      <group position={[0, -0.78, 0]}>
        <RoundedBox args={[3.5, 0.1, 0.9]} radius={0.05} smoothness={3}>
          <meshStandardMaterial color="#0a0c12" metalness={0.7} roughness={0.5} />
          <Edges threshold={20}>
            <lineBasicMaterial color="#3a4256" transparent opacity={0.8} />
          </Edges>
        </RoundedBox>
        {Array.from({ length: 14 }).map((_, i) => (
          <mesh key={i} position={[-1.55 + i * 0.24, 0.06, 0.45]}>
            <boxGeometry args={[0.13, 0.02, 0.02]} />
            <meshBasicMaterial color={i % 4 === 0 ? CYAN : '#2c3344'} toneMapped={false} />
          </mesh>
        ))}
      </group>
      {children}
    </group>
  )
}

export default function TopologyScene({ className = '' }) {
  return (
    <div className={`topo-canvas ${className}`}>
      <Canvas
        dpr={[1, 1.6]}
        gl={{ antialias: true, alpha: true }}
        camera={{ position: [0, 1.1, 5.2], fov: 44 }}
        onCreated={({ gl }) => {
          gl.toneMapping = THREE.ACESFilmicToneMapping
          gl.toneMappingExposure = 1.1
        }}
      >
        <Suspense fallback={null}>
          <ambientLight intensity={0.55} />
          <directionalLight position={[4, 6, 5]} intensity={1.3} />
          <pointLight position={[-3, 1, 3]} color={VIOLET} intensity={8} distance={9} />
          <pointLight position={[3, -1, 3]} color={LIME} intensity={7} distance={9} />
          <Spine />
          <Sparkles count={34} scale={[6, 3, 3]} size={1.4} speed={0.26} color="#b9c3e0" opacity={0.45} />
        </Suspense>
      </Canvas>
    </div>
  )
}
