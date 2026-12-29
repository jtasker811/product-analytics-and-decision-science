import unittest
import json
from pathlib import Path
import numpy as np
from journeys import simulate, N, EXAMPLES
from inference import weights, predict


class SequenceTests(unittest.TestCase):
    def test_history(self):
        x, y = simulate(n=500)
        self.assertTrue(((0 <= y) & (y < N)).all())
        self.assertTrue(((x != 0).sum(1) >= 3).all())
        self.assertFalse(((x[:, :-1] == 0) & (x[:, 1:] > 0)).any())
        np.testing.assert_array_equal(x, simulate(n=500)[0])

    def test_demo_matches_training(self):
        import torch
        from networks import SequenceModel
        torch.set_num_threads(2)
        x, y = simulate()
        results = json.loads(Path("results.json").read_text())
        for name in ["Transformer", "GRU"]:
            model = SequenceModel(name)
            model.load_state_dict({k: torch.from_numpy(v) for k, v in weights(name).items()})
            model.eval()
            with torch.no_grad():
                p = model(torch.tensor(x[17000:])).softmax(1).numpy()
            self.assertEqual(int((p.argmax(1) == y[17000:]).sum()), results[name]["correct"])
            for row, expected in zip(x[17000:17100], p[:100]):
                np.testing.assert_allclose(predict(row[row > 0], name), expected, atol=2e-6)

    def test_order(self):
        a, b = list(EXAMPLES.values())[:2]
        self.assertEqual(sorted(a), sorted(b))
        self.assertEqual(a[-1], b[-1])
        self.assertFalse(np.allclose(predict(a), predict(b)))
        with self.assertRaises(ValueError):
            predict([1, 2, 0])

    def test_interactive_demo(self):
        from streamlit.testing.v1 import AppTest
        app = AppTest.from_file("demo.py").run()
        self.assertFalse(app.exception)
        app.radio[0].set_value("Before payday").run()
        self.assertEqual(app.session_state.history, EXAMPLES["Before payday"])
        app.button[0].click().run()
        self.assertEqual(len(app.session_state.history), 6)
        app.button[1].click().run()
        self.assertEqual(len(app.session_state.history), 5)
