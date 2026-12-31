import torch
from torch import nn
from residual_block import ResidualBlock

class CanDetector:
    def __init__(self):
        super().__init__()
        self.network = nn.ModuleList([
        ResidualBlock(128, 1)

        ]
        )
    def forward(self, x):
        logits = self.network(x)