"""Offline regression tests. Run from the repository root with unittest discover -s tests."""

import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import yaml

from scripts import read_public as reader


ROOT = Path(__file__).resolve().parents[1]
NAME = 'mano-idea-discovery'
FILES = ['SKILL.md', 'README.md', 'LICENSE', 'scripts/read_public.py',
         'references/templates.md', 'references/iranian-sources.md', 'references/tools-and-skills.md']


def state_html(key, data):
    return f'<html><script id="{key}" type="application/json">{json.dumps(data)}</script></html>'


def next_html(*queries):
    return state_html('__NEXT_DATA__', {'props': {'pageProps': {'dehydratedState': {'queries': list(queries)}}}})


class Evidence(unittest.TestCase):
    def setUp(self):
        mock = patch.object(reader, 'fetch')
        self.fetch = mock.start()
        self.addCleanup(mock.stop)

    def test_bazaar_page_and_review_identity(self):
        rows = [{'id': 1, 'comment': 'خوب'}, {'id': '1', 'comment': 'تکراری'},
                {'id': 2, 'comment': 'خوب'}, {'id': 3, 'comment': '   '},
                {'id': 4, 'comment': 'پاسخ', 'fromDeveloper': True}]
        self.fetch.return_value = json.dumps({'singleReply': {'reviewReply': {'reviews': rows}}})
        result = reader.collect('bazaar', 'com.example.app', 3)
        self.assertEqual(result['texts_before_dedup'], 3)
        self.assertEqual([r['id'] for r in result['rows']], [1, 2])
        request = self.fetch.call_args.kwargs['payload']['singleRequest']['reviewRequest']
        self.assertEqual((request['start'], request['end']), (40, 60))

    def test_khanoumi(self):
        data = {'pageNumber': 2, 'totalCount': 118, 'items': [
            {'id': 5, 'isBuyer': False, 'userName': 'private', 'description': 'قیمت بالاست'}]}
        self.fetch.return_value = json.dumps({'data': data})
        result = reader.collect('khanoumi', '81', 2)
        self.assertEqual(result['reported_total'], 118)
        self.assertEqual(result['rows'], [{'id': 5, 'text': 'قیمت بالاست', 'buyer': False}])
        with self.assertRaises(ValueError):
            reader.collect('khanoumi', '81', 1)

    def test_digikala_reviews_and_questions_are_separate(self):
        data = {'pager': {'current_page': 1, 'total_items': 35},
                'questions': [{'id': 7, 'text': 'تا کی؟', 'answers': [{'text': 'پاسخ'}]}],
                'comments': [{'id': 8, 'body': 'تجربه خرید'}]}
        self.fetch.side_effect = ['', json.dumps({'data': data})] * 2
        q = reader.collect('digikala', '81', questions=True)
        self.assertIn('/product/81/questions/', self.fetch.call_args.args[0])
        self.assertEqual(q['rows'], [{'id': 7, 'text': 'تا کی؟'}])
        r = reader.collect('digikala', '81')
        self.assertIn('/rate-review/products/81/', self.fetch.call_args.args[0])
        self.assertEqual(r['rows'], [{'id': 8, 'text': 'تجربه خرید'}])

    def test_myket_ignores_summary_and_rating_count(self):
        app = {'@type': 'SoftwareApplication', 'aggregateRating': {'ratingCount': 7122},
               'review': [{'reviewBody': 'کند است', 'reviewRating': {'ratingValue': 1}}]}
        self.fetch.return_value = f'<p>خلاصه خودکار</p><script type="application/ld+json">{json.dumps([app])}</script>'
        result = reader.collect('myket', 'com.example.app')
        self.assertIsNone(result['reported_total'])
        self.assertEqual(result['rows'], [{'text': 'کند است', 'stars': 1}])

    def test_basalam_uses_correct_product_and_skips_replies(self):
        rows = [{'id': 1, 'productId': 2, 'description': 'تازه رسیده'},
                {'id': 2, 'productId': 2, 'description': 'پاسخ', 'parentId': 1},
                {'id': 3, 'productId': 4, 'description': 'کالای دیگر'}]
        data = {'core': {'id': 2}, 'review': {'totalCount': 109, 'reviews': rows}}
        self.fetch.return_value = next_html({'state': {'data': []}}, {'state': {'data': data}})
        result = reader.collect('basalam', 'vendor/2')
        self.assertEqual((result['reported_total'], result['extracted']), (109, 1))
        self.assertEqual(result['rows'][0]['id'], 1)

    def test_ponisha_duplicate_anchors_and_page(self):
        row = {'id': 1, 'title': 'ادمین', 'description': 'استخدام ادمین', 'amount_min': 100}
        block = {'data': [row], 'meta': {'pagination': {'current_page': 2, 'total_items': 30}}}
        self.fetch.return_value = '<a href="/project/1/demo">پروژه</a>' * 4 + next_html(
            {'queryKey': ['search', 'projects'], 'state': {'data': block}})
        result = reader.collect('ponisha', 'ادمین', 2)
        self.assertEqual((result['kind'], result['extracted']), ('project_candidates', 1))
        self.assertEqual(result['rows'][0]['url'], 'https://ponisha.ir/project/1/demo')
        with self.assertRaises(ValueError):
            reader.collect('ponisha', 'ادمین')

    def test_ponisha_project_identity(self):
        row = {'id': 1, 'title': 'گزارش', 'description': 'خروجی اکسل', 'created_at': 1700000000000}
        self.fetch.return_value = next_html({'queryKey': ['project-detail', '1'], 'state': {'data': row}})
        result = reader.collect('ponisha', 'https://ponisha.ir/project/1/demo')
        self.assertEqual(result['rows'][0]['date_field'], 'created_at')
        with self.assertRaises(ValueError):
            reader.collect('ponisha', 'https://ponisha.ir/project/2/demo')

    def test_karlancer_search_and_detail_budget(self):
        row = {'id': 1, 'title': 'دستیار', 'url': 'demo-abc', 'description': 'پاسخ خودکار',
               'min_budget': 10, 'max_budget': 20, 'user_id': 123}
        search = {'projects': {'current_page': 2, 'total': 30, 'data': [row, row]}}
        self.fetch.side_effect = [state_html('ng-state', {'x': {'b': {'data': obj}}}) for obj in (search, row)]
        result = reader.collect('karlancer', 'دستیار', 2)
        self.assertEqual(result['extracted'], 1)
        detail = reader.collect('karlancer', result['rows'][0]['url'])
        self.assertEqual(detail['kind'], 'project_detail')
        item = detail['rows'][0]
        self.assertEqual((item['min_budget'], item['max_budget']), (10, 20))
        self.assertNotIn('user_id', item)

    def test_empty_page_is_not_evidence(self):
        self.fetch.return_value = json.dumps({'singleReply': {'reviewReply': {'reviews': []}}})
        with self.assertRaises(ValueError):
            reader.collect('bazaar', 'com.example.app')
        self.fetch.return_value = '<html><title>صفحه نامرتبط</title></html>'
        with self.assertRaises(ValueError):
            reader.collect('myket', 'com.example.app')

    def test_invalid_requests_are_rejected_before_fetch(self):
        for args in [('unknown', 'x'), ('bazaar', 'a'), ('digikala', 'x'), ('myket', 'a.b', 2),
                     ('basalam', '../1'), ('ponisha', ''), ('khanoumi', '1', 0), ('bazaar', 'a.b', 1, True),
                     ('karlancer', 'https://other.example/projects/demo-abc'),
                     ('ponisha', 'https://ponisha.ir/project/1/test', 2)]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                reader.collect(*args)
        self.fetch.assert_not_called()


