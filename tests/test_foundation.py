import unittest
from datetime import date
from tempfile import TemporaryDirectory
from pathlib import Path
import zipfile

from src.download_data import MONTHS, verify
from src.prepare_weather import season, observations


class Foundation(unittest.TestCase):
    def test_calendar(self):
        self.assertEqual(len(set(MONTHS)), 12)
        self.assertEqual(season(date(2024, 2, 29)), '2023-2024')
        self.assertEqual(season(date(2025, 12, 1)), '2025-2026')

    def test_archive_members(self):
        with TemporaryDirectory() as folder:
            path = Path(folder)/'sample.zip'
            with zipfile.ZipFile(path, 'w') as archive:
                archive.writestr('sample.csv', 'sample')
                archive.writestr('readme.html', '')
            self.assertEqual(len(verify(path, 'month')), 64)
            with zipfile.ZipFile(path, 'a') as archive:
                archive.writestr('other.csv', '')
            with self.assertRaises(ValueError):
                verify(path, 'month')

    def test_snow_states(self):
        with TemporaryDirectory() as folder:
            path = Path(folder)/'station'
            path.write_text(''.join('USW00024233' + month + 'PRCP' + '    0  W'*31 + '\n'
                                    for month in ['202211','202212','202301']) +
                            'USW00024233202212SNOW' + '    0T W    0  W-9999       2 XW' +
                            '    2  W'*27 + '\n')
            rows = list(observations(path, ['2022-12']))
            self.assertEqual([r[-2] for r in rows[13:19]],
                             ['unavailable','trace','zero','missing','missing','measurable'])
