import sys
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import card
import setup_card as wizard
from test_card import fixture, END


class SetupTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        data = fixture()
        data['sinceDay'] = str(END - 364 * card.DAY)
        summary = card.summarize(data, END, 365)
        self.enterContext(patch.object(wizard, 'ROOT', self.root))
        self.enterContext(patch.object(card, 'fetch', return_value=summary))
        self.enterContext(redirect_stdout(StringIO()))
        self.github = self.enterContext(patch.object(wizard, 'github', return_value=('demo', 123)))
        self.run = self.enterContext(patch.object(wizard.subprocess, 'run'))

    def invoke(self, answers, *flags):
        with patch.object(sys, 'argv', ['setup_card.py', *flags]), patch('builtins.input', side_effect=answers):
            wizard.main()

    def test_preview(self):
        self.invoke([], '--yearly', '--preview-only')
        svg = (self.root / 'preview.svg').read_bytes()
        self.assertIn(b'Providers', svg)
        self.assertNotIn(b'Models', svg)
        self.invoke(['c', '365', '2,3,4', ''])
        self.assertEqual(svg, (self.root / 'preview.svg').read_bytes())
        self.github.assert_not_called()
        self.run.assert_not_called()

    def test_cancel(self):
        self.invoke(['', 'y', 'wrong/profile'])
        self.assertEqual([p.name for p in self.root.iterdir()], ['preview.svg'])
        self.run.assert_not_called()

    def test_confirm(self):
        self.invoke(['', 'y', 'demo/demo'])
        self.run.assert_called_once_with([sys.executable, '-EsB', 'publish.py', '--initial'],
                                         cwd=self.root, check=True)
        self.assertEqual(card.settings(self.root / 'card.toml'), wizard.choose(True))
        self.assertEqual((self.root / 'account.txt').read_text().split(), ['demo', '123'])
        with self.assertRaises(ValueError):
            self.invoke([])
        self.run.assert_called_once()

    def test_options(self):
        with patch('builtins.input', return_value='90'):
            self.assertEqual(wizard.choose(False)['window_days'], 90)
        with patch('builtins.input', side_effect=['c', '365', '5']):
            with self.assertRaises(ValueError):
                wizard.choose(False)
