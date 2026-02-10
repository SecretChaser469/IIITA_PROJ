"use client";

import { motion } from 'framer-motion';

export default function QuantumCircuitVisualizer({ qubits, nLayers }: { qubits: number, nLayers: number }) {
    return (
        <div className="p-6 rounded-2xl border border-slate-800/50 bg-slate-900/50 backdrop-blur-xl">
            <h3 className="text-sm font-medium text-slate-400 mb-6 uppercase tracking-wider">Variational Quantum Circuit State</h3>

            <div className="space-y-8">
                {Array.from({ length: qubits }).map((_, qIdx) => (
                    <div key={qIdx} className="relative flex items-center h-8">
                        {/* Qubit Line */}
                        <div className="absolute inset-0 flex items-center">
                            <div className="w-full h-[1px] bg-slate-700" />
                        </div>

                        <div className="relative flex justify-between w-full px-4 items-center gap-4">
                            <span className="text-xs font-mono text-cyan-400 w-8">q[{qIdx}]</span>

                            <div className="flex gap-4">
                                {Array.from({ length: nLayers }).map((_, lIdx) => (
                                    <motion.div
                                        key={lIdx}
                                        initial={{ scale: 0.8, opacity: 0 }}
                                        animate={{ scale: 1, opacity: 1 }}
                                        transition={{ delay: (qIdx + lIdx) * 0.1 }}
                                        className="w-10 h-10 rounded border border-indigo-500/50 bg-indigo-500/10 flex items-center justify-center text-[10px] font-bold text-indigo-300 backdrop-blur-sm z-10"
                                    >
                                        VQC
                                    </motion.div>
                                ))}
                            </div>

                            <motion.div
                                animate={{
                                    backgroundColor: ['rgba(34, 211, 238, 0.2)', 'rgba(34, 211, 238, 0.4)', 'rgba(34, 211, 238, 0.2)'],
                                    boxShadow: ['0 0 10px rgba(34, 211, 238, 0.2)', '0 0 20px rgba(34, 211, 238, 0.4)', '0 0 10px rgba(34, 211, 238, 0.2)']
                                }}
                                transition={{ duration: 2, repeat: Infinity }}
                                className="w-4 h-4 rounded-full border border-cyan-400 z-10"
                            />
                        </div>
                    </div>
                ))}
            </div>

            <div className="mt-8 pt-6 border-t border-slate-800/50">
                <div className="flex justify-between items-center text-[10px] text-slate-500 font-mono">
                    <span>ENTANGLEMENT ENTROPY</span>
                    <span className="text-cyan-400">0.8423 bits</span>
                </div>
                <div className="mt-2 w-full h-1 bg-slate-800 rounded-full overflow-hidden">
                    <motion.div
                        initial={{ width: 0 }}
                        animate={{ width: '84%' }}
                        className="h-full bg-cyan-400/50 shadow-[0_0_10px_rgba(34,211,238,0.5)]"
                    />
                </div>
            </div>
        </div>
    );
}
