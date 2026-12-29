import json
import unittest
from pathlib import Path
import numpy as np
import torch
from bank_visits import sessions, TASKS
from shortcut_scores import weights, predict
from networks import SequenceModel


class SequenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(2)
        x, y = sessions()
        cls.x, cls.y = x[17000:], y[17000:]
        cls.results = json.loads(Path('results.json').read_text())

    def test_cutoff(self):
        x = self.x
        self.assertTrue(((x == 1).sum(1) == 4).all())
        end = (x != 0).sum(1)
        np.testing.assert_array_equal(x[np.arange(len(x)), end-1], 2)
        np.testing.assert_array_equal(x[np.arange(len(x)), end-2], 1)
        self.assertTrue(np.isin(self.y, range(len(TASKS))).all())

    def test_rule(self):
        first = self.x[np.arange(len(self.x))[:, None],
                       np.nonzero(self.x == 1)[1].reshape(-1, 4)[:, :3]+2]
        choice = np.array([row[-1] if len(set(row)) == 3 else np.bincount(row).argmax() for row in first])
        self.assertEqual(sum(choice == np.array(TASKS)[self.y]), self.results['Repeat rule']['correct'])

    def test_predictions(self):
        for name in ('Transformer', 'GRU'):
            model = SequenceModel(name).eval()
            model.load_state_dict({k: torch.tensor(v) for k,v in weights(name).items()})
            with torch.no_grad():
                p = model(torch.tensor(self.x)).softmax(1).numpy()
            self.assertEqual(sum(p.argmax(1) == self.y), self.results[name]['correct'])
            for row, expected in zip(self.x[:100], p):
                np.testing.assert_allclose(predict(row[row != 0], name), expected, atol=1e-5)

    def test_app(self):
        from streamlit.testing.v1 import AppTest
        app = AppTest.from_file('shortcut_demo.py').run()
        self.assertFalse(app.exception)
        before = [v.value for v in app.markdown]
        self.assertTrue(all(len(box.options) == 6 for box in app.selectbox))
        app.selectbox[0].select('Manage card').run()
        self.assertFalse(app.exception)
        self.assertNotEqual(before, [v.value for v in app.markdown])

        app.radio[0].set_value("Payday bill payer").run()
        self.assertIn("Pay a bill", app.success[0].value)
        app.selectbox(key="first3").select("Send money").run()
        app.button[0].click().run()
        self.assertEqual(app.selectbox(key="first2").value, "Send money")
        app.button[1].click().run()
        self.assertEqual(app.selectbox(key="first2").value, "Pay a bill")
