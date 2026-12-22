#!/usr/bin/env python3
"""Tests for build_planner.py. Every sale, title and customer here is made up."""
import csv, json, os, sqlite3, subprocess, sys, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
HEADER = ['Contract name', 'Sales date', 'Asset id', 'Gross royalty', 'Customer name', 'Description']


class Build(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = tmp.name
        self.out = os.path.join(self.dir, 'planner.json')

    @staticmethod
    def read(path):
        with open(path, encoding='utf-8') as f:
            return f.read()

    def path(self, name):
        return os.path.join(self.dir, name)

    def sales(self, date, rows, header=HEADER):
        with open(self.path(f'dm-sales-{date}.csv'), 'w', encoding='utf-8-sig', newline='') as f:
            w = csv.DictWriter(f, header, extrasaction='ignore')
            w.writeheader()
            for asset, amount, title in rows:
                w.writerow({'Contract name': 'Test', 'Sales date': date, 'Asset id': asset, 'Gross royalty': amount,
                            'Customer name': 'Invented Customer Ltd', 'Description': f'{asset}-{title}'})

    def build(self, *extra, ok=True):
        r = subprocess.run([sys.executable, '-B', os.path.join(HERE, 'build_planner.py'), '--downloads', self.dir,
                            '--getty', self.path('none'), '--shoots', self.path('none'), '--blog', self.path('none'),
                            '--lr', self.path('lr.json'), '--catalog', self.path('*.lrcat'), '--out', self.out, *extra],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode == 0, ok, r.stderr)
        self.log = r.stdout + r.stderr
        return json.loads(self.read(self.out)) if os.path.exists(self.out) else None

    def test_newest_csv_is_scored_without_private_columns(self):
        self.sales('2026-01-01', [('1', '$900.00', 'Old file in Islington, London')])
        self.sales('2026-02-01', [('11', '$1,234.56', 'Holland Park, London'), ('12', '$7.89', 'Islington, London'),
                                  ('13', '$5.00', 'Greenwich, London'), ('13', '-$5.00', 'Greenwich, London'),
                                  ('14', 'n/a', 'Holland Park, London')])
        areas = self.build()['areas']
        scores = {k: a['fruit'] for k, a in areas.items() if 'fruit' in a}
        self.assertEqual(sorted(scores.values()), [0.0, 1.0])       # the refunded place is gone
        self.assertIn('Islington, London', [t for a in areas.values() for t in a.get('sold', [])])
        everything = self.read(self.out) + self.log
        for private in ('Invented', '1234', '1,234', '7.89', 'Old file'):
            self.assertNotIn(private, everything)
        self.assertIn('1 sales rows had no readable amount', self.log)

    def test_builds_without_a_csv(self):
        self.assertEqual(self.build()['app'], 'london-list-planner')
        self.assertIn('building without sales', self.log)

    def test_wrong_columns_stop_and_keep_the_old_planner(self):
        self.build()
        before = self.read(self.out)
        self.sales('2026-02-01', [('1', '$1.00', 'Islington, London')], header=['Asset id', 'Description'])
        self.build(ok=False)
        self.assertIn('Gross royalty', self.log)
        self.assertEqual(self.read(self.out), before)

    def test_reads_plain_and_photo_blog_cards(self):
        blog = self.path('blog')
        git = lambda *a: subprocess.run(['git', '-C', blog, '-c', 'user.name=t', '-c', 'user.email=t@example.com', *a],
                                        check=True, capture_output=True)
        card = ('<a class="post-card{}" href="{}.html"><span class="date-day">2</span><span class="date-monthyear">'
                'Mar 2026</span><div class="post-location-label">London · Islington</div>'
                '<{t} class="post-title">Made <em>up</em></{t}></a>')
        os.mkdir(blog)
        with open(os.path.join(blog, 'index.html'), 'w', encoding='utf-8') as f:
            f.write(card.format('', 'a', t='div') + card.format(' has-photo', 'b', t='h2')
                    + card.format('" data-search="lincoln&#x27;s inn', 'c', t='h2').replace('Islington', 'WC2'))
        git('init', '-q'); git('add', '.'); git('commit', '-qm', 'test')
        git('update-ref', 'refs/remotes/origin/main', 'HEAD')
        posts = [b for a in self.build('--blog', blog)['areas'].values() for b in a['blog']]
        self.assertEqual([p['title'] for p in posts], ['Made up'] * 3)

    def catalogue(self):
        db = sqlite3.connect(self.path('test.lrcat'))
        db.executescript("""
            create table Adobe_images (rootFile, captureTime); create table AgLibraryFile (id_local, folder);
            create table AgLibraryFolder (id_local, pathFromRoot);
            insert into AgLibraryFolder values (1, '2026-03-04 Islington London/'); insert into AgLibraryFile values (1, 1);
            insert into Adobe_images values (1, '2026-03-04T09:15:00'), (1, '2026-03-04T11:45:00');""")
        db.close()

    def test_same_command_refreshes_lightroom_times(self):
        self.catalogue()
        shoots = [s for a in self.build()['areas'].values() for s in a['shoots']]
        self.assertEqual([s['t'] for s in shoots], [['09:15', '11:45']])

    def test_open_or_broken_catalogue_keeps_saved_times(self):
        saved = '{"2026-01-02 Islington London":["08:00","09:00",3]}'
        with open(self.path('lr.json'), 'w') as f: f.write(saved)
        os.utime(self.path('lr.json'), (1, 1))
        self.catalogue()
        open(self.path('test.lrcat.lock'), 'w').close()
        self.build()
        self.assertIn('Lightroom is open', self.log)
        os.remove(self.path('test.lrcat.lock'))
        with open(self.path('test.lrcat'), 'w') as f: f.write('not a catalogue')
        self.build()
        self.assertIn('not updated', self.log)
        self.assertEqual(self.read(self.path('lr.json')), saved)


if __name__ == '__main__':
    unittest.main()
