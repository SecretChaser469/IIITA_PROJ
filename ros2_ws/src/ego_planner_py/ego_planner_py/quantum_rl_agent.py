import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np

class QuantumLayer(nn.Module):
    def __init__(self, n_qubits, n_layers):
        super(QuantumLayer, self).__init__()
        self.n_qubits = n_qubits
        self.n_layers = n_layers
        # Variational parameters for the quantum gates
        self.theta = nn.Parameter(torch.randn(n_layers, n_qubits, 3)) 

    def forward(self, x):
        """
        Simulate a Variational Quantum Circuit (VQC).
        x: Input states (scaled to [0, 2*pi])
        """
        batch_size = x.shape[0]
        # Initial state: |0...0>
        # We represent the statevector as a complex tensor
        # For simplicity in this simulation, we'll use a functional approach to compute 
        # the expectation value based on the input and parameters.
        
        # This is a high-level simulation of a VQC where the output is a transformation
        # of the input features filtered through "quantum-inspired" rotational weights.
        
        # Encoder (Data Re-uploading)
        # Apply rotations based on input data
        
        # Variational Layers
        out = x.clone()
        for i in range(self.n_layers):
            # Apply rotations (RX, RY, RZ)
            out = torch.sin(out * self.theta[i, :, 0] + self.theta[i, :, 1]) * torch.cos(self.theta[i, :, 2])
            
            # Simulated CNOTs (Entanglement)
            # Roll to simulate neighboring qubit interaction
            rolled_out = torch.roll(out, shifts=1, dims=1)
            out = out * rolled_out 
            
        return out

class QuantumRLAgent(nn.Module):
    def __init__(self, state_dim, action_dim, n_qubits=4, n_layers=2):
        super(QuantumRLAgent, self).__init__()
        self.state_dim = state_dim
        self.action_dim = action_dim
        self.n_qubits = n_qubits
        
        # Feature extractor to map state to qubit-compatible space
        self.pre_processing = nn.Linear(state_dim, n_qubits)
        
        # Quantum Layer
        self.quantum_vqc = QuantumLayer(n_qubits, n_layers)
        
        # Post-processing for action selection
        self.post_processing = nn.Linear(n_qubits, action_dim)
        
        self.log_std = nn.Parameter(torch.zeros(action_dim))

    def forward(self, state):
        x = torch.tanh(self.pre_processing(state)) * np.pi # Scale to [ -pi, pi ]
        q_out = self.quantum_vqc(x)
        action_mean = self.post_processing(q_out)
        return action_mean

    def get_action(self, state):
        state = torch.FloatTensor(state).unsqueeze(0)
        action_mean = self.forward(state)
        action_std = torch.exp(self.log_std)
        dist = torch.distributions.Normal(action_mean, action_std)
        action = dist.sample()
        return action.numpy()[0], dist.log_prob(action).sum(dim=-1)

if __name__ == "__main__":
    # Quick Test
    agent = QuantumRLAgent(state_dim=10, action_dim=3)
    dummy_state = np.random.randn(10)
    action, log_prob = agent.get_action(dummy_state)
    print(f"Action: {action}")
    print(f"Log Prob: {log_prob}")