class Package(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.home = Path(folder.name)
        self.skills = self.home / 'پوشه تست'
        self.dest = self.skills / NAME

    def install(self, *args, root=ROOT, success=True):
        cmd = ['sh', str(root / 'install.sh'), '--local', *args]
        run = subprocess.run(cmd, cwd=self.home, env=dict(os.environ, HOME=str(self.home)),
                             capture_output=True, text=True, timeout=10)
        self.assertEqual(run.returncode == 0, success, run.stderr)

    def test_metadata_and_links(self):
        _, meta, body = (ROOT / 'SKILL.md').read_text().split('---', 2)
        fields = yaml.safe_load(meta)
        self.assertEqual(fields['name'], NAME)
        self.assertTrue(1 <= len(fields['description']) <= 1024)
        for term in ('ایده محتوا', 'سیستم قابل فروش', 'کسب‌وکار فعلی', 'افزونه', 'CSV', 'شاهد مستقل'):
            self.assertIn(term, body)
        for name in [*FILES, 'install.sh']:
            path = ROOT / name
            self.assertTrue(path.is_file())
            if path.suffix == '.md':
                for target in re.findall(r'\]\(([^)]+)\)', path.read_text()):
                    if '://' not in target:
                        self.assertTrue((path.parent / target).is_file(), target)

    def test_install_and_update_preserve_extra_files(self):
        self.install('--dir', self.skills)
        for target in ('notes.txt', 'references/local.md', 'scripts/extra.py'):
            (self.dest / target).write_text('keep')
        (self.dest / 'SKILL.md').write_text('old')
        self.install('--dir', self.skills)
        for name in FILES:
            self.assertEqual((self.dest / name).read_bytes(), (ROOT / name).read_bytes())
        for target in ('notes.txt', 'references/local.md', 'scripts/extra.py'):
            self.assertEqual((self.dest / target).read_text(), 'keep')

    def test_both_tools_in_temporary_home(self):
        self.install('--all')
        for parent in ('.config/opencode', '.claude'):
            self.assertTrue((self.home / parent / 'skills' / NAME / 'SKILL.md').is_file())

    def test_invalid_flags(self):
        for args in [('--bad',), ('--dir',), ('--dir', '--all'), ('--dir', ''),
                     ('--dir', 'a', '--claude'), ('--dir', 'a', '--dir', 'b')]:
            with self.subTest(args=args):
                self.install(*args, success=False)
        self.assertFalse(self.dest.exists())

    def test_incomplete_package_leaves_old_version(self):
        self.dest.mkdir(parents=True)
        (self.dest / 'SKILL.md').write_text('old')
        partial = self.home / 'incomplete'
        partial.mkdir()
        for name in ('install.sh', 'SKILL.md'):
            shutil.copy(ROOT / name, partial)
        self.install('--dir', self.skills, root=partial, success=False)
        self.assertEqual((self.dest / 'SKILL.md').read_text(), 'old')

    def test_reject_linked_destinations(self):
        self.skills.mkdir()
        self.dest.symlink_to(self.home, target_is_directory=True)
        self.install('--dir', self.skills, success=False)
        self.dest.unlink()
        self.dest.mkdir()
        (self.dest / 'scripts').symlink_to(self.home, target_is_directory=True)
        self.install('--dir', self.skills, success=False)
        (self.dest / 'scripts').unlink()
        (self.dest / 'SKILL.md').symlink_to(self.home / 'unrelated')
        self.install('--dir', self.skills, success=False)
        self.assertFalse((self.home / 'unrelated').exists())


if __name__ == '__main__':
    unittest.main()
