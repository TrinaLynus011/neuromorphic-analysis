import logging
import random
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

class SpikeEncoder:
    """
    Encodes real-valued parameters into spike trains (binary sequences over time steps)
    using rate coding principles.
    """
    def __init__(self, time_steps: int = 10):
        self.time_steps = time_steps

    def encode_rate(self, value: float, min_val: float, max_val: float) -> List[int]:
        """
        Rate encodes value into binary spike list: 1 represents spike, 0 represents silence.
        Spike probability is proportional to value's relative intensity in range.
        """
        # Clamp values
        clamped_val = max(min_val, min(max_val, value))
        # Normalize
        norm_val = 0.0
        range_val = max_val - min_val
        if range_val > 0:
            norm_val = (clamped_val - min_val) / range_val

        spike_train = []
        for _ in range(self.time_steps):
            # A higher normalized value leads to a higher probability of spike firing
            if random.random() < norm_val:
                spike_train.append(1)
            else:
                spike_train.append(0)
        return spike_train


class SpikeDecoder:
    """
    Decodes binary spike sequences back into real-valued probability or risk scores.
    """
    def decode_rate(self, spike_train: List[int]) -> float:
        """
        Translates spike frequency into a probability index (0.0 to 1.0).
        """
        if not spike_train:
            return 0.0
        spike_count = sum(spike_train)
        return round(spike_count / len(spike_train), 3)


class SpikeEventBuffer:
    """
    Sliding window spike event buffer collecting spikes over time.
    """
    def __init__(self, capacity: int = 100):
        self.capacity = capacity
        self.buffer: List[Dict[str, Any]] = []

    def push_spike(self, neuron_id: int, timestep: int):
        if len(self.buffer) >= self.capacity:
            self.buffer.pop(0)  # Evict oldest spike
        self.buffer.append({"neuron_id": neuron_id, "timestep": timestep})

    def get_spikes(self) -> List[Dict[str, Any]]:
        return list(self.buffer)

    def clear(self):
        self.buffer.clear()


class SnnAdapter:
    """
    Adapter interfacing SNN models with neuromorphic chip backends (Intel Loihi, SpiNNaker, Akida, Lava).
    """
    def __init__(self, target_hardware: str = "Lava"):
        self.target_hardware = target_hardware.capitalize()
        self.encoder = SpikeEncoder()
        self.decoder = SpikeDecoder()
        self.buffer = SpikeEventBuffer()

    def run_inference_on_hardware(self, input_vector: List[float]) -> float:
        """
        Simulates SNN parameter evaluations on the targeted neuromorphic runtime coprocessor.
        """
        logger.info(f"Preparing input spike trains for {self.target_hardware} runtime mapping.")
        
        # Rate-encode all input values
        all_spikes = []
        for val in input_vector:
            # Assume arbitrary normal range [0, 150] for vitals/labs rate encoding
            spike_train = self.encoder.encode_rate(val, min_val=0.0, max_val=150.0)
            all_spikes.append(spike_train)

            # Log to buffer
            for t, spike in enumerate(spike_train):
                if spike == 1:
                    self.buffer.push_spike(neuron_id=len(all_spikes), timestep=t)

        # Simulate neuromorphic energy-efficient forward-pass
        # High input values lead to high SNN firing frequencies
        mean_firing_rate = sum(sum(train) for train in all_spikes) / (len(all_spikes) * self.encoder.time_steps) if all_spikes else 0.0
        
        # Map firing rate to clinical readmission risk
        risk_score = round(max(0.05, min(0.95, mean_firing_rate * 1.5)), 3)
        logger.info(f"SNN completed {self.target_hardware} simulation. Output risk calculated: {risk_score:.3f}")
        return risk_score
