from contextlib import closing
import sqlite3
import tempfile
import unittest
from pathlib import Path
from fastapi.testclient import TestClient
from backend.main import create_app


class Api(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parents[1])
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name)/'test.sqlite3'
        self.c = TestClient(create_app(self.path))
        self.addCleanup(self.c.close)
        self.url = '/api/tasks'

    def add(self, name, tag='学习'):
        r = self.c.post(self.url, json={'title':name, 'tag':tag})
        self.assertEqual(r.status_code, 201, r.text)
        return r.json()['id']

    def test_assets_and_docs(self):
        for url in ('/', '/vue.js', '/assets/app.js', '/assets/style.css', '/assets/landscape.svg', '/openapi.json'):
            r = self.c.get(url)
            self.assertEqual(r.status_code, 200)
            self.assertTrue(r.content)

    def test_edit_and_reload(self):
        url = f'{self.url}/{self.add(" 写报告 ")}'
        self.assertEqual(self.c.get(url).json()['title'], '写报告')
        for done in (True, False):
            self.assertIs(self.c.patch(url,json={'done':done}).json()['done'],done)
        self.c.patch(url,json={'title':'交报告','tag':'紧急'})
        with TestClient(create_app(self.path)) as new:
            self.assertEqual(new.get(url).json(),dict(title='交报告',tag='紧急',done=False,id=1))

    def test_filters_and_pagination(self):
        for i in range(9):
            self.add('BLG '+str(i), '比赛' if i%2 else '其他')
        self.c.patch(self.url+'/8',json={'done':True})
        for query, count in [('status=all',9), ('status=pending',8),('status=done',1),
                             ('tag=比赛',4), ('q=blg',9), ('q=BLG&tag=比赛&status=pending',3)]:
            data=self.c.get(self.url+'?size=2&page=2&'+query).json()
            self.assertEqual(data['total'],count)
            self.assertEqual(len(data['items']),max(0,min(2,count-2)))
        self.assertEqual(self.c.get(self.url+'?q=%25').json()['total'],0)

    def test_deleted_is_invisible_and_immutable(self):
        url=f'{self.url}/{self.add("消失","私有")}'
        self.assertEqual(self.c.delete(url).json()['affected'],1)
        self.assertEqual(self.c.get(url).status_code,404)
        self.assertEqual(self.c.delete(url).status_code,404)
        self.assertEqual(self.c.patch(url,json={'tag':'修改'}).status_code,404)
        self.assertEqual(self.c.patch(self.url,json={'done':True}).json()['affected'],0)
        for suffix in ('','?q=消失','?tag=私有','?status=pending'):
            data=self.c.get(self.url+suffix).json()
            self.assertEqual((data['total'],data['tags']),(0,[]))
        with closing(sqlite3.connect(self.path)) as db:
            self.assertEqual(db.execute('SELECT tag,done,deleted FROM tasks').fetchone(),('私有',0,1))

    def test_bulk(self):
        self.add('A')
        self.add('B')
        for flag in (True,False):
            self.assertEqual(self.c.patch(self.url,json={'done':flag}).json()['affected'],2)
        self.c.patch(self.url+'/1',json={'done':True})
        for scope in ('done','pending','all'):
            if scope=='all':
                self.add('C')
            self.assertEqual(self.c.delete(self.url+'?status='+scope).json()['affected'],1)
        self.assertEqual(self.c.get(self.url).json()['total'],0)

    def test_invalid_inputs(self):
        self.add('A')
        for body in ({'title':'   '},{'title':'a'*121},{'title':'a','tag':'b'*21}):
            self.assertEqual(self.c.post(self.url,json=body).status_code,422)
        for body in ({},{'done':1},{'tag':None},{'deleted':False}):
            self.assertEqual(self.c.patch(self.url+'/1',json=body).status_code,422)
        for suffix in ('?page=0','?size=101','?status=wrong'):
            self.assertEqual(self.c.get(self.url+suffix).status_code,422)
        self.assertEqual(self.c.delete(self.url).status_code,422)
        self.assertEqual(self.c.get(self.url).json()['total'],1)
