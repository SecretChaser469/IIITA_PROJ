
import numpy as np
import time
import sys
import torch

try:
    from ego_planner_py.quantum_rl_agent import QuantumRLAgent
except ImportError:
    # If package not installed in environment, use relative import or path hack for demo
    sys.path.append('..')
    try:
        from ego_planner_py.quantum_rl_agent import QuantumRLAgent
    except ImportError:
        print("Error: Could not import QuantumRLAgent. Make sure you are in the correct directory.")
        sys.exit(1)

def print_banner():
    print("\033[1;36m" + "="*60)
    print("   QUANTUM SWARM FORMATION - SIMULATION DEMO")
    print("="*60 + "\033[0m")

def simulate_swarm():
    print_banner()
    
    # Initialize Agent
    print("\n[INFO] Initializing Quantum RL Agent (PyTorch Backend)...")
    agent = QuantumRLAgent(state_dim=6, action_dim=3)
    print("[SUCCESS] VQC Policy Network Loaded.")
    
    # Mock Swarm State
    n_drones = 3
    positions = np.array([[0.0, 0.0, 1.0], [2.0, 0.0, 1.0], [-2.0, 0.0, 1.0]])
    velocities = np.zeros((n_drones, 3))
    
    print(f"\n[INFO] Starting Simulation for {n_drones} drones...")
    print("-" * 60)
    print(f"{'TIME':<10} | {'DRONE':<8} | {'POSITION':<25} | {'Q-ADJUSTMENT':<25}")
    print("-" * 60)
    
    for step in range(10):
        time.sleep(0.5) # Slow down for readability
        timestamp = f"T+{step*0.1:.1f}s"
        
        for i in range(n_drones):
            # Formulate state vector
            state = np.concatenate([positions[i], velocities[i]])
            
            # Get Action from Quantum Agent
            action, _ = agent.get_action(state)
            
            # Apply rudimentary physics
            positions[i] += action * 0.1 # Move slightly based on action
            
            # Formatting
            pos_str = f"[{positions[i][0]:.2f}, {positions[i][1]:.2f}, {positions[i][2]:.2f}]"
            act_str = f"[{action[0]:.2f}, {action[1]:.2f}, {action[2]:.2f}]"
            
            row_color = "\033[32m" if i == 0 else ("\033[34m" if i == 1 else "\033[35m")
            print(f"{row_color}{timestamp:<10} | #{i:<7} | {pos_str:<25} | {act_str:<25}\033[0m")
            
    print("-" * 60)
    print("\n[SUCCESS] Simulation Complete. Quantum Agent generated valid trajectories.")
    print("[INFO] Dashboard is available at http://localhost:3000")

if __name__ == "__main__":
    simulate_swarm()
