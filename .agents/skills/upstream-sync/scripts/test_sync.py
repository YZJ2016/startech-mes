import tempfile
import unittest
from pathlib import Path

import sync

DAYS = ['2026-12-18', '2026-12-19']
ITEM = '修复\n标题\n说明 | 条件'


class SyncTest(unittest.TestCase):
    def setUp(self):
        (sync.ROOT / '.tmp').mkdir(exist_ok=True)
        tmp = tempfile.TemporaryDirectory(dir=sync.ROOT / '.tmp')
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.groups = [day + '\n' + ITEM for day in DAYS]

    def run_sync(self, groups):
        sync.archive(self.folder, DAYS, groups)

    def test_repeat_and_insert(self):
        self.run_sync(self.groups)
        first = next(self.folder.glob('01.*'))
        with first.open('a', encoding='utf8') as f:
            f.write('\n## 开发单元\n引用 18-01\n')
        self.groups[0] = DAYS[0] + '\n优化\n新增\n内容\n' + ITEM
        self.run_sync(self.groups)
        result = first.read_text(encoding='utf8')
        self.assertLess(result.index('18-02'), result.index('18-01'))
        self.assertIn(r'说明 \| 条件', result)
        self.assertTrue(result.endswith('引用 18-01\n'))
        self.run_sync(self.groups)
        self.assertEqual(result, first.read_text(encoding='utf8'))
        self.assertEqual(len(list(self.folder.iterdir())), 2)

    def test_invalid_batch(self):
        for bad in [self.groups[:1], self.groups[:1]*2,
                    [self.groups[0], self.groups[1]+'\n优化'],
                    [self.groups[0], self.groups[1]+'\n'+ITEM]]:
            with self.assertRaises(ValueError):
                self.run_sync(bad)
            self.assertFalse(list(self.folder.iterdir()))

    def test_protect_old(self):
        self.run_sync(self.groups)
        for changed in [ITEM.replace('标题','不同'), ITEM.replace('说明 | 条件','说明')]:
            with self.assertRaises(ValueError):
                self.run_sync([self.groups[0], DAYS[1]+'\n'+changed])

    def test_legacy(self):
        (self.folder/'31.upstream-release-2026-12-18-gaps.md').touch()
        with self.assertRaises(ValueError):
            self.run_sync(self.groups)
        self.assertEqual(len(list(self.folder.iterdir())), 1)


if __name__ == '__main__':
    unittest.main()
