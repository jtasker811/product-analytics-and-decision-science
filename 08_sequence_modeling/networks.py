import torch
from torch import nn
from banking_events import N, TASKS


class SequenceModel(nn.Module):
    def __init__(self, kind):
        super().__init__()
        self.events = nn.Embedding(N + 1, 32, padding_idx=0)
        self.kind = kind
        if kind == 'GRU':
            self.gru = nn.GRU(32, 32, batch_first=True)
        else:
            self.position = nn.Embedding(32, 32)
            self.blocks = nn.ModuleList([
                nn.TransformerEncoderLayer(32, 4, 64, dropout=.1, batch_first=True)
                for _ in range(2)])
        self.head = nn.Linear(32, len(TASKS))

    def forward(self, x):
        h = self.events(x)
        if self.kind == 'GRU':
            h, _ = self.gru(h)
        else:
            # Restart position at each app open so visits of different lengths align.
            steps = torch.arange(x.size(1))
            start = torch.where(x == 1, steps, 0).cummax(1).values
            h = h + self.position(steps - start)
            for block in self.blocks:
                h = block(h, src_key_padding_mask=x == 0)
        return self.head(h[torch.arange(len(x)), (x != 0).sum(1)-1])
