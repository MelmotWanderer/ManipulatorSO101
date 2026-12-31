from torch import nn

class ResidualBlock(nn.Module):
    def __init__(self, channels):
        super().__init__()
        self.conv1 = nn.Conv2d(in_channels=channels, out_channels=channels, kernel_size=3, stride=1, padding=1, bias=False)
        self.batch_norm1 = nn.BatchNorm2d(num_features=channels)
        self.conv2 = nn.Conv2d(in_channels=channels, out_channels=channels, kernel_size=3, stride=1, padding=1, bias=False)
        self.batch_norm2 = nn.BatchNorm2d(num_features=channels)
        self.activation = nn.ReLU(inplace=True)
    def forward(self, x):
        out = self.activation(self.batch_norm1(self.conv1(x)))
        out = self.batch_norm2(self.conv2(out))
        return self.activation(out + x)
