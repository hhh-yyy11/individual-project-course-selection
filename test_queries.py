import unittest
from course_queries import *
class Queries(unittest.TestCase):
    def test_directory(self):
        p=catalog()
        keys={(r['course'],r['teacher']) for r in FACULTY}
        self.assertEqual(len(keys),len(FACULTY))
        people={n for c,t in keys|set(p) for n in t.split('/')}
        self.assertGreaterEqual(len(people),200)
        for n in people:
            self.assertIn(n,names(n))
            self.assertIn(n,names(initials(n)))
            self.assertIn(n,names(PIN[n]))
        self.assertIn(('篮球','李春晖'),keys)
        self.assertIn(('钢琴弹奏教程','胡薇薇'),keys)
        self.assertFalse(set(DISPUTED)&people)
        self.assertFalse(keys-set(p) & {k for _,k in ranked(p,'论坛口碑')})
    def test_forum(self):
        p=catalog()
        self.assertEqual(names('L.F.Y.'),['李凤英'])
        self.assertEqual(names('李fy老师'),['李凤英'])
        self.assertEqual(names('li feng ying'),['李凤英'])
        self.assertEqual(set(names('lc')),{'卢冲','刘婵','刘畅','黎春'})
        self.assertNotIn(('商务英语','李琳'),p)
        self.assertIn(('综合英语三','李琳'),p)
        self.assertGreater(sum(summary(v)['forum'] for v in p.values()),80)
        self.assertIn(('线性代数','李静'),p)
        self.assertNotIn(('篮球','李春辉'),p)
        self.assertTrue(summary(p['概率论','吴萌'])['lead'])
        self.assertFalse(ranked({('概率论','吴萌'):p['概率论','吴萌']},'来源较多'))
        math={k:v for k,v in p.items() if k[0]=='高数'}
        self.assertIn(((1,3),('高数','李凤英')),ranked(math,'论坛口碑'))
        self.assertEqual(summary(math['高数','王锐'])['score'],0)
        self.assertEqual(summary(math['高数','刘彩平'])['feedback'],0)
        self.assertTrue({('戏剧表演','张怡然'),('劳动经济学与职业发展','黄硕')} <= {k for _,k in ranked(p,'给分反馈',True)})
        self.assertTrue(all(k[1] not in ('张怡然','黄硕') for _,k in ranked(p,'给分反馈',True,avoid=True)))
        self.assertTrue(all(not summary(p[k])['forum'] for _,k in ranked(p,'成绩优先',True)))
        post_only=list(forum_records({r['post_id']:r for r in read('forum/posts.jsonl')},[]))
        self.assertTrue(post_only)
        self.assertFalse(any('评论　' in r['excerpt'] for r in post_only))
        self.assertNotIn('李春辉',{r['teacher'] for r in post_only})
    def test_lookup(self):
        for q in ('王征老师','WZ','wang zheng'):
            self.assertEqual(names(q),['王征'])
        self.assertIn('王鹏',names('王'))
        self.assertEqual(set(names('zyy')),{'张园园','张玉越'})
    def test_rank(self):
        p=catalog()
        assert all(t in PIN for _,ts in p for t in ts.split('/'))
        print(len(p),len(set(c for c,t in p)),len({t for _,ts in p for t in ts.split('/')}))
        self.assertEqual([k[1] for _,k in ranked({k:v for k,v in p.items() if k[0]=='行为金融学'},'成绩优先')],['金祖本','张园园'])
        self.assertEqual(ranked(p,'成绩优先',True)[0][1],('资产配置与风险管理','王鹏'))
        self.assertTrue(all(k[0]!='行为金融学' for _,k in ranked(p,'成绩优先',True)))
