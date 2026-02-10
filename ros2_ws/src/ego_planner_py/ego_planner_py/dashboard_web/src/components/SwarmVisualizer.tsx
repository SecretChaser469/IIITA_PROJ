"use client";

import { useRef, useMemo } from 'react';
import { Canvas, useFrame } from '@react-three/fiber';
import { OrbitControls, Stars, Float, Text } from '@react-three/drei';
import * as THREE from 'three';

function Drone({ position, id, status }: { position: [number, number, number], id: number, status: string }) {
    const mesh = useRef<THREE.Mesh>(null!);

    useFrame((state) => {
        const time = state.clock.getElapsedTime();
        mesh.current.position.y = position[1] + Math.sin(time + id) * 0.1;
    });

    return (
        <group position={position}>
            <Float speed={2} rotationIntensity={0.5} floatIntensity={0.5}>
                <mesh ref={mesh}>
                    <boxGeometry args={[0.5, 0.2, 0.5]} />
                    <meshStandardMaterial color={status === 'Reached Goal' ? '#10b981' : '#3b82f6'} emissive={status === 'Reached Goal' ? '#10b981' : '#3b82f6'} emissiveIntensity={0.5} />
                </mesh>
                {/* Rotors */}
                {[-0.25, 0.25].map((x) =>
                    [-0.25, 0.25].map((z) => (
                        <mesh key={`${x}-${z}`} position={[x, 0.1, z]}>
                            <cylinderGeometry args={[0.15, 0.15, 0.02, 16]} />
                            <meshStandardMaterial color="#334155" />
                        </mesh>
                    ))
                )}
            </Float>
            <Text
                position={[0, 0.5, 0]}
                fontSize={0.2}
                color="white"
                anchorX="center"
                anchorY="middle"
            >
                Drone {id}
            </Text>
        </group>
    );
}

function Grid() {
    return (
        <gridHelper args={[20, 20, '#1e293b', '#0f172a']} position={[0, -1, 0]} />
    );
}

export default function SwarmVisualizer({ swarmData }: { swarmData: any }) {
    return (
        <div className="w-full h-[500px] rounded-2xl overflow-hidden border border-slate-800/50 bg-slate-950/50 backdrop-blur-xl">
            <Canvas camera={{ position: [10, 10, 10], fov: 50 }}>
                <color attach="background" args={['#020617']} />
                <ambientLight intensity={0.5} />
                <pointLight position={[10, 10, 10]} intensity={1} />
                <spotLight position={[-10, 10, 10]} angle={0.15} penumbra={1} intensity={1} castShadow />

                <Stars radius={100} depth={50} count={5000} factor={4} saturation={0} fade speed={1} />

                <Grid />

                {swarmData.map((drone: any) => (
                    <Drone
                        key={drone.id}
                        id={drone.id}
                        position={[drone.x, drone.z, drone.y]}
                        status={drone.status}
                    />
                ))}

                <OrbitControls makeDefault />
            </Canvas>
        </div>
    );
}
