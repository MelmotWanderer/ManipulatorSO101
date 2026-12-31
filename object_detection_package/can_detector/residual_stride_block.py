from torch import nn

class ResidualShortcutBlock(nn.Module):
    def __init__(self, in_channels, out_channels):
        super().__init__()
        self.conv1 = nn.Conv2d(in_channels=in_channels, out_channels=out_channels, kernel_size=3, stride=2, padding=1, bias=False)
        self.batch_norm1 = nn.BatchNorm2d(num_features=out_channels)
        self.conv2 = nn.Conv2d(in_channels=out_channels, out_channels=out_channels, kernel_size=3, stride=1, padding=1, bias=False)
        self.batch_norm2 = nn.BatchNorm2d(num_features=out_channels)
        self.activation = nn.ReLU(inplace=True)
        self.shortcut = nn.Sequential(
            nn.Conv2d(in_channels=in_channels, out_channels=out_channels, kernel_size=1, stride=2, bias=False),
        )
        self.batch_norm3 = nn.BatchNorm2d(num_features=out_channels)
    def forward(self, x):
        out = self.activation(self.batch_norm1(self.conv1(x)))
        out = self.batch_norm2(self.conv2(out))
        return self.activation(out + self.batch_norm3(self.shortcut(x)))
