import unittest
from streamlit.testing.v1 import AppTest
class Page(unittest.TestCase):
    def test_faculty(self):
        a=AppTest.from_file('app.py').run(timeout=25)
        a.text_input[0].set_value('钢琴弹奏教程').run()
        self.assertTrue(any('胡薇薇' in x.value for x in a.markdown))
        a.get('button_group')[0].set_value('查老师').run()
        a.text_input[0].set_value('施泓宇').run()
        self.assertTrue(any('网球运动' in x.value for x in a.markdown))
        self.assertFalse(a.exception)
    def test_categories(self):
        a=AppTest.from_file('app.py').run(timeout=25)
        for cat in ['公选课','体育课','通识核心课','通识选修课','自由选修课','数学类']:
            a.button(key='category_'+cat).click().run()
            self.assertEqual(a.text_input[0].value,cat)
            self.assertFalse(a.exception)
            self.assertFalse(a.info)
        a.text_input[0].set_value('线代').run()
        self.assertTrue(any('樊胜' in x.value for x in a.markdown))
    def test_forum_flow(self):
        a=AppTest.from_file('app.py').run(timeout=25)
        a.text_input[0].set_value('高等数学').run()
        self.assertEqual(a.selectbox[0].value,'论坛口碑')
        self.assertTrue(any('李凤英' in x.value for x in a.markdown))
        a.get('button_group')[0].set_value('查老师').run()
        a.text_input[0].set_value('LC').run()
        self.assertEqual(len(a.selectbox[0].options),4)
        a.selectbox[0].set_value('刘畅').run()
        self.assertTrue(any('期末闭卷' in x.value for x in a.markdown))
        a.get('button_group')[0].set_value('公选课推荐').run()
        self.assertEqual(len(a.tabs),2)
        a.checkbox[0].check().run()
        self.assertFalse(any('黄硕' in x.value for x in a.markdown))
        self.assertFalse(a.exception)
    def test_flow(self):
        a=AppTest.from_file('app.py').run(timeout=25)
        assert not a.exception
        next(b for b in a.button if b.key.startswith('save')).click().run()
        a.get('button_group')[0].set_value('查老师').run()
        a.text_input[0].set_value('WZ').run()
        assert a.selectbox[0].value=='王征'
        a.get('button_group')[0].set_value('公选课推荐').run()
        assert not a.exception and a.button
        next(b for b in a.button if b.key.startswith('save')).click().run()
        a.get('button_group')[0].set_value('选课对比').run()
        assert not a.exception and len(a.multiselect[0].value)==2
    def test_chips(self):
        a=AppTest.from_file('app.py').run(timeout=25)
        a.button(key='chip_高数').click().run()
        self.assertEqual(a.text_input[0].value,'高数')
        self.assertEqual(len(a.selectbox),1)
        a.text_input[0].set_value('金融').run()
        self.assertGreater(len(a.selectbox[0].options),1)
        a.text_input[0].set_value('不存在的课程').run()
        self.assertTrue(a.info)
        a.button(key='chip_行为金融学').click().run()
        self.assertFalse(a.exception)
