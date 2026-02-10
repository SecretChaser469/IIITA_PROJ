"use client";

import { useState, useEffect } from 'react';
import { Activity, Shield, Cpu, Zap, Navigation, Signal } from 'lucide-react';
import SwarmVisualizer from '@/components/SwarmVisualizer';
import QuantumCircuitVisualizer from '@/components/QuantumCircuitVisualizer';
import { motion } from 'framer-motion';

export default function Dashboard() {
  const [data, setData] = useState({
    odom: { x: 0, y: 0, z: 0 },
    status: 'In Progress',
    battery: 85,
    signal: 92,
    quantum_adjustment: [0.01, -0.02, 0.05]
  });

  const [swarmDrones, setSwarmDrones] = useState([
    { id: 0, x: 0, y: 0, z: 1, status: 'Planning' },
    { id: 1, x: 2, y: 0, z: 1, status: 'Planning' },
    { id: 2, x: -2, y: 0, z: 1, status: 'Planning' },
  ]);

  useEffect(() => {
    const timer = setInterval(() => {
      // Mock data update
      setData(prev => ({
        ...prev,
        odom: {
          x: prev.odom.x + (Math.random() - 0.5) * 0.1,
          y: prev.odom.y + (Math.random() - 0.5) * 0.1,
          z: prev.odom.z + (Math.random() - 0.5) * 0.05,
        }
      }));
    }, 100);
    return () => clearInterval(timer);
  }, []);

  return (
    <main className="min-h-screen bg-[#020617] text-slate-200 p-8 font-sans">
      {/* Header */}
      <header className="flex justify-between items-center mb-12">
        <div>
          <h1 className="text-3xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-cyan-400 to-indigo-500">
            SWARM MISSION CONTROL
          </h1>
          <p className="text-slate-500 text-sm mt-1 font-mono uppercase tracking-[0.2em]">Quantum-Enhanced formation flight</p>
        </div>
        <div className="flex gap-4">
          <div className="px-4 py-2 rounded-full border border-slate-800 bg-slate-900/50 backdrop-blur-sm flex items-center gap-2">
            <div className="w-2 h-2 rounded-full bg-cyan-400 animate-pulse" />
            <span className="text-xs font-mono">SYSTEM ACTIVE</span>
          </div>
        </div>
      </header>

      <div className="grid grid-cols-12 gap-8">
        {/* Left Column: Stats & Circuit */}
        <div className="col-span-12 lg:col-span-4 space-y-8">
          {/* Status Metrics */}
          <div className="grid grid-cols-2 gap-4">
            <MetricCard icon={<Activity className="text-cyan-400" />} label="Status" value={data.status} />
            <MetricCard icon={<Zap className="text-yellow-400" />} label="Battery" value={`${data.battery}%`} />
            <MetricCard icon={<Signal className="text-green-400" />} label="Signal" value={`${data.signal}dBm`} />
            <MetricCard icon={<Navigation className="text-indigo-400" />} label="Alt" value={`${data.odom.z.toFixed(2)}m`} />
          </div>

          {/* Quantum Circuit */}
          <QuantumCircuitVisualizer qubits={4} nLayers={2} />

          {/* Telemetry Log */}
          <div className="p-6 rounded-2xl border border-slate-800/50 bg-slate-900/50 backdrop-blur-xl">
            <h3 className="text-sm font-medium text-slate-400 mb-4 uppercase tracking-wider">Live Telemetry</h3>
            <div className="space-y-2 font-mono text-[11px]">
              <div className="flex justify-between border-b border-slate-800/30 pb-1">
                <span className="text-slate-500">POS.X</span>
                <span className="text-cyan-400">{data.odom.x.toFixed(4)}</span>
              </div>
              <div className="flex justify-between border-b border-slate-800/30 pb-1">
                <span className="text-slate-500">POS.Y</span>
                <span className="text-cyan-400">{data.odom.y.toFixed(4)}</span>
              </div>
              <div className="flex justify-between border-b border-slate-800/30 pb-1">
                <span className="text-slate-500">VQC ADJUST</span>
                <span className="text-indigo-400">[{data.quantum_adjustment.join(', ')}]</span>
              </div>
            </div>
          </div>
        </div>

        {/* Right Column: 3D Visualization */}
        <div className="col-span-12 lg:col-span-8 flex flex-col gap-8">
          <SwarmVisualizer swarmData={swarmDrones} />

          <div className="grid grid-cols-3 gap-6">
            {[0, 1, 2].map((id) => (
              <motion.div
                key={id}
                whileHover={{ y: -5 }}
                className="p-4 rounded-xl border border-slate-800/50 bg-slate-900/10 backdrop-blur-md"
              >
                <div className="flex justify-between items-center mb-2">
                  <span className="text-[10px] font-bold text-slate-500">DRONE #{id}</span>
                  <Cpu size={14} className="text-cyan-500/50" />
                </div>
                <div className="text-xl font-light text-slate-300">ACTIVE</div>
                <div className="w-full h-1 bg-slate-800 mt-3 rounded-full overflow-hidden">
                  <div className="h-full bg-indigo-500 w-2/3" />
                </div>
              </motion.div>
            ))}
          </div>
        </div>
      </div>
    </main>
  );
}

function MetricCard({ icon, label, value }: { icon: React.ReactNode, label: string, value: string }) {
  return (
    <div className="p-4 rounded-2xl border border-slate-800/50 bg-slate-900/50 backdrop-blur-xl transition-all hover:border-slate-700">
      <div className="flex items-center gap-2 mb-2">
        {icon}
        <span className="text-[10px] font-medium text-slate-500 uppercase tracking-wider">{label}</span>
      </div>
      <div className="text-xl font-medium text-slate-200">{value}</div>
    </div>
  );
}
